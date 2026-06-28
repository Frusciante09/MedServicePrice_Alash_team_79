"""Config-driven networks: YAML loader, registry wiring, live-selector parsing."""
from __future__ import annotations

from bs4 import BeautifulSoup

from app.scrapers.base import ClinicInfo
from app.scrapers.networks import (
    BrandConfig,
    ConfigScraper,
    LiveConfig,
    build_config_scrapers,
    load_brand_configs,
)
from app.scrapers.registry import load_scrapers


def test_yaml_loader_reads_default_networks():
    cfgs = load_brand_configs()
    sources = {c.source for c in cfgs}
    assert {"inviva.kz", "cmd.kz", "biomed.kz", "interteach.kz"} <= sources
    # ("all",) categories round-trip from YAML [all]
    diag = next(c for c in cfgs if c.source == "diagnostika.kz")
    assert diag.categories == ("all",)


def test_registry_merges_handwritten_and_config():
    sources = {s.source for s in load_scrapers()}
    assert "kdl.kz" in sources          # hand-written
    assert "inviva.kz" in sources       # config-driven


def test_adding_one_yaml_entry_adds_one_scraper(tmp_path):
    cfg_file = tmp_path / "networks.yaml"
    cfg_file.write_text(
        """
networks:
  - source: newnet.kz
    brand: NewNet
    domain: newnet.kz
    n_cities: 2
    categories: [lab]
    premium: 1.0
    branches_big: 1
    branches_small: 1
    coverage: 0.5
""",
        encoding="utf-8",
    )
    scrapers = build_config_scrapers(cfg_file)
    assert len(scrapers) == 1
    assert scrapers[0].source == "newnet.kz"
    # and it produces clinics without touching core code
    assert scrapers[0].clinics()


async def test_config_scraper_parses_live_selectors(monkeypatch):
    cfg = BrandConfig(
        source="t.kz", brand="T", domain="t.kz", n_cities=1,
        categories=("lab",), premium=1.0, branches_big=1, branches_small=1,
        coverage=1.0,
        live=LiveConfig(price_paths=("/price",), row_selector="table tr"),
    )
    scraper = ConfigScraper(cfg)

    html = (
        "<table>"
        "<tr><td>Глюкоза</td><td>1 500 ₸</td></tr>"
        "<tr><td>ОАК</td><td>2 500</td></tr>"
        "<tr><td>no price here</td></tr>"  # skipped: <2 cells
        "</table>"
    )

    async def fake_get_soup(url):
        assert url == "https://t.kz/price"
        return BeautifulSoup(html, "html.parser")

    monkeypatch.setattr(scraper, "get_soup", fake_get_soup)
    items = await scraper.fetch_items(ClinicInfo("c", "Алматы"))

    assert {i.service_name_raw for i in items} == {"Глюкоза", "ОАК"}
    assert {i.price_kzt for i in items} == {1500.0, 2500.0}


async def test_config_scraper_without_live_is_seed_only():
    cfg = BrandConfig(
        source="t.kz", brand="T", domain="t.kz", n_cities=1,
        categories=("lab",), premium=1.0, branches_big=1, branches_small=1,
        coverage=1.0,
    )
    scraper = ConfigScraper(cfg)
    assert await scraper.fetch_items(ClinicInfo("c", "Алматы")) == []
    assert scraper.seed_items(scraper.clinics()[0])  # seed still works
