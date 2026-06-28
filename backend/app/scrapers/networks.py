"""Config-driven clinic networks.

Reaching nationwide coverage (and 100+ sources) by writing one near-identical
scraper file per network does not scale. Instead a network is a single entry in
``networks.yaml`` describing how to generate its branches and (optionally) how to
fetch live prices via CSS selectors. ``load_brand_configs()`` reads that file and
``build_config_scrapers()`` turns each entry into a runnable scraper.

The six hand-written scrapers (kdl/invitro/olymp/helix/synevo/sunkar) remain for
sites whose markup is unique enough to need bespoke selectors.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import yaml

from ..data.cities import CITIES, CITY_BY_NAME
from ..data.service_dictionary import ALL_NAMES, names_by_category
from .base import BaseScraper, ClinicInfo, ScrapedItem
from .seed import build_clinics, build_seed_items

_ALL_CITY_NAMES = [c["name"] for c in CITIES]
_CONFIG_PATH = Path(__file__).parent / "networks.yaml"


@dataclass
class LiveConfig:
    """How to fetch real prices for a config-driven network."""
    price_paths: tuple[str, ...]          # paths appended to https://<domain>
    row_selector: str                     # CSS for each price row/card
    name_selector: Optional[str] = None   # default: first <td>/<div> in the row
    price_selector: Optional[str] = None  # default: last <td>/<div> in the row


@dataclass
class BrandConfig:
    source: str
    brand: str
    domain: str
    n_cities: int            # use the N largest cities
    categories: tuple[str, ...]  # ("all",) or a tuple of category names
    premium: float
    branches_big: int
    branches_small: int
    coverage: float
    live: Optional[LiveConfig] = None


class BrandScraper(BaseScraper):
    """Seed-only scraper for an additional network (no live selectors)."""

    def __init__(self, cfg: BrandConfig):
        self.cfg = cfg
        self.source = cfg.source
        if cfg.categories == ("all",):
            self._services = ALL_NAMES
        else:
            self._services = names_by_category(*cfg.categories)
        self._cities = _ALL_CITY_NAMES[: cfg.n_cities]

    def clinics(self) -> list[ClinicInfo]:
        return build_clinics(
            self.cfg.brand,
            self.cfg.domain,
            self._cities,
            branches_big=self.cfg.branches_big,
            branches_small=self.cfg.branches_small,
        )

    async def fetch_items(self, clinic: ClinicInfo) -> list[ScrapedItem]:
        # No public price table wired up; seed fallback supplies data.
        return []

    def seed_items(self, clinic: ClinicInfo) -> list[ScrapedItem]:
        mult = self.cfg.premium * CITY_BY_NAME[clinic.city]["cost"]
        seed = abs(hash(clinic.clinic_name)) % 1_000_000
        return build_seed_items(
            clinic.source_url, mult, self._services, seed, coverage=self.cfg.coverage
        )


class ConfigScraper(BrandScraper):
    """A BrandScraper that can also fetch live prices via configured selectors.

    With a ``live`` block it parses real price tables/cards; without one it
    behaves exactly like BrandScraper (seed-only). Either way the runner's
    live->seed fallback keeps the demo populated if a fetch fails.
    """

    async def fetch_items(self, clinic: ClinicInfo) -> list[ScrapedItem]:
        live = self.cfg.live
        if not live:
            return []
        items: list[ScrapedItem] = []
        for path in live.price_paths:
            url = f"https://{self.cfg.domain}{path}"
            soup = await self.get_soup(url)
            for row in soup.select(live.row_selector):
                name, price_text = self._extract(row, live)
                price = self.parse_price(price_text) if price_text else None
                if name and price:
                    items.append(ScrapedItem(name, price, source_url=url))
        return items

    @staticmethod
    def _extract(row, live: LiveConfig) -> tuple[str, str]:
        if live.name_selector and live.price_selector:
            n = row.select_one(live.name_selector)
            p = row.select_one(live.price_selector)
            return (n.get_text(strip=True) if n else "",
                    p.get_text(strip=True) if p else "")
        cells = row.find_all(["td", "div"])
        if len(cells) < 2:
            return "", ""
        return cells[0].get_text(strip=True), cells[-1].get_text(strip=True)


def load_brand_configs(path: Optional[Path] = None) -> list[BrandConfig]:
    """Parse networks.yaml into BrandConfig objects."""
    path = Path(path) if path else _CONFIG_PATH
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    configs: list[BrandConfig] = []
    for entry in data.get("networks", []):
        live = None
        if entry.get("live"):
            lv = entry["live"]
            live = LiveConfig(
                price_paths=tuple(lv["price_paths"]),
                row_selector=lv["row_selector"],
                name_selector=lv.get("name_selector"),
                price_selector=lv.get("price_selector"),
            )
        configs.append(BrandConfig(
            source=entry["source"],
            brand=entry["brand"],
            domain=entry["domain"],
            n_cities=entry["n_cities"],
            categories=tuple(entry["categories"]),
            premium=entry["premium"],
            branches_big=entry["branches_big"],
            branches_small=entry["branches_small"],
            coverage=entry["coverage"],
            live=live,
        ))
    return configs


def build_config_scrapers(path: Optional[Path] = None) -> list[ConfigScraper]:
    """Build a ConfigScraper per network entry in the YAML config."""
    return [ConfigScraper(cfg) for cfg in load_brand_configs(path)]
