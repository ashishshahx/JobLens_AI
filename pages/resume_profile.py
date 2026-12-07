"""JobLens AI — Resume & Profile page (Phase 4: PDF/DOCX Upload & Skill Extraction)."""

from __future__ import annotations

import streamlit as st

from src.config.settings import load_configuration
from src.resume import ResumeProfile, parse_resume
from src.ui import (
    badge_html,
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
    """Render the Resume & Profile page."""
    setup_page_shell()
    config = load_configuration()
    try:
        max_size_mb = float(config.get("max_resume_size_mb", "5"))
    except ValueError:
        max_size_mb = 5.0

    render_page_header(
        title="Resume & Profile",
        subtitle=(
            "Upload a text-based PDF or DOCX resume to extract text, inspect detected "
            "skills, and prepare for explainable job matching."
        ),
        badge_text="Phase 4 — Parsing Active",
        badge_variant="success",
    )

    left, right = st.columns([1.1, 1.15], gap="large")

    with left:
        render_section_header(
            title="Upload Resume",
            subtitle=f"Accepts text-based .pdf and .docx files up to {max_size_mb:g} MB.",
        )
        render_card(
            title="Supported Formats & Privacy",
            description=(
                "PDF extraction uses PyMuPDF and DOCX extraction uses python-docx. "
                "Scanned image-only PDFs without selectable text are not supported "
                "unless OCR is configured separately."
            ),
            icon="upload",
            badge_text="PDF & DOCX",
            badge_variant="info",
            meta="In-memory processing only: resume text is never logged or persisted to SQLite.",
        )

        uploaded = st.file_uploader(
            "Select a resume file (PDF or DOCX)",
            type=["pdf", "docx"],
            key="resume_file_uploader",
            help=f"Maximum file size: {max_size_mb:g} MB",
        )

        if uploaded is not None:
            raw_bytes = uploaded.getvalue()
            existing: ResumeProfile | None = st.session_state.get("resume_profile")
            already_parsed = (
                existing is not None
                and existing.filename == uploaded.name
                and existing.file_size_bytes == len(raw_bytes)
            )
            if not already_parsed:
                with st.spinner("Validating and extracting resume text..."):
                    st.session_state["resume_profile"] = parse_resume(
                        filename=uploaded.name,
                        raw_bytes=raw_bytes,
                        max_size_mb=max_size_mb,
                    )

        current_profile: ResumeProfile | None = st.session_state.get("resume_profile")
        if current_profile is not None:
            if st.button(
                "Clear Current Resume Profile",
                key="clear_resume_profile_btn",
                use_container_width=True,
            ):
                st.session_state["resume_profile"] = None
                st.rerun()

    with right:
        render_section_header(
            title="Profile & Extracted Skills",
            subtitle="Review detected skills before Phase 5 recommendation matching.",
        )

        profile: ResumeProfile | None = st.session_state.get("resume_profile")
        if profile is None:
            render_empty_state(
                title="No Resume Profile Available",
                description=(
                    "Upload a text-based PDF or DOCX resume on the left to inspect "
                    "extracted text and normalized skills."
                ),
                icon="file-text",
                badge_text="Profile Empty",
                badge_variant="neutral",
                suggestions=[
                    "Use a text-based PDF or DOCX file (not a scanned image PDF).",
                    "Phase 5 will compare your extracted skills against job listings.",
                ],
            )
        elif not profile.is_valid:
            render_error_state(
                title="Resume Could Not Be Parsed",
                message=profile.error_message
                or "The uploaded file could not be processed.",
            )
            render_empty_state(
                title="No Skills Extracted",
                description="Upload a valid, unlocked text-based PDF or DOCX resume to try again.",
                icon="file-text",
                badge_text=profile.parse_status.replace("_", " ").title(),
                badge_variant="error",
            )
        else:
            render_info_banner(
                title="Resume Parsed Successfully",
                message=(
                    f"Extracted {profile.char_count} characters and {len(profile.skills)} "
                    f"skill(s) from '{profile.filename}'."
                ),
                variant="success",
            )

            m1, m2, m3 = st.columns(3)
            with m1:
                render_stat_card(
                    label="Format",
                    value=profile.file_type.upper(),
                    hint=f"{profile.file_size_bytes / 1024:.1f} KB",
                    icon="file-text",
                )
            with m2:
                render_stat_card(
                    label="Skills Detected",
                    value=str(len(profile.skills)),
                    hint="Curated dictionary match",
                    icon="sparkles",
                )
            with m3:
                render_stat_card(
                    label="Text Length",
                    value=f"{profile.char_count}",
                    hint="Characters extracted",
                    icon="info",
                )

            if profile.skills:
                st.markdown("**Detected Skills**")
                pills = " ".join(
                    badge_html(skill, variant="info") for skill in profile.skills
                )
                st.markdown(pills, unsafe_allow_html=True)
            else:
                render_info_banner(
                    title="No Dictionary Skills Detected",
                    message=(
                        "Text was extracted, but none of the curated technical skills "
                        "matched. Review the extracted text below."
                    ),
                    variant="warning",
                )

            st.caption(
                "Note: Skill extraction uses a curated dictionary and normalization "
                "rules; it may miss unlisted skills or occasionally match ambiguous terms."
            )

            with st.expander("Preview Extracted Text (In-Memory Session Only)"):
                st.text(profile.extracted_text[:4000])

            if st.button(
                "View Job Recommendations",
                type="primary",
                key="resume_to_recommendations_btn",
                use_container_width=True,
            ):
                from src.ui import navigate_to

                navigate_to("recommendations")


if __name__ == "__main__":
    render()
