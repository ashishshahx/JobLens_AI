"""JobLens AI — My Library page."""

from __future__ import annotations

import streamlit as st

from src.ui import (
    badge_html,
    render_card,
    render_empty_state,
    render_info_banner,
    render_page_header,
    render_section_header,
    setup_page_shell,
)


def render() -> None:
    """Render the My Library page."""
    setup_page_shell()

    render_page_header(
        title="My Library",
        subtitle=(
            "Organize saved job vacancies and track your personal watchlist status "
            "across sessions."
        ),
        badge_text="Phase 6 — Persistence Pending",
        badge_variant="upcoming",
    )

    render_section_header(
        title="Watchlist Status Labels (Upcoming)",
        subtitle=(
            "These user-managed labels will help organize saved roles without implying "
            "that JobLens AI submitted an application."
        ),
    )

    status_col1, status_col2, status_col3 = st.columns(3)
    with status_col1:
        render_card(
            title="Mark for Watch",
            description="Bookmark an interesting listing to review its requirements later.",
            icon="bookmark",
            badge_text="Mark for Watch",
            badge_variant="neutral",
            meta="Future status label (Phase 6)",
        )
    with status_col2:
        render_card(
            title="Watching",
            description="Keep track of roles you are actively preparing or tailoring your resume for.",
            icon="clock",
            badge_text="Watching",
            badge_variant="info",
            meta="Future status label (Phase 6)",
        )
    with status_col3:
        render_card(
            title="Watched",
            description="Mark listings you have already reviewed or followed up on externally.",
            icon="check-circle",
            badge_text="Watched",
            badge_variant="success",
            meta="Future status label (Phase 6)",
        )

    render_section_header(
        title="Saved Jobs",
        subtitle="Persistent SQLite storage for saved vacancies will be added in Phase 6.",
    )

    filter_col1, filter_col2 = st.columns([2, 1])
    with filter_col1:
        st.selectbox(
            "Filter saved jobs by watchlist status",
            options=["All Saved Jobs", "Mark for Watch", "Watching", "Watched"],
            disabled=True,
            key="library_status_filter_placeholder",
            help="Watchlist filtering activates after SQLite persistence is implemented in Phase 6.",
        )
    with filter_col2:
        st.markdown(
            f"<div style='padding-top: 1.85rem;'>{badge_html('0 Saved Jobs', variant='neutral')}</div>",
            unsafe_allow_html=True,
        )

    render_empty_state(
        title="No Saved Jobs Yet",
        description=(
            "Your library is currently empty. Once job search (Phase 2) and SQLite "
            "persistence (Phase 6) are implemented, you will be able to save jobs, "
            "prevent duplicate entries, and assign watchlist statuses."
        ),
        icon="bookmark",
        badge_text="Library Empty",
        badge_variant="neutral",
    )

    render_info_banner(
        title="User-Managed Labels Only",
        message=(
            "Watchlist statuses are personal tracking labels. JobLens AI redirects "
            "you to the provider's original URL to apply and never claims an application was submitted."
        ),
        variant="info",
    )


if __name__ == "__main__":
    render()
