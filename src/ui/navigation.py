"""Navigation, session-state initialization, and shared sidebar chrome."""

from __future__ import annotations

import streamlit as st

from src.config.settings import APP_TITLE, APP_VERSION
from src.ui.icons import lucide_svg
from src.ui.styles import apply_global_styles

PAGE_PATHS: dict[str, str] = {
    "dashboard": "pages/dashboard.py",
    "find_jobs": "pages/find_jobs.py",
    "library": "pages/library.py",
    "resume_profile": "pages/resume_profile.py",
    "recommendations": "pages/recommendations.py",
    "settings": "pages/settings.py",
}


def init_session_state() -> None:
    """Initialize transient UI session-state defaults safely."""
    defaults: dict[str, object] = {
        "search_query": "",
        "search_location": "",
        "search_mode": "Live Search (Jooble)",
        "last_search_attempt": None,
        "last_search_response": None,
        "selected_job": None,
        "filter_keyword": "",
        "filter_location": "",
        "filter_company": "All",
        "filter_job_type": "All",
        "filter_posted_within": "All",
        "filter_min_salary": 0,
        "resume_profile": None,
        "layout_density": "Comfortable",
        "preview_ui_state": "None",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def render_sidebar_chrome() -> None:
    """Render shared brand header and Phase 1 status footer in the sidebar."""
    with st.sidebar:
        st.markdown(
            f"""
            <div class="jl-sidebar-brand">
                <div class="jl-sidebar-brand-title">
                    <span style="color: var(--jl-primary); display:inline-flex;">{lucide_svg("briefcase", size=19)}</span>
                    <span>{APP_TITLE}</span>
                </div>
                <div class="jl-sidebar-brand-sub">Career Discovery &amp; Resume Workspace</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            f"""
            <div class="jl-sidebar-footer">
                <strong>Phase 5 — Recommendations</strong><br/>
                Version: <code>{APP_VERSION}</code><br/>
                Explainable skill-overlap job matching active. SQLite saved-job persistence arrives in Phase 6.
            </div>
            """,
            unsafe_allow_html=True,
        )


def setup_page_shell() -> None:
    """Initialize session state, apply theme CSS, and render sidebar chrome."""
    init_session_state()
    compact = st.session_state.get("layout_density") == "Compact"
    apply_global_styles(compact_density=compact)
    render_sidebar_chrome()


def navigate_to(page_key: str) -> None:
    """Switch to a registered page by key."""
    target = PAGE_PATHS[page_key]
    st.switch_page(target)
