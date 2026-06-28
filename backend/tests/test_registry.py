"""Sanity checks for the scraper registry and injectable runner."""
from __future__ import annotations

import inspect

from app.scrapers.registry import HANDWRITTEN, load_scrapers
from app.scrapers.run import scrape


def test_registry_returns_all_scrapers():
    scrapers = load_scrapers()
    # 6 hand-written + the config-driven networks; never fewer than hand-written.
    assert len(scrapers) >= len(HANDWRITTEN)
    sources = {s.source for s in scrapers}
    assert "kdl.kz" in sources
    # every scraper exposes the BaseScraper contract
    for s in scrapers:
        assert hasattr(s, "clinics") and hasattr(s, "fetch_items")


def test_scrape_accepts_injected_scrapers():
    # The runner must let tests inject a custom scraper set (fault-tolerance test
    # depends on this); the signature should expose a `scrapers` parameter.
    params = inspect.signature(scrape).parameters
    assert "scrapers" in params
