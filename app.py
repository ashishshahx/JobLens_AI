"""JobLens AI — Main Streamlit Application Entry Point.

Configures the 4-page SaaS navigation shell (Home, Job Search, Resume Analysis,
Recommendations) while preserving Phase 0 configuration and health helpers.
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
            "pages/home.py",
            title="Home",
            icon=":material/home:",
            default=True,
        ),
        st.Page(
            "pages/job_search.py",
            title="Job Search",
            icon=":material/search:",
        ),
        st.Page(
            "pages/resume_analysis.py",
            title="Resume Analysis",
            icon=":material/description:",
        ),
        st.Page(
            "pages/recommendations.py",
            title="Recommendations",
            icon=":material/auto_awesome:",
        ),
    ]

    navigation = st.navigation(pages, position="sidebar")
    navigation.run()


if __name__ == "__main__":
    main()
