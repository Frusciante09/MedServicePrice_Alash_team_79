"""ensure_indexes() must idempotently retrofit indexes onto an existing DB."""
from __future__ import annotations

from sqlalchemy import text
from sqlalchemy.pool import StaticPool
from sqlmodel import SQLModel, create_engine

from app import models  # noqa: F401
from app.db import _EXTRA_INDEXES, ensure_indexes

REQUIRED = {
    # retrofitted by ensure_indexes
    "ix_prices_is_active",
    "ix_prices_parsed_at",
    "ix_prices_raw_parsed_at",
    # pre-existing (declared via index=True)
    "ix_prices_service_id",
    "ix_prices_clinic_id",
    "ix_prices_raw_clinic_id",
    "ix_prices_raw_service_name_raw",
}
# NOTE: the (clinic_id, service_name_raw, price_kzt) UniqueConstraint (uq_raw_dedup)
# is enforced in SQLite via an internal sqlite_autoindex_* entry, not a named
# index, so it is verified by the upsert tests rather than by name here.


def _index_names(eng) -> set[str]:
    with eng.connect() as conn:
        rows = conn.execute(
            text("SELECT name FROM sqlite_master WHERE type='index'")
        ).all()
    return {r[0] for r in rows}


def test_ensure_indexes_retrofits_missing_indexes():
    eng = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    SQLModel.metadata.create_all(eng)

    # Simulate a database created before the new indexes existed.
    with eng.begin() as conn:
        for name, _table, _col in _EXTRA_INDEXES:
            conn.execute(text(f"DROP INDEX IF EXISTS {name}"))
    after_drop = _index_names(eng)
    assert "ix_prices_is_active" not in after_drop

    # Retrofit, twice, to prove idempotency.
    ensure_indexes(bind=eng)
    ensure_indexes(bind=eng)

    names = _index_names(eng)
    assert REQUIRED <= names, f"missing: {REQUIRED - names}"
    eng.dispose()
