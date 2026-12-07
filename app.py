"""JobLens AI — Main Streamlit Application Entry Point.

Configures the multipage navigation shell and delegates rendering to modular
page modules under ``pages/`` while preserving Phase 0 configuration and health
helpers.
"""

from __future__ import annotations

import streamlit as st

from src.config.settings import (
    APP_TITLE,
    get_health_status,
    load_configuration,
)

__all__ = ["APP_TITLE", "get_health_status", "load_configuration", "main"]


def main() -> None:
    """Configure page metadata and launch the JobLens AI navigation shell."""
    st.set_page_config(
        page_title=APP_TITLE,
        page_icon=":material/work:",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    pages = [
        st.Page(
            "pages/dashboard.py",
            title="Dashboard",
            icon=":material/dashboard:",
            default=True,
        ),
        st.Page(
            "pages/find_jobs.py",
            title="Find Jobs",
            icon=":material/search:",
        ),
        st.Page(
            "pages/library.py",
            title="My Library",
            icon=":material/bookmark:",
        ),
        st.Page(
            "pages/resume_profile.py",
            title="Resume & Profile",
            icon=":material/description:",
        ),
        st.Page(
            "pages/recommendations.py",
            title="Recommendations",
            icon=":material/recommend:",
        ),
        st.Page(
            "pages/settings.py",
            title="Settings",
            icon=":material/settings:",
        ),
    ]

    navigation = st.navigation(pages, position="sidebar")
    navigation.run()


if __name__ == "__main__":
    main()
