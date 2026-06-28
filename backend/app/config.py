"""Application configuration.

Reads settings from environment variables (or a local .env file).
Defaults to SQLite so the project runs on any machine without Docker/Postgres.
Set DATABASE_URL to a Postgres DSN (docker-compose does this) to use Postgres.
"""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

# Default: local SQLite file. Override with e.g.
#   postgresql+psycopg2://med:med@db:5432/medservice
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    f"sqlite:///{BASE_DIR / 'medservice.db'}",
)

# Data older than this many days is no longer shown as "current".
ACTIVE_DAYS = int(os.getenv("ACTIVE_DAYS", "30"))

# Fuzzy-match threshold for normalization (0-100).
FUZZY_THRESHOLD = int(os.getenv("FUZZY_THRESHOLD", "85"))

# Polite scraping delay between requests to the SAME domain (seconds).
SCRAPE_DELAY = float(os.getenv("SCRAPE_DELAY", "1.5"))

# Max number of clinic fetches in flight at once (across all sources).
SCRAPE_CONCURRENCY = int(os.getenv("SCRAPE_CONCURRENCY", "16"))

USER_AGENT = os.getenv(
    "USER_AGENT",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) MedServicePriceBot/1.0 "
    "(+https://medserviceprice.kz; research aggregator)",
)
