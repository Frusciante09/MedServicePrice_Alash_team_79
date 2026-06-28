"""Shared seed data used as an offline fallback for every scraper.

Real Kazakhstani labs/clinics publish open price lists; live selectors break often
and hackathon/CI machines may be offline, so each scraper falls back to this
realistic dataset. Prices/durations come from the service dictionary (single
source of truth). Raw names intentionally use synonyms so the normalizer's fuzzy
matching is actually exercised.
"""
from __future__ import annotations

import random

from ..data.cities import CITIES, CITY_BY_NAME, STREETS
from ..data.service_dictionary import ENTRY_BY_NAME
from .base import ClinicInfo, ScrapedItem

# The four biggest cities get extra branches per brand (denser market).
BIG_CITIES = {"Алматы", "Астана", "Шымкент", "Караганда"}

# Verified public pages for sources whose old ``https://domain/<city>`` links do
# not exist, moved to another domain, or should land on a stable clinic page.
SOURCE_URL_OVERRIDES = {
    "kdl.kz": "https://kdlolymp.kz/pricelist/almaty",
    "olymp.kz": "https://kdlolymp.kz/pricelist/almaty",
    "invitro.kz": "https://invitro.kz/",
    "helix.kz": "https://helix-lab.kz/ru",
    "synevo.kz": "https://www.synevo.ua/en",
    "sunkarmed.kz": "https://densaulyk.kz/",
    "inviva.kz": "https://invivo.kz/ru/",
    "invivo.kz": "https://invivo.kz/ru/",
    "cmd-online.kz": "https://www.cmd-online.ru/",
    "cmd-online.ru": "https://www.cmd-online.ru/",
    "biomed.kz": "https://doq.kz/clinics/almaty/bio-med",
    "diagnostika.kz": "https://rdc.kz/",
    "rdc.kz": "https://rdc.kz/",
    "rahat-clinic.kz": "https://rklinik.kz/",
    "interteach.kz": "https://med.interteach.kz/",
}


def build_seed_items(
    source_url: str,
    multiplier: float,
    services: list[str],
    seed: int,
    coverage: float = 1.0,
) -> list[ScrapedItem]:
    """Generate ScrapedItems for a clinic from the dictionary base prices.

    `services` is the list of canonical names this clinic offers. Raw names are
    drawn from the dictionary synonyms to make normalization non-trivial.
    `coverage` (0..1) randomly drops some services so not every clinic offers
    everything (more realistic), while still producing extensive data.
    """
    rng = random.Random(seed)
    items: list[ScrapedItem] = []
    for name in services:
        entry = ENTRY_BY_NAME.get(name)
        if entry is None:
            continue
        if coverage < 1.0 and rng.random() > coverage:
            continue
        base = entry["price"]
        # per-clinic price jitter +/-12%, rounded to nice steps
        price = round(base * multiplier * rng.uniform(0.88, 1.12) / 50) * 50
        syns = [s for s in entry.get("synonyms", []) if len(s) > 3]
        raw_name = rng.choice(syns + [name]) if syns else name
        items.append(
            ScrapedItem(
                service_name_raw=raw_name,
                price_kzt=float(price),
                currency="KZT",
                duration_days=entry.get("duration"),
                source_url=source_url,
                raw_payload={"seed": True, "canonical": name},
            )
        )
    return items


def build_clinics(
    brand: str,
    domain: str,
    city_names: list[str],
    branches_big: int = 2,
    branches_small: int = 1,
) -> list[ClinicInfo]:
    """Generate clinic branches for a brand across the given cities.

    Big cities get `branches_big` branches; others get `branches_small`.
    Coordinates are the city center plus a small deterministic jitter so map
    markers don't overlap.
    """
    clinics: list[ClinicInfo] = []
    idx = 0
    for cname in city_names:
        city = CITY_BY_NAME.get(cname)
        if not city:
            continue
        n = branches_big if cname in BIG_CITIES else branches_small
        for b in range(n):
            rng = random.Random(f"{brand}|{cname}|{b}")
            street = STREETS[(idx + b) % len(STREETS)]
            house = rng.randint(1, 220)
            lat = round(city["lat"] + rng.uniform(-0.05, 0.05), 5)
            lng = round(city["lng"] + rng.uniform(-0.05, 0.05), 5)
            phone = (
                f"+7 {city['code']} {rng.randint(200, 799)}-"
                f"{rng.randint(10, 99)}-{rng.randint(10, 99)}"
            )
            open_h = rng.choice(["07:00", "07:30", "08:00"])
            close_h = rng.choice(["17:00", "18:00", "19:00"])
            label = cname if n == 1 else f"{cname} №{b + 1}"
            clinics.append(
                ClinicInfo(
                    clinic_name=f"{brand} — {label} ({street})",
                    city=cname,
                    address=f"{street}, {house}",
                    phone=phone,
                    working_hours=f"Пн–Сб {open_h}–{close_h}",
                    latitude=lat,
                    longitude=lng,
                    source_url=source_url_for(domain, cname),
                )
            )
        idx += 1
    return clinics


def source_url_for(domain: str, _city_name: str) -> str:
    return SOURCE_URL_OVERRIDES.get(domain, f"https://{domain}")


_TRANSLIT = str.maketrans(
    {
        "А": "a", "Б": "b", "В": "v", "Г": "g", "Д": "d", "Е": "e", "Ж": "zh",
        "З": "z", "И": "i", "Й": "y", "К": "k", "Л": "l", "М": "m", "Н": "n",
        "О": "o", "П": "p", "Р": "r", "С": "s", "Т": "t", "У": "u", "Ф": "f",
        "Х": "h", "Ц": "ts", "Ч": "ch", "Ш": "sh", "Щ": "sch", "Ы": "y",
        "Э": "e", "Ю": "yu", "Я": "ya", "Ь": "", "Ъ": "", "-": "-",
    }
)


def _translit(text: str) -> str:
    return text.upper().translate(_TRANSLIT).lower().replace(" ", "")
