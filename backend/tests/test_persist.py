"""Bulk persistence: clinic upsert + prices_raw ON CONFLICT dedup."""
from __future__ import annotations

from datetime import datetime, timedelta

from sqlmodel import func, select

from app.models import Clinic, PriceRaw
from app.scrapers.base import ClinicInfo, ScrapedItem
from app.scrapers.persist import bulk_upsert_raw, raw_row, upsert_clinics


def _count(session, model) -> int:
    return session.exec(select(func.count()).select_from(model)).one()


def test_upsert_clinics_inserts_then_reuses(session):
    infos = [
        ClinicInfo(clinic_name="A", city="Алматы"),
        ClinicInfo(clinic_name="B", city="Астана"),
    ]
    first = upsert_clinics(session, infos)
    assert set(first) == {"A", "B"}
    assert _count(session, Clinic) == 2

    # Second call: existing names reused (same ids), only the new one inserted.
    infos2 = [
        ClinicInfo(clinic_name="A", city="Алматы"),
        ClinicInfo(clinic_name="C", city="Шымкент"),
    ]
    second = upsert_clinics(session, infos2)
    assert second["A"] == first["A"], "existing clinic id must be reused"
    assert _count(session, Clinic) == 3, "only the new clinic C should be added"


def test_bulk_upsert_raw_dedups_on_conflict(session):
    clinic = upsert_clinics(session, [ClinicInfo(clinic_name="A", city="Алматы")])["A"]

    item = ScrapedItem(service_name_raw="глюкоза", price_kzt=1000, duration_days=1)
    bulk_upsert_raw(session, [raw_row(clinic, item, 1000)])
    assert _count(session, PriceRaw) == 1

    # Same (clinic, name, price) -> UPSERT updates in place, no new row.
    item2 = ScrapedItem(service_name_raw="глюкоза", price_kzt=1000, duration_days=7)
    bulk_upsert_raw(session, [raw_row(clinic, item2, 1000)])
    assert _count(session, PriceRaw) == 1, "conflict must update, not insert"
    row = session.exec(select(PriceRaw)).one()
    assert row.duration_days == 7, "conflict must refresh duration_days"

    # Different price -> a distinct raw row (price history is preserved).
    item3 = ScrapedItem(service_name_raw="глюкоза", price_kzt=1200)
    bulk_upsert_raw(session, [raw_row(clinic, item3, 1200)])
    assert _count(session, PriceRaw) == 2


def test_bulk_upsert_raw_intra_batch_duplicate(session):
    """Duplicates within a single batch collapse (latest in the batch wins)."""
    clinic = upsert_clinics(session, [ClinicInfo(clinic_name="A", city="Алматы")])["A"]
    older = raw_row(clinic, ScrapedItem("глюкоза", 1000, duration_days=1), 1000)
    newer = raw_row(clinic, ScrapedItem("глюкоза", 1000, duration_days=9), 1000)
    older["parsed_at"] = datetime.utcnow() - timedelta(days=3)
    newer["parsed_at"] = datetime.utcnow()

    bulk_upsert_raw(session, [older, newer])

    assert _count(session, PriceRaw) == 1
    row = session.exec(select(PriceRaw)).one()
    assert row.duration_days == 9
