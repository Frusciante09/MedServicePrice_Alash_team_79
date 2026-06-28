"""Scraper runner.

Usage:
    python -m app.scrapers.run            # live attempt, seed fallback, normalize
    python -m app.scrapers.run --seed     # force offline seed data
    python -m app.scrapers.run --live     # live only, no seed fallback

Fault tolerant: a failure in one source/clinic never stops the others.
Writes only to prices_raw, then triggers normalization into prices.
"""
from __future__ import annotations

import argparse
import asyncio
import logging
import time
from datetime import datetime

import httpx
from sqlmodel import select

from ..config import SCRAPE_CONCURRENCY, USER_AGENT
from ..db import init_db, session_scope
from ..models import ScraperRun, ServiceDictionary
from ..normalize.normalizer import normalize_all
from .base import BaseScraper, ClinicInfo, DomainLimiter, ScrapedItem
from .persist import bulk_upsert_raw, raw_row, upsert_clinics
from .registry import load_scrapers

# Rows accumulated before a bulk UPSERT flush (bounds memory during a source).
WRITE_BATCH = 2_000

LOG_FILE = "scraper_errors.log"
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    handlers=[logging.FileHandler(LOG_FILE, encoding="utf-8"), logging.StreamHandler()],
)
logger = logging.getLogger("scrapers")

# USD -> KZT for currency conversion (spec: convert everything to KZT).
USD_TO_KZT = 480.0


def seed_dictionary(session) -> None:
    """Populate service_dictionary once (idempotent by canonical name)."""
    from ..data.service_dictionary import SERVICE_DICTIONARY

    existing = {s.name for s in session.exec(select(ServiceDictionary)).all()}
    fields = {"name", "name_kz", "name_en", "category", "synonyms"}
    added = 0
    for entry in SERVICE_DICTIONARY:
        if entry["name"] in existing:
            continue
        # `price`/`duration` live in the dict data for the seed generator only;
        # keep only the columns the DB model actually has.
        session.add(ServiceDictionary(**{k: v for k, v in entry.items() if k in fields}))
        added += 1
    session.commit()
    logger.info("Dictionary: %d entries added (total now in DB).", added)


def to_kzt(item: ScrapedItem) -> float:
    if item.currency == "USD":
        return round(item.price_kzt * USD_TO_KZT, 2)
    return item.price_kzt


async def run_one(scraper, clinic_info, mode: str) -> list[ScrapedItem]:
    """Get items for one clinic, with live->seed fallback."""
    if mode == "seed":
        return scraper.seed_items(clinic_info)
    try:
        items = await scraper.fetch_items(clinic_info)
        if items:
            logger.info("[%s] %s: %d items (live)", scraper.source,
                        clinic_info.clinic_name, len(items))
            return items
        if mode == "live":
            logger.warning("[%s] %s: 0 live items", scraper.source,
                           clinic_info.clinic_name)
            return []
        logger.info("[%s] %s: 0 live items -> seed fallback",
                    scraper.source, clinic_info.clinic_name)
        return scraper.seed_items(clinic_info)
    except Exception as exc:  # noqa: BLE001 — one failure must not stop others
        logger.error("[%s] %s | %s | %s", scraper.source,
                     clinic_info.source_url, type(exc).__name__, exc)
        if mode == "live":
            return []
        return scraper.seed_items(clinic_info)


async def _fetch_clinic(scraper, info, mode, sem):
    """Fetch one clinic under the global concurrency cap. Never raises: any error
    is returned so a single failure can't abort the whole gather."""
    async with sem:
        try:
            items = await run_one(scraper, info, mode)
            return info, items, None
        except Exception as exc:  # noqa: BLE001 — safety net around run_one
            return info, [], exc


async def _scrape_source(scraper, mode, sem, session) -> tuple[int, int]:
    """Scrape every clinic of one source concurrently and persist its rows.

    Returns (clinics_done, raw_written). Raises only if listing clinics fails,
    so the caller can record the source as broken without stopping others.
    """
    clinic_infos = scraper.clinics()
    name_to_id = upsert_clinics(session, clinic_infos)

    tasks = [
        asyncio.create_task(_fetch_clinic(scraper, info, mode, sem))
        for info in clinic_infos
    ]

    clinics_done = 0
    raw_written = 0
    rows: list[dict] = []
    # Consume as each clinic finishes so item lists are released promptly
    # (peak memory ~ in-flight fetches + WRITE_BATCH, not the whole source).
    for fut in asyncio.as_completed(tasks):
        info, items, err = await fut
        if err is not None:
            logger.error("[%s] %s fetch error: %s", scraper.source, info.clinic_name, err)
            continue
        clinic_id = name_to_id[info.clinic_name]
        rows.extend(raw_row(clinic_id, item, to_kzt(item)) for item in items)
        clinics_done += 1
        if len(rows) >= WRITE_BATCH:
            raw_written += bulk_upsert_raw(session, rows)
            rows.clear()
    raw_written += bulk_upsert_raw(session, rows)
    return clinics_done, raw_written


def _record_run(session, source, mode, started, t0, clinics, items, status, error) -> None:
    """Append a scraper_run row (health log). Best-effort: never aborts a run."""
    try:
        session.add(ScraperRun(
            source=source,
            mode=mode,
            status=status,
            clinics=clinics,
            items=items,
            duration_s=round(time.monotonic() - t0, 3),
            error=error,
            started_at=started,
            finished_at=datetime.utcnow(),
        ))
        session.commit()
    except Exception as exc:  # noqa: BLE001
        logger.warning("Could not record scraper_run for %s: %s", source, exc)
        session.rollback()


async def scrape(mode: str = "auto", scrapers: list[BaseScraper] | None = None) -> dict:
    init_db()
    if scrapers is None:
        scrapers = load_scrapers()

    sem = asyncio.Semaphore(SCRAPE_CONCURRENCY)
    limiter = DomainLimiter()  # spaces same-domain requests; SCRAPE_DELAY default
    raw_written = 0  # total raw rows upserted this run (inserted or refreshed)
    clinics_done = 0

    # Shared client => connection pooling; capped to the global concurrency.
    async with httpx.AsyncClient(
        follow_redirects=True,
        timeout=20,
        headers={"User-Agent": USER_AGENT},
        limits=httpx.Limits(max_connections=SCRAPE_CONCURRENCY),
    ) as client:
        with session_scope() as session:
            seed_dictionary(session)
            for scraper in scrapers:
                scraper._client = client
                scraper._limiter = limiter
                started = datetime.utcnow()
                t0 = time.monotonic()
                done = written = 0
                status, error = "ok", None
                try:
                    done, written = await _scrape_source(scraper, mode, sem, session)
                    if written == 0:
                        # Ran but produced nothing — likely broken markup / selectors.
                        status = "empty"
                except Exception as exc:  # noqa: BLE001 — broken source must not stop others
                    status, error = "error", f"{type(exc).__name__}: {exc}"
                    logger.error("[%s] source failed: %s", scraper.source, exc)
                    session.rollback()
                clinics_done += done
                raw_written += written
                _record_run(session, scraper.source, mode, started, t0,
                            done, written, status, error)
                logger.info("[%s] %s | clinics=%d items=%d in %.1fs",
                            scraper.source, status, done, written,
                            time.monotonic() - t0)

    # Normalize raw -> prices
    with session_scope() as session:
        stats = normalize_all(session)

    result = {"clinics_processed": clinics_done, "new_raw_rows": raw_written, **stats}
    logger.info("DONE: %s", result)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="MedServicePrice scraper")
    parser.add_argument("--seed", action="store_true", help="force offline seed data")
    parser.add_argument("--live", action="store_true", help="live only, no fallback")
    args = parser.parse_args()
    mode = "seed" if args.seed else "live" if args.live else "auto"
    asyncio.run(scrape(mode))


if __name__ == "__main__":
    main()
