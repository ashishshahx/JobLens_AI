"""Navigation, session-state initialization, and clean sidebar branding."""

from __future__ import annotations

import streamlit as st

from src.config.settings import APP_TITLE
from src.ui.icons import lucide_svg
from src.ui.styles import apply_global_styles

PAGE_PATHS: dict[str, str] = {
    "home": "pages/home.py",
    "job_search": "pages/job_search.py",
    "resume_analysis": "pages/resume_analysis.py",
    "recommendations": "pages/recommendations.py",
}


def init_session_state() -> None:
    """Initialize transient UI session-state defaults safely."""
    defaults: dict[str, object] = {
        "search_query": "",
        "search_location": "",
        "search_page": 1,
        "last_search_attempt": None,
        "last_search_response": None,
        "selected_job": None,
        "resume_profile": None,
        "resume_explicitly_cleared": False,
        "job_search_view": "Search Results",
        "filter_location": "All Locations",
        "filter_experience": "Any Experience",
        "filter_salary": "Any Salary",
        "filter_ft": False,
        "filter_pt": False,
        "filter_intern": False,
        "filter_contract": False,
        "sort_jobs_by": "Most Relevant",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def render_sidebar_chrome() -> None:
    """Render the clean JobLens AI logo and brand header in the sidebar."""
    with st.sidebar:
        st.markdown(
            f'<div class="jl-sidebar-brand"><span class="jl-sidebar-logo">{lucide_svg("briefcase", size=19)}</span><span class="jl-sidebar-brand-name">{APP_TITLE}</span></div>',
            unsafe_allow_html=True,
        )


def setup_page_shell() -> None:
    """Initialize session state, inject lavender SaaS CSS, and render sidebar brand."""
    init_session_state()
    apply_global_styles(compact_density=False)
    render_sidebar_chrome()


def navigate_to(page_key: str) -> None:
    """Switch to a registered page by key."""
    target = PAGE_PATHS[page_key]
    st.switch_page(target)
