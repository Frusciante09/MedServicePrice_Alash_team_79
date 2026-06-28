"""Bulk persistence helpers for the scraper runner.

Replaces the old per-row ``SELECT`` + ``add`` with set-based operations:
  * ``upsert_clinics()``  — resolve existing clinics by name in one query, then
    bulk-insert the missing ones; returns {clinic_name: clinic_id}.
  * ``bulk_upsert_raw()`` — dialect-aware ``INSERT ... ON CONFLICT DO UPDATE`` on
    the (clinic_id, service_name_raw, price_kzt) dedup key, in batches.

Keeping these here (not in run.py) lets the concurrent runner reuse them and
keeps the upsert/dialect logic unit-testable in isolation.
"""
from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import insert as sa_insert
from sqlmodel import Session, select

from ..models import Clinic, Currency, PriceRaw
from .base import ClinicInfo, ScrapedItem

# Rows per bulk statement — bounds the in-memory parameter list and keeps well
# under SQLite's bind-variable limit.
RAW_UPSERT_BATCH = 1_000


def upsert_clinics(session: Session, infos: list[ClinicInfo]) -> dict[str, str]:
    """Ensure every clinic exists; return {clinic_name: clinic_id}.

    Clinics are keyed by name (matching the previous behaviour). Existing ones
    are resolved in a single query; missing ones are bulk-inserted.
    """
    names = list({info.clinic_name for info in infos})
    name_to_id: dict[str, str] = {}
    if names:
        rows = session.exec(
            select(Clinic.clinic_name, Clinic.clinic_id).where(
                Clinic.clinic_name.in_(names)
            )
        ).all()
        name_to_id = {name: cid for name, cid in rows}

    new_rows: list[dict] = []
    seen = set(name_to_id)
    for info in infos:
        if info.clinic_name in seen:
            continue
        seen.add(info.clinic_name)
        cid = uuid.uuid4().hex
        name_to_id[info.clinic_name] = cid
        new_rows.append({
            "clinic_id": cid,
            "clinic_name": info.clinic_name,
            "city": info.city,
            "address": info.address,
            "phone": info.phone,
            "working_hours": info.working_hours,
            "latitude": info.latitude,
            "longitude": info.longitude,
            "source_url": info.source_url,
        })

    if new_rows:
        session.connection().execute(sa_insert(Clinic.__table__), new_rows)
        session.commit()
    return name_to_id


def raw_row(clinic_id: str, item: ScrapedItem, price_kzt: float) -> dict:
    """Build a prices_raw row dict (price already converted to KZT)."""
    return {
        "id": uuid.uuid4().hex,
        "clinic_id": clinic_id,
        "service_name_raw": item.service_name_raw,
        "price_kzt": price_kzt,
        "currency": Currency.KZT,
        "duration_days": item.duration_days,
        "source_url": item.source_url,
        "parsed_at": datetime.utcnow(),
        "raw_payload": item.raw_payload or None,
    }


def bulk_upsert_raw(session: Session, rows: list[dict]) -> int:
    """UPSERT raw rows on (clinic_id, service_name_raw, price_kzt).

    On conflict, refresh parsed_at/duration_days/source_url (preserving the
    original row id and audit history). Returns the number of rows written.
    """
    if not rows:
        return 0

    dialect = session.get_bind().dialect.name
    if dialect == "postgresql":
        from sqlalchemy.dialects.postgresql import insert as dialect_insert
    else:  # sqlite (local dev) and anything else we treat like sqlite
        from sqlalchemy.dialects.sqlite import insert as dialect_insert

    conn = session.connection()
    written = 0
    for start in range(0, len(rows), RAW_UPSERT_BATCH):
        batch = rows[start:start + RAW_UPSERT_BATCH]
        stmt = dialect_insert(PriceRaw.__table__)
        stmt = stmt.on_conflict_do_update(
            index_elements=["clinic_id", "service_name_raw", "price_kzt"],
            set_={
                "parsed_at": stmt.excluded.parsed_at,
                "duration_days": stmt.excluded.duration_days,
                "source_url": stmt.excluded.source_url,
            },
        )
        conn.execute(stmt, batch)
        written += len(batch)
    session.commit()
    return written
