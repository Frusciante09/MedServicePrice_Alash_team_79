"""Pydantic response schemas for the API."""
from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class ServiceOut(BaseModel):
    id: str
    name: str
    name_kz: str
    name_en: str
    category: str


class SearchResultOut(BaseModel):
    price_id: str
    clinic_id: str
    clinic_name: str
    city: str
    address: str
    phone: str
    working_hours: str
    latitude: Optional[float]
    longitude: Optional[float]
    source_url: str
    service_id: Optional[str]
    service_name: str          # canonical name (or raw if unmatched)
    service_name_raw: str
    price_kzt: float
    duration_days: Optional[int]
    parsed_at: datetime
    is_active: bool
    is_cheapest: bool = False


class ClinicServiceOut(BaseModel):
    price_id: str
    service_id: Optional[str]
    service_name: str
    service_name_raw: str
    category: Optional[str]
    price_kzt: float
    duration_days: Optional[int]
    parsed_at: datetime
    is_active: bool


class ClinicCardOut(BaseModel):
    clinic_id: str
    clinic_name: str
    city: str
    address: str
    phone: str
    working_hours: str
    latitude: Optional[float]
    longitude: Optional[float]
    source_url: str
    services: list[ClinicServiceOut]


class PriceHistoryOut(BaseModel):
    clinic_id: str
    clinic_name: str
    price_kzt: float
    parsed_at: datetime
