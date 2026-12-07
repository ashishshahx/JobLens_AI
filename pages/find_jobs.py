"""JobLens AI — Find Jobs page."""

from __future__ import annotations

import streamlit as st

from src.ui import (
    render_card,
    render_empty_state,
    render_error_state,
    render_info_banner,
    render_loading_state,
    render_page_header,
    render_section_header,
    setup_page_shell,
)

MAX_QUERY_LENGTH = 120


def render() -> None:
    """Render the Find Jobs page."""
    setup_page_shell()

    render_page_header(
        title="Find Jobs",
        subtitle=(
            "Search normalized external job listings by role, keywords, and location. "
            "Original source attribution and Apply Now URLs will be preserved."
        ),
        badge_text="Phase 2 — API Pending",
        badge_variant="upcoming",
    )

    main_col, filter_col = st.columns([3, 1.25], gap="large")

    with main_col:
        render_section_header(
            title="Search Job Listings",
            subtitle="Query validation is active; live provider calls will be wired in Phase 2.",
        )

        with st.form("find_jobs_search_form"):
            c1, c2 = st.columns([3, 2])
            with c1:
                query = st.text_input(
                    "Job title or keywords",
                    value=st.session_state.get("search_query", ""),
                    placeholder="e.g., Python Developer, Data Analyst",
                )
            with c2:
                location = st.text_input(
                    "Location",
                    value=st.session_state.get("search_location", ""),
                    placeholder="e.g., India, Bengaluru, Remote",
                )
            submitted = st.form_submit_button(
                "Search Jobs",
                type="primary",
                use_container_width=True,
            )

        if submitted:
            cleaned_query = query.strip()
            cleaned_location = location.strip()
            st.session_state["search_query"] = cleaned_query
            st.session_state["search_location"] = cleaned_location

            if not cleaned_query:
                st.session_state["last_search_attempt"] = None
                render_error_state(
                    title="Invalid Search Query",
                    message="Please enter a job title or keyword.",
                    guidance="No external provider request was made.",
                )
            elif len(cleaned_query) > MAX_QUERY_LENGTH:
                st.session_state["last_search_attempt"] = None
                render_error_state(
                    title="Search Query Too Long",
                    message=f"Keep your search query within {MAX_QUERY_LENGTH} characters.",
                )
            else:
                st.session_state["last_search_attempt"] = {
                    "query": cleaned_query,
                    "location": cleaned_location,
                }
                render_loading_state(
                    "Checking configured job providers (Phase 1 dry run)..."
                )
                render_info_banner(
                    title="API Integration Not Connected Yet",
                    message=(
                        f"Validated query '{cleaned_query}'"
                        + (
                            f" in '{cleaned_location}'"
                            if cleaned_location
                            else ""
                        )
                        + ". Live provider requests (Jooble / Adzuna) and caching "
                        "will be implemented in Phases 2–3."
                    ),
                    variant="warning",
                )
        elif st.session_state.get("last_search_attempt"):
            last = st.session_state["last_search_attempt"]
            loc_suffix = (
                f" in '{last['location']}'" if last.get("location") else ""
            )
            render_info_banner(
                title="Pending Search Draft",
                message=(
                    f"Ready to search '{last['query']}'{loc_suffix} once Phase 2 "
                    "job provider adapters are integrated."
                ),
                variant="info",
            )

        render_section_header(
            title="Search Results",
            subtitle="Normalized job cards with live/cached/demo badges will render below.",
        )
        render_empty_state(
            title="No Job Listings Available",
            description=(
                "No job listings are displayed because external job APIs have not been "
                "integrated yet. JobLens AI will never display fabricated job listings "
                "as live results."
            ),
            icon="search",
            badge_text="Awaiting Phase 2",
            badge_variant="upcoming",
            suggestions=[
                "Phase 2 will integrate Jooble (primary) and evaluate Adzuna (secondary).",
                "Phase 3 will add cached fallback, explicit Demo mode, and Apply Now redirects.",
            ],
        )

    with filter_col:
        render_card(
            title="Filters",
            description=(
                "Filter controls are previewed below and disabled until normalized "
                "job listings and cache metadata are available in Phase 3."
            ),
            icon="sliders",
            badge_text="Phase 3 Upcoming",
            badge_variant="upcoming",
        )
        st.selectbox(
            "Experience Level",
            options=["All levels", "Internship / Fresher", "Entry-level", "Mid-level"],
            disabled=True,
            key="filter_experience_placeholder",
        )
        st.selectbox(
            "Job Type",
            options=["All types", "Full-time", "Internship", "Contract"],
            disabled=True,
            key="filter_job_type_placeholder",
        )
        st.selectbox(
            "Work Arrangement",
            options=["Any", "On-site", "Hybrid", "Remote"],
            disabled=True,
            key="filter_arrangement_placeholder",
        )
        st.selectbox(
            "Data Source Mode",
            options=["Live / Cache (Phase 2–3)", "Demo Dataset (Phase 3)"],
            disabled=True,
            key="filter_source_placeholder",
        )


if __name__ == "__main__":
    render()
