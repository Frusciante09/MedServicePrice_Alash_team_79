"""FastAPI application entrypoint."""
from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session, func, select

from .api.routes import router
from .db import engine, init_db

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("app")


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    # One-time bootstrap so the demo is never empty on `docker-compose up`. This
    # is offline seed generation (fast), NOT recurring scraping — scheduled live
    # scrape and on-demand jobs run in the separate worker process (app.worker).
    from .models import Price

    with Session(engine) as session:
        count = session.exec(select(func.count()).select_from(Price)).one()
    if not count:
        logger.info("Empty DB detected -> running initial seed (fast, offline).")
        try:
            from .scrapers.run import scrape

            await scrape("seed")
        except Exception as exc:  # noqa: BLE001
            logger.error("Initial seed failed: %s", exc)
    yield


app = FastAPI(
    title="MedServicePrice.kz API",
    description="Агрегатор цен на медицинские услуги в Казахстане — «Aviasales для медицины».",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/admin/parse")
async def admin_parse(mode: str = "auto", sync: bool = False):
    """Trigger a parse run. mode = auto|seed|live.

    Default: enqueue a job for the worker (decoupled from the web process) and
    return its id. Pass ?sync=true to run inline (handy for local dev with no
    worker running).
    """
    if sync:
        from .scrapers.run import scrape

        return await scrape(mode)

    from .jobs import enqueue_job

    with Session(engine) as session:
        job = enqueue_job(session, mode)
    return {
        "job_id": job.id,
        "status": job.status,
        "mode": job.mode,
        "note": "queued; the worker will process it. Poll GET /admin/jobs/{job_id}.",
    }


@app.get("/admin/jobs/{job_id}")
def admin_job(job_id: str):
    """Status/result of a queued parse job."""
    from .models import ScrapeJob

    with Session(engine) as session:
        job = session.get(ScrapeJob, job_id)
        if job is None:
            raise HTTPException(404, "Job not found")
        return {
            "job_id": job.id,
            "mode": job.mode,
            "status": job.status,
            "result": job.result,
            "error": job.error,
            "created_at": job.created_at,
            "started_at": job.started_at,
            "finished_at": job.finished_at,
        }
