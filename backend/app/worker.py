"""Standalone scrape worker.

Runs in its own process (a separate docker-compose service) so heavy scraping
never competes with API request handling. It is the only place scraping runs:

  * its own APScheduler interval job ENQUEUES an 'auto' job every 2 hours;
  * POST /admin/parse on the API enqueues jobs too.
The worker polls the scrape_job queue and executes claimed jobs.

Run with:  python -m app.worker
"""
from __future__ import annotations

import asyncio
import logging
import os
import time

from apscheduler.schedulers.background import BackgroundScheduler

from .db import init_db, session_scope
from .jobs import claim_next_job, enqueue_job, finish_job
from .models import ScrapeJob
from .scrapers.run import scrape

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger("worker")

POLL_SECONDS = int(os.getenv("WORKER_POLL_SECONDS", "5"))
SCRAPE_INTERVAL_HOURS = int(os.getenv("SCRAPE_INTERVAL_HOURS", "2"))


def _enqueue_scheduled() -> None:
    with session_scope() as session:
        job = enqueue_job(session, "auto")
    logger.info("Scheduled scrape: enqueued auto scrape job %s", job.id)


def process_one() -> bool:
    """Claim and run a single pending job. Returns True if a job was processed."""
    with session_scope() as session:
        job = claim_next_job(session)
        if job is None:
            return False
        job_id, mode = job.id, job.mode

    logger.info("Running scrape job %s (mode=%s)", job_id, mode)
    result, status, error = None, "done", None
    try:
        result = asyncio.run(scrape(mode))
    except Exception as exc:  # noqa: BLE001 — record failure, keep the worker alive
        status, error = "error", f"{type(exc).__name__}: {exc}"
        logger.exception("Scrape job %s failed", job_id)

    with session_scope() as session:
        job = session.get(ScrapeJob, job_id)
        if job is not None:
            finish_job(session, job, status, result, error)
    logger.info("Job %s finished: %s", job_id, status)
    return True


def main() -> None:
    init_db()
    scheduler = BackgroundScheduler(timezone="Asia/Almaty")
    scheduler.add_job(
        _enqueue_scheduled,
        "interval",
        hours=SCRAPE_INTERVAL_HOURS,
        id="scheduled_scrape",
    )
    scheduler.start()
    logger.info(
        "Worker started (scrape every %s hours); polling every %ss.",
        SCRAPE_INTERVAL_HOURS,
        POLL_SECONDS,
    )
    try:
        while True:
            # Drain the queue, then idle. process_one() returns False when empty.
            if not process_one():
                time.sleep(POLL_SECONDS)
    except KeyboardInterrupt:
        logger.info("Worker shutting down.")
    finally:
        scheduler.shutdown(wait=False)


if __name__ == "__main__":
    main()
