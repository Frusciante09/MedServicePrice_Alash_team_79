"""BaseScraper — strategy pattern: one subclass per source.

Each scraper yields ScrapedItem dicts. The runner persists them into
prices_raw with UPSERT-style dedup. Failures in one scraper never stop others.

Concurrency model:
  The runner fetches many clinics at once (global semaphore) and shares a single
  httpx.AsyncClient (connection pooling). Politeness is preserved by a
  ``DomainLimiter`` injected onto each scraper: requests to the SAME domain are
  spaced by SCRAPE_DELAY, while different domains proceed in parallel.
"""
from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass, field
from typing import Optional
from urllib.parse import urlsplit

import httpx
from bs4 import BeautifulSoup

from ..config import SCRAPE_DELAY, USER_AGENT

logger = logging.getLogger("scrapers")


@dataclass
class ScrapedItem:
    service_name_raw: str
    price_kzt: float
    currency: str = "KZT"
    duration_days: Optional[int] = None
    source_url: str = ""
    raw_payload: dict = field(default_factory=dict)


@dataclass
class ClinicInfo:
    clinic_name: str
    city: str
    address: str = ""
    phone: str = ""
    working_hours: str = ""
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    source_url: str = ""


class DomainLimiter:
    """Enforce a minimum gap between requests to the same domain.

    A per-domain lock serializes same-domain requests and spaces them by
    ``delay`` seconds; distinct domains use distinct locks, so they run
    concurrently. This keeps scraping polite even under high global concurrency.
    """

    def __init__(self, delay: float = SCRAPE_DELAY):
        self._delay = delay
        self._locks: dict[str, asyncio.Lock] = {}
        self._last: dict[str, float] = {}

    def _lock_for(self, domain: str) -> asyncio.Lock:
        lock = self._locks.get(domain)
        if lock is None:
            lock = asyncio.Lock()
            self._locks[domain] = lock
        return lock

    async def wait(self, url: str) -> None:
        domain = urlsplit(url).netloc or url
        async with self._lock_for(domain):
            loop = asyncio.get_event_loop()
            last = self._last.get(domain)
            if last is not None:
                remaining = self._delay - (loop.time() - last)
                if remaining > 0:
                    await asyncio.sleep(remaining)
            self._last[domain] = loop.time()


class BaseScraper:
    #: human-readable source id, e.g. "kdl.kz"
    source: str = "base"
    #: follow 3xx redirects when this scraper creates its own client
    follow_redirects: bool = True

    # Injected by the runner before fetching (shared across all scrapers).
    _client: Optional[httpx.AsyncClient] = None
    _limiter: Optional[DomainLimiter] = None

    def clinics(self) -> list[ClinicInfo]:
        """Return the clinic(s)/branches this source provides."""
        raise NotImplementedError

    async def fetch_items(self, clinic: ClinicInfo) -> list[ScrapedItem]:
        """Return price items for a given clinic. Override per source."""
        raise NotImplementedError

    def seed_items(self, clinic: ClinicInfo) -> list[ScrapedItem]:
        """Offline fallback data so the demo works without live network."""
        return []

    # ---- helpers -------------------------------------------------
    async def get_soup(self, url: str) -> BeautifulSoup:
        """Politely GET a URL and parse it.

        Uses the runner's shared client + DomainLimiter when injected; falls back
        to a private client and a fixed delay when run standalone (e.g. tests or
        ``python -m`` one-offs).
        """
        if self._limiter is not None:
            await self._limiter.wait(url)
        else:
            await asyncio.sleep(SCRAPE_DELAY)

        headers = {"User-Agent": USER_AGENT}
        if self._client is not None:
            resp = await self._client.get(url, headers=headers, timeout=20)
        else:
            async with httpx.AsyncClient(follow_redirects=self.follow_redirects) as client:
                resp = await client.get(url, headers=headers, timeout=20)
        resp.raise_for_status()
        return BeautifulSoup(resp.text, "html.parser")

    @staticmethod
    def parse_price(text: str) -> Optional[float]:
        """Extract a numeric price from messy strings like '2 500 ₸'."""
        import re

        if not text:
            return None
        cleaned = re.sub(r"[^\d.,]", "", text.replace("\xa0", ""))
        cleaned = cleaned.replace(" ", "")
        if not cleaned:
            return None
        # drop thousands separators, keep decimal
        cleaned = cleaned.replace(",", ".")
        if cleaned.count(".") > 1:
            parts = cleaned.split(".")
            cleaned = "".join(parts[:-1]) + "." + parts[-1]
        try:
            return float(cleaned)
        except ValueError:
            return None
