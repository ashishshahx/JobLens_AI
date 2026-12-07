"""JobLens AI — Find Jobs page."""

from __future__ import annotations

import streamlit as st

import src.services as job_services
from src.services import JobSearchResponse
from src.ui import (
    render_card,
    render_empty_state,
    render_error_state,
    render_info_banner,
    render_job_card,
    render_page_header,
    render_section_header,
    setup_page_shell,
)

MAX_QUERY_LENGTH = 120


def _render_search_outcome(response: JobSearchResponse, query: str, location: str) -> None:
    """Render live job results, no-results state, or honest provider error."""
    if not response.ok:
        render_error_state(
            title="Job Search Unavailable",
            message=response.error_message or "Unable to fetch job listings.",
            guidance="Check your local .env provider configuration or try again later.",
        )
        return

    provider_label = response.active_provider or "Unknown"
    loc_label = f" in '{location}'" if location else ""
    if response.fallback_used and response.fallback_reason:
        render_info_banner(
            title=f"Fallback Active ({provider_label})",
            message=(
                f"Primary provider failed ({response.fallback_reason}). "
                f"Showing live results from {provider_label}."
            ),
            variant="warning",
        )
    else:
        render_info_banner(
            title=f"Live Results from {provider_label}",
            message=(
                f"Found {len(response.jobs)} listing(s) for '{query}'{loc_label} "
                f"(fetched {response.fetched_at or 'just now'})."
            ),
            variant="success",
        )

    if not response.jobs:
        render_empty_state(
            title="No Matching Jobs Found",
            description=(
                f"{provider_label} returned 0 listings for '{query}'{loc_label}. "
                "Try broadening your keywords or using a major city/country such as 'India'."
            ),
            icon="search",
            badge_text=f"0 Results · {provider_label}",
            badge_variant="neutral",
        )
        return

    for idx, job in enumerate(response.jobs):
        render_job_card(job, index=idx)


def render() -> None:
    """Render the Find Jobs page."""
    setup_page_shell()

    render_page_header(
        title="Find Jobs",
        subtitle=(
            "Search live external job listings by role, keywords, and location. "
            "Original source attribution and Apply Now URLs are preserved."
        ),
        badge_text="Phase 2 — Live Providers",
        badge_variant="info",
    )

    main_col, filter_col = st.columns([3, 1.25], gap="large")

    with main_col:
        render_section_header(
            title="Search Job Listings",
            subtitle="Uses Jooble (primary) and Adzuna (secondary) when configured in .env.",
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
                    placeholder="e.g., India, Bengaluru, Mumbai",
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
                st.session_state["last_search_response"] = None
                render_error_state(
                    title="Invalid Search Query",
                    message="Please enter a job title or keyword.",
                    guidance="No external provider request was made.",
                )
            elif len(cleaned_query) > MAX_QUERY_LENGTH:
                st.session_state["last_search_attempt"] = None
                st.session_state["last_search_response"] = None
                render_error_state(
                    title="Search Query Too Long",
                    message=f"Keep your search query within {MAX_QUERY_LENGTH} characters.",
                )
            else:
                st.session_state["last_search_attempt"] = {
                    "query": cleaned_query,
                    "location": cleaned_location,
                }
                with st.spinner("Searching configured job providers..."):
                    st.session_state["last_search_response"] = job_services.search_jobs(
                        query=cleaned_query,
                        location=cleaned_location,
                    )

        render_section_header(
            title="Search Results",
            subtitle="Live listings display source provenance and redirect to the original Apply Now link.",
        )

        stored_response: JobSearchResponse | None = st.session_state.get(
            "last_search_response"
        )
        if stored_response is not None:
            last_attempt = st.session_state.get("last_search_attempt") or {}
            _render_search_outcome(
                stored_response,
                query=last_attempt.get("query", st.session_state.get("search_query", "")),
                location=last_attempt.get(
                    "location", st.session_state.get("search_location", "")
                ),
            )
        else:
            render_empty_state(
                title="Ready to Search",
                description=(
                    "Enter a keyword and optional India location above, then click "
                    "Search Jobs to fetch live listings from configured providers."
                ),
                icon="search",
                badge_text="No Search Run Yet",
                badge_variant="neutral",
            )

    with filter_col:
        render_card(
            title="Filters",
            description=(
                "Filter controls are previewed below and disabled until Phase 3 "
                "(filters, details, caching, and demo mode) is implemented."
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
