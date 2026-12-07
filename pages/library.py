"""JobLens AI — My Library page (Phase 6: SQLite Persistence & Watchlist)."""

from __future__ import annotations

from html import escape

import streamlit as st

from src.config.settings import load_configuration
from src.database import (
    WATCHLIST_STATUSES,
    SavedJobRecord,
    SavedJobsRepository,
)
from src.ui import (
    badge_html,
    render_empty_state,
    render_error_state,
    render_info_banner,
    render_page_header,
    render_section_header,
    setup_page_shell,
)

_STATUS_BADGE_VARIANTS = {
    "Mark for Watch": "neutral",
    "Watching": "info",
    "Watched": "success",
}


def _render_saved_job_card(
    record: SavedJobRecord,
    repo: SavedJobsRepository,
    index: int,
) -> None:
    """Render a persisted saved-job card with watchlist status and Apply Now."""
    company = record.company or "Not provided"
    location = record.location or "Not provided"
    job_type = record.job_type or "Not provided"
    posted_date = record.posted_date[:10] if record.posted_date else "Not provided"
    is_demo = record.data_status.lower() == "demo"

    origin_variant = {
        "live": "success",
        "cached": "info",
        "stale": "warning",
        "demo": "upcoming",
    }.get(record.data_status.lower(), "neutral")
    origin_badge = badge_html(
        f"{record.data_status.upper()} · {record.provider}",
        variant=origin_variant,
    )
    status_badge = badge_html(
        record.user_status,
        variant=_STATUS_BADGE_VARIANTS.get(record.user_status, "neutral"),
    )

    with st.container(border=True):
        top_left, top_right = st.columns([2.8, 1.5])
        with top_left:
            st.markdown(f"**{escape(record.title)}**")
            st.caption(
                f"{company} · {location} · {job_type} · Posted: {posted_date} · "
                f"Saved: {record.saved_at[:10]}"
            )
        with top_right:
            st.markdown(
                f"<div style='text-align:right;'>{status_badge} {origin_badge}</div>",
                unsafe_allow_html=True,
            )

        if is_demo:
            st.caption("DEMO DATA — Illustrative sample listing, not a real vacancy.")

        c_status, c_update, c_remove, c_apply = st.columns([1.6, 0.9, 0.8, 1.1])
        with c_status:
            default_idx = (
                WATCHLIST_STATUSES.index(record.user_status)
                if record.user_status in WATCHLIST_STATUSES
                else 0
            )
            chosen_status = st.selectbox(
                "Watchlist Status",
                options=list(WATCHLIST_STATUSES),
                index=default_idx,
                key=f"lib_status_select_{index}_{record.id}",
                label_visibility="collapsed",
            )
        with c_update:
            if st.button(
                "Update Status",
                key=f"lib_status_update_{index}_{record.id}",
                use_container_width=True,
            ):
                res = repo.update_status(record.provider, record.job_id, chosen_status)
                if res.ok:
                    st.rerun()
                elif res.error_message:
                    render_error_state("Database Error", res.error_message)
        with c_remove:
            if st.button(
                "Remove",
                key=f"lib_remove_{index}_{record.id}",
                use_container_width=True,
            ):
                res = repo.remove_job(record.provider, record.job_id)
                if res.ok:
                    st.rerun()
                elif res.error_message:
                    render_error_state("Database Error", res.error_message)
        with c_apply:
            if is_demo:
                st.button(
                    "Apply Disabled (Demo)",
                    disabled=True,
                    key=f"lib_apply_demo_{index}_{record.id}",
                    use_container_width=True,
                )
            elif record.job_url:
                st.link_button(
                    "Apply Now",
                    url=record.job_url,
                    type="primary",
                    use_container_width=True,
                )
            else:
                st.button(
                    "Apply Link Unavailable",
                    disabled=True,
                    key=f"lib_apply_missing_{index}_{record.id}",
                    use_container_width=True,
                )


def render() -> None:
    """Render the My Library page."""
    setup_page_shell()
    db_path = load_configuration()["database_path"]
    repo = SavedJobsRepository(db_path)

    render_page_header(
        title="My Library",
        subtitle=(
            "Review saved job vacancies and manage your personal watchlist status "
            "across sessions with local SQLite persistence."
        ),
        badge_text="Phase 6 — SQLite Active",
        badge_variant="success",
    )

    render_section_header(
        title="Saved Jobs",
        subtitle="Only minimal job metadata is stored locally; resume data is never persisted.",
    )

    filter_col1, filter_col2 = st.columns([2, 1])
    with filter_col1:
        status_filter = st.selectbox(
            "Filter saved jobs by watchlist status",
            options=["All Saved Jobs", *WATCHLIST_STATUSES],
            key="library_status_filter",
        )
    list_res = repo.list_saved_jobs(status_filter=status_filter)
    records = list_res.data or []

    with filter_col2:
        st.markdown(
            f"<div style='padding-top: 1.85rem;'>{badge_html(f'{len(records)} Saved Job(s)', variant='info' if records else 'neutral')}</div>",
            unsafe_allow_html=True,
        )

    if not list_res.ok and list_res.error_message:
        render_error_state(
            title="Unable to Load Library",
            message=list_res.error_message,
        )
        return

    if not records:
        render_empty_state(
            title="No Saved Jobs Found",
            description=(
                "No saved jobs match the current filter. Save listings from Find Jobs "
                "or Recommendations to track them here across restarts."
            ),
            icon="bookmark",
            badge_text="Library Empty",
            badge_variant="neutral",
        )
    else:
        for idx, record in enumerate(records):
            _render_saved_job_card(record, repo, index=idx)

        st.divider()
        with st.expander("Library Data Management"):
            st.caption(
                f"Saved jobs are stored locally in `{db_path}`. "
                "Removing items or clearing the library deletes only your saved list."
            )
            confirm_clear = st.checkbox(
                "Confirm clearing all saved jobs from SQLite",
                key="confirm_clear_library_chk",
            )
            if st.button(
                "Clear Saved Library",
                disabled=not confirm_clear,
                key="clear_library_btn",
            ):
                clear_res = repo.clear_all_saved_jobs()
                if clear_res.ok:
                    st.rerun()
                elif clear_res.error_message:
                    render_error_state("Database Error", clear_res.error_message)

    render_info_banner(
        title="User-Managed Labels Only",
        message=(
            "Watchlist statuses (Mark for Watch, Watching, Watched) are personal "
            "tracking labels. JobLens AI redirects you to the provider's original "
            "URL to apply and never claims an application was submitted."
        ),
        variant="info",
    )


if __name__ == "__main__":
    render()
