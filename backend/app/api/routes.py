"""API routes."""
from __future__ import annotations

from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select

from ..config import ACTIVE_DAYS
from ..db import get_session
from ..models import Clinic, Price, ServiceDictionary
from ..monitoring import scraper_health
from ..schemas import (
    ClinicCardOut,
    ClinicServiceOut,
    PriceHistoryOut,
    SearchResultOut,
    ServiceOut,
)

router = APIRouter()


@router.get("/services", response_model=list[ServiceOut])
def services(
    q: str = Query("", description="autocomplete query (any language)"),
    limit: int = 20,
    session: Session = Depends(get_session),
):
    """Autocomplete over the service dictionary (matches RU/KZ/EN + synonyms)."""
    stmt = select(ServiceDictionary)
    rows = session.exec(stmt).all()
    ql = q.strip().lower()
    if ql:
        def matches(s: ServiceDictionary) -> bool:
            hay = " ".join(
                [s.name, s.name_kz, s.name_en, *(s.synonyms or [])]
            ).lower()
            return ql in hay
        rows = [s for s in rows if matches(s)]
    rows = sorted(rows, key=lambda s: s.name)[:limit]
    return [
        ServiceOut(
            id=s.id, name=s.name, name_kz=s.name_kz,
            name_en=s.name_en, category=s.category.value,
        )
        for s in rows
    ]


@router.get("/search", response_model=list[SearchResultOut])
def search(
    service_id: Optional[str] = None,
    q: Optional[str] = Query(None, description="free-text fallback if no service_id"),
    city: Optional[str] = None,
    category: Optional[str] = None,
    price_min: Optional[float] = None,
    price_max: Optional[float] = None,
    sort: str = Query("price_asc", description="price_asc|price_desc|date_desc"),
    only_active: bool = True,
    limit: int = 200,
    session: Session = Depends(get_session),
):
    """Search clinic prices for a service. Highlights the cheapest active offer."""
    stmt = (
        select(Price, Clinic, ServiceDictionary)
        .join(Clinic, Price.clinic_id == Clinic.clinic_id)
        .join(
            ServiceDictionary,
            Price.service_id == ServiceDictionary.id,
            isouter=True,
        )
    )
    # Free-text resolution is done in Python: SQLite's lower() (used by ILIKE)
    # is ASCII-only and does NOT case-fold Cyrillic/Kazakh, so DB-side ILIKE is
    # unreliable for multilingual text. We resolve `q` to service ids via the
    # dictionary (incl. synonyms) and also match the raw name, all Unicode-aware.
    q_norm = (q or "").strip().casefold()
    matched_service_ids: set[str] = set()
    narrowed_by_q = False
    if q and not service_id:
        for s in session.exec(select(ServiceDictionary)).all():
            hay = " ".join(
                [s.name, s.name_kz, s.name_en, *(s.synonyms or [])]
            ).casefold()
            if q_norm in hay:
                matched_service_ids.add(s.id)
        # Narrow in SQL by the matched services so we don't scan every price row
        # (important at 50k+ rows). Raw-name-only matches are covered because seed
        # raw names are drawn from the dictionary synonyms. If nothing matched the
        # dictionary, fall back to a Python raw-name scan below.
        if matched_service_ids:
            stmt = stmt.where(Price.service_id.in_(matched_service_ids))
            narrowed_by_q = True

    if service_id:
        stmt = stmt.where(Price.service_id == service_id)
    if city:
        stmt = stmt.where(Clinic.city == city)
    if category:
        stmt = stmt.where(ServiceDictionary.category == category)
    if price_min is not None:
        stmt = stmt.where(Price.price_kzt >= price_min)
    if price_max is not None:
        stmt = stmt.where(Price.price_kzt <= price_max)
    if only_active:
        stmt = stmt.where(Price.is_active == True)  # noqa: E712

    rows = session.exec(stmt).all()

    results = []
    for price, clinic, svc in rows:
        # If q matched the dictionary we've already narrowed in SQL. Only when it
        # didn't (rare) do we Python-filter the raw names (Unicode-aware).
        if q and not service_id and not narrowed_by_q:
            if q_norm not in (price.service_name_raw or "").casefold():
                continue
        results.append(
            SearchResultOut(
                price_id=price.id,
                clinic_id=clinic.clinic_id,
                clinic_name=clinic.clinic_name,
                city=clinic.city,
                address=clinic.address,
                phone=clinic.phone,
                working_hours=clinic.working_hours,
                latitude=clinic.latitude,
                longitude=clinic.longitude,
                source_url=clinic.source_url,
                service_id=price.service_id,
                service_name=svc.name if svc else price.service_name_raw,
                service_name_raw=price.service_name_raw,
                price_kzt=price.price_kzt,
                duration_days=price.duration_days,
                parsed_at=price.parsed_at,
                is_active=price.is_active,
            )
        )

    reverse = sort == "price_desc"
    if sort == "date_desc":
        results.sort(key=lambda r: r.parsed_at, reverse=True)
    else:
        results.sort(key=lambda r: r.price_kzt, reverse=reverse)

    # highlight cheapest active offer
    active_prices = [r.price_kzt for r in results if r.is_active]
    if active_prices:
        cheapest = min(active_prices)
        for r in results:
            if r.is_active and r.price_kzt == cheapest:
                r.is_cheapest = True
                break
    return results[:limit]


@router.get("/clinics/{clinic_id}", response_model=ClinicCardOut)
def clinic_card(clinic_id: str, session: Session = Depends(get_session)):
    clinic = session.get(Clinic, clinic_id)
    if not clinic:
        raise HTTPException(404, "Clinic not found")
    rows = session.exec(
        select(Price, ServiceDictionary)
        .join(
            ServiceDictionary,
            Price.service_id == ServiceDictionary.id,
            isouter=True,
        )
        .where(Price.clinic_id == clinic_id, Price.is_active == True)  # noqa: E712
    ).all()
    services_out = [
        ClinicServiceOut(
            price_id=p.id,
            service_id=p.service_id,
            service_name=svc.name if svc else p.service_name_raw,
            service_name_raw=p.service_name_raw,
            category=svc.category.value if svc else None,
            price_kzt=p.price_kzt,
            duration_days=p.duration_days,
            parsed_at=p.parsed_at,
            is_active=p.is_active,
        )
        for p, svc in rows
    ]
    services_out.sort(key=lambda s: (s.category or "zzz", s.service_name))
    return ClinicCardOut(
        clinic_id=clinic.clinic_id,
        clinic_name=clinic.clinic_name,
        city=clinic.city,
        address=clinic.address,
        phone=clinic.phone,
        working_hours=clinic.working_hours,
        latitude=clinic.latitude,
        longitude=clinic.longitude,
        source_url=clinic.source_url,
        services=services_out,
    )


@router.get("/prices/{service_id}/history", response_model=list[PriceHistoryOut])
def price_history(service_id: str, session: Session = Depends(get_session)):
    rows = session.exec(
        select(Price, Clinic)
        .join(Clinic, Price.clinic_id == Clinic.clinic_id)
        .where(Price.service_id == service_id)
        .order_by(Price.parsed_at)
    ).all()
    return [
        PriceHistoryOut(
            clinic_id=c.clinic_id,
            clinic_name=c.clinic_name,
            price_kzt=p.price_kzt,
            parsed_at=p.parsed_at,
        )
        for p, c in rows
    ]


@router.get("/cities", response_model=list[str])
def cities(session: Session = Depends(get_session)):
    rows = session.exec(select(Clinic.city).distinct()).all()
    return sorted({c for c in rows if c})


@router.get("/health/scrapers")
def health_scrapers(session: Session = Depends(get_session)):
    """Per-source scraper health: latest run status + broken-source rollup."""
    return scraper_health(session)


@router.get("/meta")
def meta(session: Session = Depends(get_session)):
    """Lightweight stats for the UI / demo."""
    from sqlmodel import func

    n_clinics = session.exec(select(func.count()).select_from(Clinic)).one()
    n_prices = session.exec(select(func.count()).select_from(Price)).one()
    n_services = session.exec(
        select(func.count()).select_from(ServiceDictionary)
    ).one()
    last = session.exec(select(func.max(Price.parsed_at))).one()
    return {
        "clinics": n_clinics,
        "prices": n_prices,
        "dictionary": n_services,
        "active_days": ACTIVE_DAYS,
        "last_updated": last,
    }
