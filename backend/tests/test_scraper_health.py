"""scraper_run is recorded per source and the health report flags broken ones."""
from __future__ import annotations

import app.db as db_module
from app.models import ScraperRun
from app.monitoring import scraper_health
from app.scrapers.base import BaseScraper, ClinicInfo, ScrapedItem
from sqlmodel import Session, SQLModel, create_engine, select


class GoodScraper(BaseScraper):
    source = "good.kz"

    def clinics(self):
        return [ClinicInfo(clinic_name="Good Clinic", city="Алматы",
                           source_url="https://good.kz")]

    async def fetch_items(self, clinic):
        return [ScrapedItem("глюкоза", 1000.0)]


class EmptyScraper(BaseScraper):
    """Runs fine but its fetch raises -> live mode yields 0 items -> 'empty'."""
    source = "empty.kz"

    def clinics(self):
        return [ClinicInfo(clinic_name="Empty Clinic", city="Астана",
                           source_url="https://empty.kz")]

    async def fetch_items(self, clinic):
        raise RuntimeError("selectors changed")


class ListFailScraper(BaseScraper):
    source = "listfail.kz"

    def clinics(self):
        raise RuntimeError("cannot list clinics")

    async def fetch_items(self, clinic):  # pragma: no cover
        return []


async def test_scraper_runs_recorded_and_health_report(tmp_path, monkeypatch):
    test_engine = create_engine(
        f"sqlite:///{tmp_path / 'health.db'}",
        connect_args={"check_same_thread": False},
    )
    SQLModel.metadata.create_all(test_engine)
    monkeypatch.setattr(db_module, "engine", test_engine)

    from app.scrapers.run import scrape

    await scrape("live", scrapers=[GoodScraper(), EmptyScraper(), ListFailScraper()])

    with Session(test_engine) as s:
        runs = {r.source: r for r in s.exec(select(ScraperRun)).all()}
        report = scraper_health(s)

    # Every source recorded exactly one run with the expected status.
    assert runs["good.kz"].status == "ok"
    assert runs["good.kz"].items > 0
    assert runs["empty.kz"].status == "empty"
    assert runs["listfail.kz"].status == "error"
    assert runs["listfail.kz"].error  # error text captured

    # Health rollup: good is healthy, the other two are flagged broken.
    assert report["ok_count"] == 1
    assert set(report["broken"]) == {"empty.kz", "listfail.kz"}
    assert report["total_sources"] == 3
