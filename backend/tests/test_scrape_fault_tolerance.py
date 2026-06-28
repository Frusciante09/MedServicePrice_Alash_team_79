"""Fault tolerance: one broken source must not stop the others.

scrape() is exercised end-to-end against a throwaway SQLite file (the global
engine is monkeypatched), with three sources:
  * one that raises while listing clinics,
  * one that raises while fetching a clinic,
  * one healthy source.
The healthy source's prices must still reach the `prices` table.
"""
from __future__ import annotations

import app.db as db_module
from app.models import Clinic, Price
from app.scrapers.base import BaseScraper, ClinicInfo, ScrapedItem
from sqlmodel import Session, SQLModel, create_engine, select


class GoodScraper(BaseScraper):
    source = "good.kz"

    def clinics(self):
        return [ClinicInfo(clinic_name="Good Clinic", city="Алматы",
                           source_url="https://good.kz")]

    async def fetch_items(self, clinic):
        return [ScrapedItem("глюкоза", 1000.0)]

    def seed_items(self, clinic):
        return [ScrapedItem("глюкоза", 1000.0)]


class ExplodingFetchScraper(BaseScraper):
    source = "boom-fetch.kz"

    def clinics(self):
        return [ClinicInfo(clinic_name="Boom Clinic", city="Астана",
                           source_url="https://boom.kz")]

    async def fetch_items(self, clinic):
        raise RuntimeError("layout changed")

    def seed_items(self, clinic):
        raise RuntimeError("seed broken too")


class ExplodingListScraper(BaseScraper):
    source = "boom-list.kz"

    def clinics(self):
        raise RuntimeError("cannot enumerate clinics")

    async def fetch_items(self, clinic):  # pragma: no cover - never reached
        return []


async def test_one_source_failing_does_not_stop_others(tmp_path, monkeypatch):
    test_engine = create_engine(
        f"sqlite:///{tmp_path / 'fault.db'}",
        connect_args={"check_same_thread": False},
    )
    SQLModel.metadata.create_all(test_engine)
    monkeypatch.setattr(db_module, "engine", test_engine)

    # Import scrape AFTER patching is irrelevant: it reads db_module.engine lazily
    from app.scrapers.run import scrape

    # The run completes despite two broken sources (no exception propagates).
    result = await scrape(
        "live",
        scrapers=[ExplodingListScraper(), ExplodingFetchScraper(), GoodScraper()],
    )
    assert result["clinics_processed"] >= 1

    with Session(test_engine) as s:
        clinic_by_name = {c.clinic_name: c.clinic_id for c in s.exec(select(Clinic)).all()}
        prices = s.exec(select(Price)).all()

    # Healthy source's price is present AND normalized to a dictionary service.
    good_id = clinic_by_name["Good Clinic"]
    assert any(
        p.clinic_id == good_id and p.service_id is not None for p in prices
    ), "good source's price must reach prices, matched to a service"

    # The source whose fetch raised contributed no prices (its error was isolated).
    boom_id = clinic_by_name.get("Boom Clinic")
    assert all(p.clinic_id != boom_id for p in prices)

    # The source that failed to even list clinics never created a clinic.
    assert "broken" not in clinic_by_name  # sanity: only known clinics exist
    assert set(clinic_by_name) <= {"Good Clinic", "Boom Clinic"}
