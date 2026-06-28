"""Normalization: map raw service names -> service_dictionary.

Matching algorithm (unchanged):
  1. lowercase + strip punctuation
  2. exact match against canonical names / synonyms
  3. substring containment (raw contains a known synonym)
  4. fuzzy match (rapidfuzz, token_set_ratio) above FUZZY_THRESHOLD
Matched   -> Price with service_id (one row per clinic+service, newest wins).
Unmatched -> Price with service_id = None (the "unmatched queue").

Why this is streamed (memory model):
  `prices_raw` is read in keyset-paginated chunks, so the full table is never
  held in RAM. The only state that must survive across chunks is:
    * ``best_matched`` — one entry per unique (clinic, service) pair, and
    * the matcher cache — one entry per DISTINCT raw name.
  Both are bounded by the catalogue (clinics x services / vocabulary), NOT by
  the number of scraped rows, so RAM stays ~constant as sources are added.
  Unmatched rows need no cross-chunk dedup, so they stream straight into the
  staging table instead of accumulating in a Python list.

Atomicity:
  New rows are built into ``prices_staging`` and swapped into ``prices`` inside
  one transaction (DELETE + INSERT ... SELECT). Readers see either the whole
  old dataset or the whole new one — never a half-rebuilt table. Any failure
  rolls back and leaves ``prices`` untouched.
"""
from __future__ import annotations

import re
import uuid
from datetime import datetime, timedelta

from rapidfuzz import fuzz, process
from sqlalchemy import Column, MetaData, Table, insert, text
from sqlalchemy import select as sa_select
from sqlmodel import Session, select

from ..config import ACTIVE_DAYS, FUZZY_THRESHOLD
from ..models import Price, PriceRaw, ServiceDictionary

_PUNCT = re.compile(r"[^\w\s]", re.UNICODE)
_SPACES = re.compile(r"\s+")

# Rows pushed to the DB per bulk statement. Bounds the size of any in-memory
# parameter list independently of the total row count.
INSERT_BATCH = 5_000

# Columns carried from staging into prices (order matters for INSERT ... SELECT).
_PRICE_COLUMNS = (
    "id", "clinic_id", "service_id", "service_name_raw",
    "price_kzt", "duration_days", "parsed_at", "is_active",
)


def clean(text: str) -> str:
    text = (text or "").lower().strip()
    text = _PUNCT.sub(" ", text)
    text = _SPACES.sub(" ", text)
    return text.strip()


class Matcher:
    """Cleaned synonym/name -> service_id lookup, with a per-name result cache."""

    def __init__(self, services: list[ServiceDictionary]):
        self.services = services
        self.lookup: dict[str, str] = {}
        for svc in services:
            keys = [svc.name, svc.name_kz, svc.name_en, *(svc.synonyms or [])]
            for key in keys:
                ck = clean(key)
                if ck:
                    self.lookup.setdefault(ck, svc.id)
        self._choices = list(self.lookup.keys())
        # Result cache keyed by the cleaned raw name. Bounded by the number of
        # DISTINCT raw names (not rows), and turns the O(keys) substring scan +
        # fuzzy call into a one-off cost per distinct name — the main reason
        # normalization stays fast as sources multiply.
        self._cache: dict[str, tuple[str | None, float]] = {}

    def match(self, raw_name: str) -> tuple[str | None, float]:
        ck = clean(raw_name)
        if not ck:
            return None, 0.0
        cached = self._cache.get(ck)
        if cached is not None:
            return cached
        result = self._match_uncached(ck)
        self._cache[ck] = result
        return result

    def _match_uncached(self, ck: str) -> tuple[str | None, float]:
        # 1) exact
        if ck in self.lookup:
            return self.lookup[ck], 100.0
        # 2) substring containment (raw contains a known synonym)
        for choice, sid in self.lookup.items():
            if len(choice) >= 4 and choice in ck:
                return sid, 95.0
        # 3) fuzzy
        best = process.extractOne(ck, self._choices, scorer=fuzz.token_set_ratio)
        if best and best[1] >= FUZZY_THRESHOLD:
            return self.lookup[best[0]], float(best[1])
        return None, best[1] if best else 0.0


def _make_staging_table() -> Table:
    """A bare clone of `prices` (correct per-dialect column types, no FK/index)
    used purely as a bulk-load buffer."""
    meta = MetaData()
    cols = [
        Column(c.name, c.type, primary_key=c.primary_key)
        for c in Price.__table__.columns
    ]
    return Table("prices_staging", meta, *cols)


def normalize_all(session: Session, chunk_size: int = 10_000) -> dict:
    """Rebuild the `prices` table from `prices_raw` (streamed + atomic swap)."""
    services = session.exec(select(ServiceDictionary)).all()
    matcher = Matcher(services)
    cutoff = datetime.utcnow() - timedelta(days=ACTIVE_DAYS)

    conn = session.connection()
    staging = _make_staging_table()
    staging.drop(bind=conn, checkfirst=True)  # clear any leftover from a crash
    staging.create(bind=conn)

    raw = PriceRaw.__table__.c
    read_base = sa_select(
        raw.id, raw.clinic_id, raw.service_name_raw,
        raw.price_kzt, raw.duration_days, raw.parsed_at,
    ).order_by(raw.id)

    best_matched: dict[tuple[str, str], dict] = {}
    unmatched_buffer: list[dict] = []
    raw_rows = matched = unmatched = 0
    last_id = ""

    def flush_unmatched() -> None:
        if unmatched_buffer:
            conn.execute(insert(staging), unmatched_buffer)
            unmatched_buffer.clear()

    # --- stream prices_raw in keyset-paginated chunks --------------------
    while True:
        rows = conn.execute(read_base.where(raw.id > last_id).limit(chunk_size)).all()
        if not rows:
            break
        for row in rows:
            raw_rows += 1
            service_id, _ = matcher.match(row.service_name_raw)
            if service_id:
                matched += 1
                key = (row.clinic_id, service_id)
                cur = best_matched.get(key)
                # Keep the MOST RECENT offer per (clinic, service). This holds
                # even when duplicates land in different chunks, because the
                # accumulator persists across the whole stream.
                if cur is None or row.parsed_at > cur["parsed_at"]:
                    best_matched[key] = {
                        "service_id": service_id,
                        "service_name_raw": row.service_name_raw,
                        "price_kzt": row.price_kzt,
                        "duration_days": row.duration_days,
                        "parsed_at": row.parsed_at,
                    }
            else:
                unmatched += 1
                unmatched_buffer.append({
                    "id": uuid.uuid4().hex,
                    "clinic_id": row.clinic_id,
                    "service_id": None,
                    "service_name_raw": row.service_name_raw,
                    "price_kzt": row.price_kzt,
                    "duration_days": row.duration_days,
                    "parsed_at": row.parsed_at,
                    "is_active": row.parsed_at >= cutoff,
                })
                if len(unmatched_buffer) >= INSERT_BATCH:
                    flush_unmatched()
        last_id = rows[-1].id
        if len(rows) < chunk_size:
            break

    flush_unmatched()

    # --- flush the deduped matched rows (bounded by unique pairs) --------
    matched_batch: list[dict] = []
    for (clinic_id, _service_id), rec in best_matched.items():
        matched_batch.append({
            "id": uuid.uuid4().hex,
            "clinic_id": clinic_id,
            "service_id": rec["service_id"],
            "service_name_raw": rec["service_name_raw"],
            "price_kzt": rec["price_kzt"],
            "duration_days": rec["duration_days"],
            "parsed_at": rec["parsed_at"],
            "is_active": rec["parsed_at"] >= cutoff,
        })
        if len(matched_batch) >= INSERT_BATCH:
            conn.execute(insert(staging), matched_batch)
            matched_batch.clear()
    if matched_batch:
        conn.execute(insert(staging), matched_batch)

    # --- atomic swap: replace prices with staging in one transaction -----
    cols = ", ".join(_PRICE_COLUMNS)
    conn.execute(text("DELETE FROM prices"))
    conn.execute(text(f"INSERT INTO prices ({cols}) SELECT {cols} FROM prices_staging"))
    staging.drop(bind=conn, checkfirst=True)
    session.commit()

    return {
        "raw_rows": raw_rows,
        "matched": matched,
        "unmatched": unmatched,
        "normalized_rows": len(best_matched) + unmatched,
        "deduped": matched - len(best_matched),
        "dictionary_size": len(services),
    }
