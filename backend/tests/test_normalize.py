"""Correctness + memory contract for normalization.

Pins the behaviour that must NOT change under batch/streaming processing:
  * one Price per (clinic, service) — the most recent offer wins (dedup),
    INCLUDING when the duplicates fall in different chunks;
  * unmatched raw names are kept as Price rows with service_id = None;
  * is_active reflects the ACTIVE_DAYS cutoff (history is flagged, not deleted);
  * peak RAM does not grow linearly with the number of raw rows.
"""
from __future__ import annotations

import gc
import tracemalloc
import uuid
from datetime import datetime, timedelta

from sqlalchemy import insert
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine, select

from app.config import ACTIVE_DAYS
from app.models import Clinic, Price, PriceRaw, ServiceDictionary
from app.normalize.normalizer import normalize_all


def _prices(session):
    return session.exec(select(Price)).all()


def _add_raw(session, clinic_id, name, price, rid, days_ago):
    """Insert a PriceRaw with an explicit id (so chunk placement is controlled)."""
    session.add(
        PriceRaw(
            id=rid,
            clinic_id=clinic_id,
            service_name_raw=name,
            price_kzt=price,
            parsed_at=datetime.utcnow() - timedelta(days=days_ago),
        )
    )
    session.commit()


# --------------------------------------------------------------------------
# Dedup / preservation / is_active
# --------------------------------------------------------------------------
def test_dedup_keeps_most_recent_per_clinic_service(session, make_service, make_clinic, make_raw):
    svc = make_service("Глюкоза крови", synonyms=["глюкоза", "сахар крови"])
    clinic = make_clinic()

    make_raw(clinic.clinic_id, "Глюкоза крови", 900, days_ago=10)
    make_raw(clinic.clinic_id, "глюкоза", 1000, days_ago=5)
    make_raw(clinic.clinic_id, "сахар крови", 1200, days_ago=1)  # most recent

    stats = normalize_all(session)

    rows = [p for p in _prices(session) if p.service_id == svc.id]
    assert len(rows) == 1, "duplicates must collapse to a single price"
    kept = rows[0]
    assert kept.price_kzt == 1200, "the most recent parsed_at must win"
    assert kept.service_name_raw == "сахар крови"
    assert stats["matched"] == 3
    assert stats["deduped"] == 2
    assert stats["normalized_rows"] == 1


def test_dedup_across_chunks(session, make_service, make_clinic):
    """The newest offer must win even when duplicates span chunk boundaries.

    chunk_size=1 forces each raw into its own chunk. The newest row (price 300)
    is placed in the MIDDLE chunk by id ordering, so it has to beat both an
    earlier-seen older row and a later-seen older row — i.e. the accumulator
    must persist across the whole stream.
    """
    svc = make_service("Глюкоза крови", synonyms=["глюкоза", "сахар крови"])
    clinic = make_clinic()

    # ids order the chunks: aaa < bbb < ccc
    _add_raw(session, clinic.clinic_id, "глюкоза", 100, "aaa", days_ago=10)   # oldest
    _add_raw(session, clinic.clinic_id, "сахар крови", 300, "bbb", days_ago=1)  # newest
    _add_raw(session, clinic.clinic_id, "Глюкоза крови", 200, "ccc", days_ago=5)  # middle age

    normalize_all(session, chunk_size=1)

    rows = [p for p in _prices(session) if p.service_id == svc.id]
    assert len(rows) == 1
    assert rows[0].price_kzt == 300


def test_unmatched_rows_are_preserved(session, make_service, make_clinic, make_raw):
    make_service("Глюкоза крови", synonyms=["глюкоза"])
    clinic = make_clinic()
    make_raw(clinic.clinic_id, "zzz unknown service qqq", 500, days_ago=1)

    normalize_all(session)

    rows = [p for p in _prices(session) if p.service_id is None]
    assert len(rows) == 1
    assert rows[0].service_name_raw == "zzz unknown service qqq"


def test_is_active_reflects_cutoff(session, make_service, make_clinic, make_raw):
    svc = make_service("Глюкоза крови", synonyms=["глюкоза"])
    fresh = make_clinic("Fresh clinic")
    stale = make_clinic("Stale clinic")
    make_raw(fresh.clinic_id, "глюкоза", 1000, days_ago=1)
    make_raw(stale.clinic_id, "глюкоза", 1000, days_ago=ACTIVE_DAYS + 5)

    normalize_all(session)

    by_clinic = {p.clinic_id: p for p in _prices(session) if p.service_id == svc.id}
    assert by_clinic[fresh.clinic_id].is_active is True
    assert by_clinic[stale.clinic_id].is_active is False


# --------------------------------------------------------------------------
# Memory: peak RAM must not scale with row count
# --------------------------------------------------------------------------
def _seeded_engine(n_rows: int, n_clinics: int = 20, n_services: int = 20):
    """Fresh in-memory DB with `n_rows` raw rows but a CONSTANT number of unique
    (clinic, service) pairs and distinct raw names — so anything that grows with
    `n_rows` indicates the full table is being materialized."""
    eng = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    SQLModel.metadata.create_all(eng)
    with Session(eng) as s:
        services, clinics = [], []
        for i in range(n_services):
            svc = ServiceDictionary(
                name=f"Service {i}", name_kz="", name_en="",
                category="lab", synonyms=[f"syn-{i}"],
            )
            s.add(svc)
            services.append(svc)
        for i in range(n_clinics):
            c = Clinic(clinic_name=f"Clinic {i}", city="Алматы")
            s.add(c)
            clinics.append(c)
        s.commit()
        for c in clinics:
            s.refresh(c)
        for svc in services:
            s.refresh(svc)

        now = datetime.utcnow()
        rows = []
        for k in range(n_rows):
            c = clinics[k % n_clinics]
            si = (k // n_clinics) % n_services
            rows.append({
                "id": uuid.uuid4().hex,
                "clinic_id": c.clinic_id,
                "service_name_raw": f"syn-{si}",  # exact-matches Service si
                "price_kzt": float(100 + k),
                "currency": "KZT",
                "duration_days": None,
                "source_url": "",
                "parsed_at": now - timedelta(seconds=k),  # all distinct, recent
                "raw_payload": None,
            })
        s.connection().execute(insert(PriceRaw.__table__), rows)
        s.commit()
    return eng


def _peak_bytes(n_rows: int) -> int:
    eng = _seeded_engine(n_rows)
    gc.collect()
    tracemalloc.start()
    # Fresh session: normalize reads raw via Core, so the ORM identity map stays
    # tiny and the measurement reflects the streaming buffers only.
    with Session(eng) as s:
        normalize_all(s, chunk_size=1000)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    eng.dispose()
    return peak


def test_memory_does_not_grow_linearly():
    _peak_bytes(200)  # warm-up: pay one-off import/compile costs un-measured
    peak_small = _peak_bytes(2_000)
    peak_large = _peak_bytes(20_000)
    # Rows grew 10x while unique pairs/names stayed constant. If the whole table
    # were materialized, peak would grow ~10x; streaming keeps it roughly flat.
    assert peak_large < peak_small * 3, (
        f"peak grew too much: {peak_small} -> {peak_large} bytes"
    )
