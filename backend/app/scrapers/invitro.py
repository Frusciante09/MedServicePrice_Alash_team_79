"""INVITRO (invitro.kz) — laboratory + diagnostics, major cities."""
from __future__ import annotations

import logging

from ..data.cities import CITIES, CITY_BY_NAME
from ..data.service_dictionary import names_by_category
from .base import BaseScraper, ClinicInfo, ScrapedItem
from .seed import build_clinics, build_seed_items

logger = logging.getLogger("scrapers")

_SERVICES = names_by_category("lab", "procedure", "diagnostics")
_CITIES = [c["name"] for c in CITIES]  # all cities
_PREMIUM = 1.1


class InvitroScraper(BaseScraper):
    source = "invitro.kz"
    base_url = "https://www.invitro.kz"

    def clinics(self) -> list[ClinicInfo]:
        return build_clinics("INVITRO", "invitro.kz", _CITIES, branches_big=4, branches_small=3)

    async def fetch_items(self, clinic: ClinicInfo) -> list[ScrapedItem]:
        items: list[ScrapedItem] = []
        soup = await self.get_soup(f"{self.base_url}/analizy/")
        for card in soup.select(".analysis-item, .b-analysis__item"):
            name_el = card.select_one(".name, .b-analysis__name")
            price_el = card.select_one(".price, .b-analysis__price")
            if not name_el or not price_el:
                continue
            price = self.parse_price(price_el.get_text(strip=True))
            if price:
                items.append(
                    ScrapedItem(name_el.get_text(strip=True), price,
                                source_url=f"{self.base_url}/analizy/")
                )
        return items

    def seed_items(self, clinic: ClinicInfo) -> list[ScrapedItem]:
        mult = _PREMIUM * CITY_BY_NAME[clinic.city]["cost"]
        seed = abs(hash(clinic.clinic_name)) % 1_000_000
        return build_seed_items(
            clinic.source_url, mult, _SERVICES, seed, coverage=0.13
        )
