"""Broker-free scrape job queue (backed by the scrape_job table).

The API enqueues jobs; the worker process claims and runs them. Kept dialect-
agnostic (works on SQLite for local dev and PostgreSQL in prod). A single worker
is assumed; for multiple workers on PostgreSQL, switch claim_next_job to
``SELECT ... FOR UPDATE SKIP LOCKED``.
"""
from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlmodel import Session, select

from .models import ScrapeJob


def enqueue_job(session: Session, mode: str = "auto") -> ScrapeJob:
    """Append a pending job and return it."""
    job = ScrapeJob(mode=mode, status="pending")
    session.add(job)
    session.commit()
    session.refresh(job)
    return job


def claim_next_job(session: Session) -> Optional[ScrapeJob]:
    """Atomically (single-worker) take the oldest pending job -> running."""
    job = session.exec(
        select(ScrapeJob)
        .where(ScrapeJob.status == "pending")
        .order_by(ScrapeJob.created_at)
        .limit(1)
    ).first()
    if job is None:
        return None
    job.status = "running"
    job.started_at = datetime.utcnow()
    session.add(job)
    session.commit()
    session.refresh(job)
    return job


def finish_job(
    session: Session,
    job: ScrapeJob,
    status: str,
    result: Optional[dict] = None,
    error: Optional[str] = None,
) -> None:
    """Mark a job done/error with its result payload."""
    job.status = status
    job.result = result
    job.error = error
    job.finished_at = datetime.utcnow()
    session.add(job)
    session.commit()
