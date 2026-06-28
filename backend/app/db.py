"""Database engine + session helpers."""
import logging
from contextlib import contextmanager

from sqlalchemy import text
from sqlmodel import Session, SQLModel, create_engine

from .config import DATABASE_URL

logger = logging.getLogger("db")

connect_args = {}
if DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

engine = create_engine(DATABASE_URL, echo=False, connect_args=connect_args)

# Indexes that may be missing on databases created before they were declared.
# Names match SQLAlchemy's `index=True` convention (ix_<table>_<column>), so on a
# fresh DB create_all() makes them first and these become no-ops. `CREATE INDEX
# IF NOT EXISTS` is supported by both SQLite and PostgreSQL.
_EXTRA_INDEXES = (
    ("ix_prices_is_active", "prices", "is_active"),
    ("ix_prices_parsed_at", "prices", "parsed_at"),
    ("ix_prices_raw_parsed_at", "prices_raw", "parsed_at"),
)


def ensure_indexes(bind=None) -> None:
    """Idempotently create performance indexes on an existing database."""
    bind = bind or engine
    with bind.begin() as conn:
        for name, table, column in _EXTRA_INDEXES:
            try:
                conn.execute(
                    text(f"CREATE INDEX IF NOT EXISTS {name} ON {table} ({column})")
                )
            except Exception as exc:  # noqa: BLE001 — a missing index must not crash boot
                logger.warning("Could not ensure index %s: %s", name, exc)


def init_db() -> None:
    # Import models so SQLModel registers the tables before create_all.
    from . import models  # noqa: F401

    SQLModel.metadata.create_all(engine)
    ensure_indexes()


def get_session():
    """FastAPI dependency."""
    with Session(engine) as session:
        yield session


@contextmanager
def session_scope():
    """Context-managed session for scripts/scrapers."""
    session = Session(engine)
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
