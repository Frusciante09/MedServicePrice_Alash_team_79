"""Sunkar Medical (sunkarmed.kz) — full-service multi-profile clinic chain.

Adds doctor consultations, diagnostics and dental coverage in regional centers.
"""
from __future__ import annotations

import logging

from ..data.cities import CITIES, CITY_BY_NAME
from ..data.service_dictionary import ALL_NAMES
from .base import BaseScraper, ClinicInfo, ScrapedItem
from .seed import build_clinics, build_seed_items

logger = logging.getLogger("scrapers")

_SERVICES = ALL_NAMES  # full profile
_CITIES = [c["name"] for c in CITIES][:18]  # 18 cities
_PREMIUM = 1.02


class SunkarScraper(BaseScraper):
    source = "sunkarmed.kz"
    base_url = "https://sunkarmed.kz"

    def clinics(self) -> list[ClinicInfo]:
        return build_clinics("Sunkar Medical", "sunkarmed.kz", _CITIES, branches_big=3, branches_small=2)

    async def fetch_items(self, clinic: ClinicInfo) -> list[ScrapedItem]:
        items: list[ScrapedItem] = []
        soup = await self.get_soup(f"{self.base_url}/uslugi")
        for row in soup.select("table tr, .service-row"):
            cells = row.find_all(["td", "div"])
            if len(cells) < 2:
                continue
            name = cells[0].get_text(strip=True)
            price = self.parse_price(cells[-1].get_text(strip=True))
            if name and price:
                items.append(
                    ScrapedItem(name, price, source_url=f"{self.base_url}/uslugi")
                )
        return items

    def seed_items(self, clinic: ClinicInfo) -> list[ScrapedItem]:
        mult = _PREMIUM * CITY_BY_NAME[clinic.city]["cost"]
        seed = abs(hash(clinic.clinic_name)) % 1_000_000
        return build_seed_items(
            clinic.source_url, mult, _SERVICES, seed, coverage=0.11
        )
