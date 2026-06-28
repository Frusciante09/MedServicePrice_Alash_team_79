"""Shared test fixtures.

Each test gets an isolated in-memory SQLite database (StaticPool keeps it on a
single connection so the schema persists for the test's lifetime). Tests that
exercise normalization call ``normalize_all(session)`` directly with this
session, so they never touch the real configured database.
"""
from __future__ import annotations

from datetime import datetime, timedelta

import pytest
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

from app import models  # noqa: F401  (registers tables on SQLModel.metadata)
from app.models import Clinic, PriceRaw, ServiceDictionary


@pytest.fixture
def engine():
    eng = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(eng)
    yield eng
    eng.dispose()


@pytest.fixture
def session(engine):
    with Session(engine) as s:
        yield s


@pytest.fixture
def make_service(session):
    """Factory: insert a ServiceDictionary row and return it."""

    def _make(name: str, *, synonyms=None, category="lab") -> ServiceDictionary:
        svc = ServiceDictionary(
            name=name,
            name_kz=name,
            name_en=name,
            category=category,
            synonyms=synonyms or [],
        )
        session.add(svc)
        session.commit()
        session.refresh(svc)
        return svc

    return _make


@pytest.fixture
def make_clinic(session):
    """Factory: insert a Clinic row and return it."""
    counter = {"n": 0}

    def _make(name: str | None = None, city: str = "Алматы") -> Clinic:
        counter["n"] += 1
        clinic = Clinic(
            clinic_name=name or f"Clinic {counter['n']}",
            city=city,
        )
        session.add(clinic)
        session.commit()
        session.refresh(clinic)
        return clinic

    return _make


@pytest.fixture
def make_raw(session):
    """Factory: insert a PriceRaw row. ``days_ago`` sets parsed_at relative to now."""

    def _make(
        clinic_id: str,
        service_name_raw: str,
        price_kzt: float,
        *,
        days_ago: float = 0,
    ) -> PriceRaw:
        raw = PriceRaw(
            clinic_id=clinic_id,
            service_name_raw=service_name_raw,
            price_kzt=price_kzt,
            parsed_at=datetime.utcnow() - timedelta(days=days_ago),
        )
        session.add(raw)
        session.commit()
        session.refresh(raw)
        return raw

    return _make
