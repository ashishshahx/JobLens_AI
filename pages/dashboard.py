"""JobLens AI — Dashboard page."""

from __future__ import annotations

import streamlit as st

from src.config.settings import load_configuration
from src.database import SavedJobsRepository
from src.ui import (
    navigate_to,
    render_card,
    render_empty_state,
    render_error_state,
    render_info_banner,
    render_page_header,
    render_section_header,
    render_stat_card,
    setup_page_shell,
)


def render() -> None:
    """Render the Dashboard view."""
    setup_page_shell()

    render_page_header(
        title="Welcome to JobLens AI",
        subtitle=(
            "Search external job listings, upload a PDF or DOCX resume, and review "
            "transparent skills-based job matches — all in one workspace."
        ),
        badge_text="Phase 1 — UI Foundation",
        badge_variant="info",
    )

    resume_profile = st.session_state.get("resume_profile")
    resume_value = (
        f"{len(resume_profile.skills)} skills"
        if resume_profile is not None and resume_profile.is_valid
        else "Not Uploaded"
    )
    resume_hint = (
        f"Parsed {resume_profile.filename}"
        if resume_profile is not None and resume_profile.is_valid
        else "Upload PDF or DOCX in Resume & Profile"
    )

    saved_count = SavedJobsRepository(
        load_configuration()["database_path"]
    ).count_saved_jobs()

    # Real local application status (no fabricated counts or metrics)
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_stat_card(
            label="Fetched Jobs",
            value="0",
            hint="Use Find Jobs for live or Demo search",
            icon="briefcase",
        )
    with c2:
        render_stat_card(
            label="Saved Library",
            value=str(saved_count),
            hint="Persisted in local SQLite",
            icon="bookmark",
        )
    with c3:
        render_stat_card(
            label="Resume Profile",
            value=resume_value,
            hint=resume_hint,
            icon="file-text",
        )
    with c4:
        render_stat_card(
            label="Active Data Source",
            value="Jooble / Demo",
            hint="Jooble live search + Demo Mode ready",
            icon="database",
        )

    render_section_header(
        title="Quick Entry Points",
        subtitle="Start exploring the search workflow or preview the upcoming resume workspace.",
    )

    left, right = st.columns(2, gap="large")
    with left:
        render_card(
            title="Job Search Entry Point",
            description=(
                "Enter a role or keyword and optional location to jump into the Find Jobs "
                "search workspace. Live API requests will be connected in Phase 2."
            ),
            icon="search",
            badge_text="UI Ready",
            badge_variant="info",
            meta="Target providers: Jooble (Primary), Adzuna (Secondary)",
        )
        with st.form("dashboard_quick_search"):
            q_col, loc_col = st.columns([3, 2])
            with q_col:
                quick_query = st.text_input(
                    "Job title or keywords",
                    value=st.session_state.get("search_query", ""),
                    placeholder="e.g., Python Developer",
                )
            with loc_col:
                quick_location = st.text_input(
                    "Location",
                    value=st.session_state.get("search_location", ""),
                    placeholder="e.g., Bengaluru, India",
                )
            submitted = st.form_submit_button(
                "Continue to Find Jobs",
                type="primary",
                use_container_width=True,
            )

        if submitted:
            cleaned_query = quick_query.strip()
            if not cleaned_query:
                render_error_state(
                    title="Keyword Required",
                    message="Enter a job title or skill keyword before searching.",
                )
            else:
                st.session_state["search_query"] = cleaned_query
                st.session_state["search_location"] = quick_location.strip()
                st.session_state["last_search_attempt"] = {
                    "query": cleaned_query,
                    "location": quick_location.strip(),
                }
                navigate_to("find_jobs")

    with right:
        render_card(
            title="Resume Upload Entry Point",
            description=(
                "Upload a text-based PDF or DOCX resume to extract text and inspect "
                "normalized skills in memory."
            ),
            icon="upload",
            badge_text="Phase 4 Active",
            badge_variant="success",
            meta="Supported formats: PDF, DOCX (max 5 MB default)",
        )
        render_info_banner(
            title="Resume Parsing Ready",
            message=(
                "PDF and DOCX extraction with skill normalization is active on "
                "Resume & Profile. Job matching arrives in Phase 5."
            ),
            variant="info",
        )
        if st.button(
            "Open Resume & Profile",
            use_container_width=True,
            key="dash_open_resume",
        ):
            navigate_to("resume_profile")

    render_section_header(
        title="Recent Job Activity",
        subtitle="Real fetched listings and saved items will appear here once later phases are enabled.",
    )
    render_empty_state(
        title="No Jobs Fetched Yet",
        description=(
            "JobLens AI has not fetched any live or cached job listings yet. "
            "External job provider integration begins in Phase 2, and saved jobs "
            "persistence begins in Phase 6."
        ),
        icon="inbox",
        badge_text="No Data Connected",
        badge_variant="neutral",
        suggestions=[
            "Phase 2: Connect verified job providers (Jooble / Adzuna) and normalize responses.",
            "Phase 3: Add job detail views, filters, caching, and explicitly labelled Demo mode.",
            "Phase 4–5: Add PDF/DOCX resume parsing and explainable skill-overlap recommendations.",
        ],
    )


if __name__ == "__main__":
    render()
