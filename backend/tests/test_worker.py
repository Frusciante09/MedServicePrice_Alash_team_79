"""Worker drains the job queue: claim -> run -> mark done with result."""
from __future__ import annotations

import app.db as db_module
import app.worker as worker_mod
from app.jobs import enqueue_job
from app.models import ScrapeJob
from sqlmodel import Session, SQLModel, create_engine


async def _fake_scrape(mode):
    return {"mode": mode, "normalized_rows": 7}


def test_process_one_runs_and_completes_job(tmp_path, monkeypatch):
    eng = create_engine(
        f"sqlite:///{tmp_path / 'w.db'}",
        connect_args={"check_same_thread": False},
    )
    SQLModel.metadata.create_all(eng)
    monkeypatch.setattr(db_module, "engine", eng)
    # Stub the heavy scrape so the worker logic is tested in isolation.
    monkeypatch.setattr(worker_mod, "scrape", _fake_scrape)

    with Session(eng) as s:
        job_id = enqueue_job(s, "seed").id

    assert worker_mod.process_one() is True   # claimed + ran the job
    assert worker_mod.process_one() is False  # queue now drained

    with Session(eng) as s:
        done = s.get(ScrapeJob, job_id)
    assert done.status == "done"
    assert done.result == {"mode": "seed", "normalized_rows": 7}
    assert done.finished_at is not None


def test_process_one_records_error(tmp_path, monkeypatch):
    eng = create_engine(
        f"sqlite:///{tmp_path / 'we.db'}",
        connect_args={"check_same_thread": False},
    )
    SQLModel.metadata.create_all(eng)
    monkeypatch.setattr(db_module, "engine", eng)

    async def _boom(mode):
        raise RuntimeError("scrape blew up")

    monkeypatch.setattr(worker_mod, "scrape", _boom)

    with Session(eng) as s:
        job_id = enqueue_job(s, "auto").id

    assert worker_mod.process_one() is True

    with Session(eng) as s:
        job = s.get(ScrapeJob, job_id)
    assert job.status == "error"
    assert "scrape blew up" in job.error
