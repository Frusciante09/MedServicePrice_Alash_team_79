"""Scraper health reporting, derived from the scraper_run log.

A source is considered healthy only if its MOST RECENT run produced data
(status == "ok"). Runs that errored or returned zero items mark the source as
broken so an operator can spot dead selectors quickly.
"""
from __future__ import annotations

from sqlmodel import Session, select

from .models import ScraperRun


def scraper_health(session: Session) -> dict:
    """Latest run per source + a broken-source rollup."""
    runs = session.exec(
        select(ScraperRun).order_by(ScraperRun.started_at.desc())
    ).all()

    latest: dict[str, ScraperRun] = {}
    for run in runs:
        latest.setdefault(run.source, run)  # first seen == most recent

    sources = []
    broken = []
    for source, run in sorted(latest.items()):
        sources.append({
            "source": source,
            "status": run.status,
            "clinics": run.clinics,
            "items": run.items,
            "duration_s": run.duration_s,
            "error": run.error,
            "last_run": run.started_at,
        })
        if run.status != "ok":
            broken.append(source)

    return {
        "total_sources": len(sources),
        "ok_count": len(sources) - len(broken),
        "broken_count": len(broken),
        "broken": broken,
        "sources": sources,
    }
