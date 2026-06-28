"""Helix (helix.kz) — laboratory network. Labs + procedures."""
from __future__ import annotations

import logging

from ..data.cities import CITIES, CITY_BY_NAME
from ..data.service_dictionary import names_by_category
from .base import BaseScraper, ClinicInfo, ScrapedItem
from .seed import build_clinics, build_seed_items

logger = logging.getLogger("scrapers")

_SERVICES = names_by_category("lab", "procedure")
# 16 cities: 4 biggest + next 12
_CITIES = [c["name"] for c in CITIES][:16]
_PREMIUM = 1.05


class HelixScraper(BaseScraper):
    source = "helix.kz"
    base_url = "https://helix.kz"

    def clinics(self) -> list[ClinicInfo]:
        return build_clinics("Helix", "helix.kz", _CITIES, branches_big=3, branches_small=2)

    async def fetch_items(self, clinic: ClinicInfo) -> list[ScrapedItem]:
        items: list[ScrapedItem] = []
        soup = await self.get_soup(f"{self.base_url}/catalog")
        for row in soup.select("table tr, .catalog-item"):
            cells = row.find_all(["td", "div"])
            if len(cells) < 2:
                continue
            name = cells[0].get_text(strip=True)
            price = self.parse_price(cells[-1].get_text(strip=True))
            if name and price:
                items.append(
                    ScrapedItem(name, price, source_url=f"{self.base_url}/catalog")
                )
        return items

    def seed_items(self, clinic: ClinicInfo) -> list[ScrapedItem]:
        mult = _PREMIUM * CITY_BY_NAME[clinic.city]["cost"]
        seed = abs(hash(clinic.clinic_name)) % 1_000_000
        return build_seed_items(
            clinic.source_url, mult, _SERVICES, seed, coverage=0.16
        )
