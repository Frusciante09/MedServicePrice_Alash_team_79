"""Scrape job queue: enqueue / claim (FIFO) / finish lifecycle."""
from __future__ import annotations

from app.jobs import claim_next_job, enqueue_job, finish_job
from app.models import ScrapeJob
from sqlmodel import select


def test_enqueue_creates_pending_job(session):
    job = enqueue_job(session, "live")
    assert job.status == "pending"
    assert job.mode == "live"
    assert job.id


def test_claim_is_fifo_and_marks_running(session):
    first = enqueue_job(session, "auto")
    second = enqueue_job(session, "seed")

    claimed = claim_next_job(session)
    assert claimed.id == first.id, "oldest pending claimed first"
    assert claimed.status == "running"
    assert claimed.started_at is not None

    # The second is still pending; the first is no longer claimable.
    again = claim_next_job(session)
    assert again.id == second.id

    # Nothing left.
    assert claim_next_job(session) is None


def test_finish_records_result(session):
    job = enqueue_job(session, "auto")
    claim_next_job(session)
    finish_job(session, job, "done", result={"normalized_rows": 42}, error=None)

    stored = session.exec(select(ScrapeJob).where(ScrapeJob.id == job.id)).one()
    assert stored.status == "done"
    assert stored.result == {"normalized_rows": 42}
    assert stored.finished_at is not None
