"""Application configuration and Phase 0 health inspection helpers."""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Any

import streamlit as st
from dotenv import load_dotenv

APP_TITLE = "JobLens AI"
APP_VERSION = "0.6.0-phase6"
PROJECT_ROOT = Path(__file__).resolve().parents[2]
BASELINE_DIRECTORIES = ("src", "pages", "assets", "data", "tests", "docs")


def load_configuration() -> dict[str, str]:
    """Load local environment configuration without exposing secrets."""
    load_dotenv(dotenv_path=PROJECT_ROOT / ".env", override=False)
    return {
        "app_env": os.getenv("APP_ENV", "development"),
        "database_path": os.getenv("DATABASE_PATH", "data/job_lens.db"),
        "cache_ttl_minutes": os.getenv("CACHE_TTL_MINUTES", "60"),
        "request_timeout_seconds": os.getenv("REQUEST_TIMEOUT_SECONDS", "15"),
        "max_resume_size_mb": os.getenv("MAX_RESUME_SIZE_MB", "10"),
        "jooble_api_base_url": os.getenv(
            "JOOBLE_API_BASE_URL", "https://in.jooble.org/api"
        ),
        "adzuna_country": os.getenv("ADZUNA_COUNTRY", "in"),
    }


def load_provider_credentials() -> dict[str, str]:
    """Load provider credentials from environment variables for server-side use only."""
    load_dotenv(dotenv_path=PROJECT_ROOT / ".env", override=False)
    return {
        "jooble_api_key": os.getenv("JOOBLE_API_KEY", "").strip(),
        "jooble_api_base_url": os.getenv(
            "JOOBLE_API_BASE_URL", "https://in.jooble.org/api"
        ).strip()
        or "https://in.jooble.org/api",
        "adzuna_app_id": os.getenv("ADZUNA_APP_ID", "").strip(),
        "adzuna_app_key": os.getenv("ADZUNA_APP_KEY", "").strip(),
        "adzuna_country": os.getenv("ADZUNA_COUNTRY", "in").strip().lower()
        or "in",
    }


def get_provider_config_status() -> dict[str, bool]:
    """Return boolean configuration presence for planned providers without reading values."""
    load_dotenv(dotenv_path=PROJECT_ROOT / ".env", override=False)
    return {
        "jooble": bool(os.getenv("JOOBLE_API_KEY", "").strip()),
        "adzuna": bool(
            os.getenv("ADZUNA_APP_ID", "").strip()
            and os.getenv("ADZUNA_APP_KEY", "").strip()
        ),
        "jsearch": bool(os.getenv("JSEARCH_API_KEY", "").strip()),
    }


def get_health_status(config: dict[str, str]) -> dict[str, Any]:
    """Collect factual runtime, workspace, and configuration status."""
    directories = {
        name: (PROJECT_ROOT / name).is_dir() for name in BASELINE_DIRECTORIES
    }
    return {
        "status": "Healthy" if all(directories.values()) else "Incomplete Setup",
        "python_version": sys.version.split()[0],
        "streamlit_version": st.__version__,
        "app_env": config["app_env"],
        "env_file_present": (PROJECT_ROOT / ".env").is_file(),
        "env_example_present": (PROJECT_ROOT / ".env.example").is_file(),
        "directories": directories,
    }
