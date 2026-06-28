"""Database models (SQLModel).

Two layers as required by the spec:
  * raw layer    -> prices_raw (everything scraped, kept for audit)
  * normalized   -> prices (mapped to the service dictionary, served to users)
"""
from __future__ import annotations

import uuid
from datetime import datetime
from enum import Enum
from typing import Optional

from sqlalchemy import Column, JSON, UniqueConstraint
from sqlmodel import Field, SQLModel


def _uuid() -> str:
    return str(uuid.uuid4())


class ServiceCategory(str, Enum):
    lab = "lab"
    doctor = "doctor"
    diagnostics = "diagnostics"
    procedure = "procedure"
    dental = "dental"


class Currency(str, Enum):
    KZT = "KZT"
    USD = "USD"


class Clinic(SQLModel, table=True):
    __tablename__ = "clinics"

    clinic_id: str = Field(default_factory=_uuid, primary_key=True)
    clinic_name: str = Field(index=True)
    city: str = Field(index=True)
    address: str = ""
    phone: str = ""
    working_hours: str = ""
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    source_url: str = ""


class ServiceDictionary(SQLModel, table=True):
    __tablename__ = "service_dictionary"

    id: str = Field(default_factory=_uuid, primary_key=True)
    name: str = Field(index=True)              # canonical RU name
    name_kz: str = ""                          # Kazakh name (for UI)
    name_en: str = ""                          # English name (for UI)
    category: ServiceCategory = Field(default=ServiceCategory.lab, index=True)
    # list[str] stored as JSON; includes RU/KZ/EN synonyms used for matching
    synonyms: list[str] = Field(default_factory=list, sa_column=Column(JSON))


class PriceRaw(SQLModel, table=True):
    __tablename__ = "prices_raw"
    __table_args__ = (
        UniqueConstraint(
            "clinic_id", "service_name_raw", "price_kzt", name="uq_raw_dedup"
        ),
    )

    id: str = Field(default_factory=_uuid, primary_key=True)
    clinic_id: str = Field(foreign_key="clinics.clinic_id", index=True)
    service_name_raw: str = Field(index=True)
    price_kzt: float
    currency: Currency = Field(default=Currency.KZT)
    duration_days: Optional[int] = None
    source_url: str = ""
    parsed_at: datetime = Field(default_factory=datetime.utcnow, index=True)
    raw_payload: Optional[dict] = Field(default=None, sa_column=Column(JSON))


class Price(SQLModel, table=True):
    __tablename__ = "prices"

    id: str = Field(default_factory=_uuid, primary_key=True)
    clinic_id: str = Field(foreign_key="clinics.clinic_id", index=True)
    service_id: Optional[str] = Field(
        default=None, foreign_key="service_dictionary.id", index=True
    )
    service_name_raw: str = ""           # kept for clinic-card display
    price_kzt: float
    duration_days: Optional[int] = None
    parsed_at: datetime = Field(default_factory=datetime.utcnow, index=True)
    is_active: bool = Field(default=True, index=True)


class ScraperRun(SQLModel, table=True):
    """One row per source per scrape run — the health/monitoring log.

    `status`: ok (items written) | empty (ran but 0 items — likely broken markup)
    | error (raised). The health report surfaces the latest run per source.
    """
    __tablename__ = "scraper_run"

    id: str = Field(default_factory=_uuid, primary_key=True)
    source: str = Field(index=True)
    mode: str = "auto"
    status: str = "ok"
    clinics: int = 0
    items: int = 0
    duration_s: float = 0.0
    error: Optional[str] = None
    started_at: datetime = Field(default_factory=datetime.utcnow, index=True)
    finished_at: Optional[datetime] = None


class ScrapeJob(SQLModel, table=True):
    """A queued scrape request. The API enqueues; the worker process executes.

    This is the lightweight, broker-free queue: cron (in the worker) and
    POST /admin/parse both append rows here, and the worker claims them.
    """
    __tablename__ = "scrape_job"

    id: str = Field(default_factory=_uuid, primary_key=True)
    mode: str = "auto"                       # auto | seed | live
    status: str = Field(default="pending", index=True)  # pending|running|done|error
    result: Optional[dict] = Field(default=None, sa_column=Column(JSON))
    error: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
