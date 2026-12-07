"""JobLens AI — Phase 0 Application Entry Point.

Minimal Streamlit shell providing basic page configuration and a truthful
application health and environment status view.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Any

import streamlit as st
from dotenv import load_dotenv

APP_TITLE = "JobLens AI"
PROJECT_ROOT = Path(__file__).resolve().parent
BASELINE_DIRECTORIES = ("src", "pages", "assets", "data", "tests", "docs")


def load_configuration() -> dict[str, str]:
    """Load local environment configuration without exposing secrets."""
    load_dotenv(dotenv_path=PROJECT_ROOT / ".env", override=False)
    return {
        "app_env": os.getenv("APP_ENV", "development"),
        "database_path": os.getenv("DATABASE_PATH", "data/job_lens.db"),
        "cache_ttl_minutes": os.getenv("CACHE_TTL_MINUTES", "60"),
        "request_timeout_seconds": os.getenv("REQUEST_TIMEOUT_SECONDS", "15"),
        "max_resume_size_mb": os.getenv("MAX_RESUME_SIZE_MB", "5"),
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


def render_health_section(health: dict[str, Any], config: dict[str, str]) -> None:
    """Render the Phase 0 application health and foundation status."""
    st.subheader("Application Health & Foundation Status")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Application Status", health["status"])
    with col2:
        st.metric("Python Runtime", health["python_version"])
    with col3:
        st.metric("Streamlit", health["streamlit_version"])

    st.divider()

    left, right = st.columns(2)
    with left:
        st.markdown("**Runtime & Configuration**")
        st.write(f"- Environment: `{health['app_env']}`")
        st.write(
            f"- `.env.example` present: `{'Yes' if health['env_example_present'] else 'No'}`"
        )
        st.write(
            f"- Local `.env` configured: `{'Yes' if health['env_file_present'] else 'No (using defaults)'}`"
        )
        st.write(f"- Configured DB path: `{config['database_path']}`")
        st.write(f"- Cache TTL (minutes): `{config['cache_ttl_minutes']}`")
        st.write(f"- Max resume size (MB): `{config['max_resume_size_mb']}`")

    with right:
        st.markdown("**Baseline Project Directories**")
        for folder, exists in health["directories"].items():
            state = "Present" if exists else "Missing"
            st.write(f"- `{folder}/`: **{state}**")


def main() -> None:
    """Configure and render the JobLens AI Streamlit entry point."""
    st.set_page_config(
        page_title=APP_TITLE,
        page_icon="🔎",
        layout="wide",
        initial_sidebar_state="collapsed",
    )

    config = load_configuration()
    health = get_health_status(config)

    st.title(APP_TITLE)
    st.caption(
        "Resume-based job search and explainable recommendation system — "
        "Phase 0 Foundation Shell"
    )

    st.info(
        "Phase 0 foundation is active. Job search, resume parsing, "
        "recommendations, and saved-job persistence will be added in upcoming phases."
    )

    render_health_section(health, config)


if __name__ == "__main__":
    main()
