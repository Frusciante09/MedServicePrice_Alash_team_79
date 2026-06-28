"""Scraper registry — the single place that assembles all active scrapers.

Adding a source must never require editing the runner/worker. The runner imports
`load_scrapers()` only; this module decides what that set contains:

  * HANDWRITTEN  — scrapers with bespoke per-site selectors (unique markup).
  * config-driven — `BrandScraper`/`ConfigScraper` built from the networks config
    (one entry == one network), assembled in `app.scrapers.networks`.
"""
from __future__ import annotations

from .base import BaseScraper
from .helix import HelixScraper
from .invitro import InvitroScraper
from .kdl import KdlScraper
from .networks import build_config_scrapers
from .olymp import OlympScraper
from .sunkar import SunkarScraper
from .synevo import SynevoScraper

# Hand-written scrapers kept only where the markup is unique enough to need
# bespoke selectors. Everything else is config-driven (see networks.yaml).
HANDWRITTEN: list[BaseScraper] = [
    KdlScraper(),
    InvitroScraper(),
    OlympScraper(),
    HelixScraper(),
    SynevoScraper(),
    SunkarScraper(),
]


def load_scrapers() -> list[BaseScraper]:
    """Return every active scraper (hand-written + config-driven from YAML)."""
    return [*HANDWRITTEN, *build_config_scrapers()]
