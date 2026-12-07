"""JobLens AI — Resume & Profile page."""

from __future__ import annotations

import streamlit as st

from src.config.settings import load_configuration
from src.ui import (
    render_card,
    render_empty_state,
    render_info_banner,
    render_page_header,
    render_section_header,
    setup_page_shell,
)


def render() -> None:
    """Render the Resume & Profile page."""
    setup_page_shell()
    config = load_configuration()

    render_page_header(
        title="Resume & Profile",
        subtitle=(
            "Upload a text-based PDF or DOCX resume to inspect extracted skills and "
            "prepare for explainable job matching."
        ),
        badge_text="Phase 4 — Parsing Pending",
        badge_variant="upcoming",
    )

    left, right = st.columns([1.15, 1], gap="large")

    with left:
        render_section_header(
            title="Resume Upload (Visual Placeholder)",
            subtitle="File validation and text extraction will be implemented in Phase 4.",
        )
        render_card(
            title="Supported File Formats",
            description=(
                "Accepts text-based PDF (.pdf) and Word (.docx) resumes up to the "
                f"configured {config['max_resume_size_mb']} MB limit. Scanned image-only "
                "PDFs without selectable text are outside initial OCR scope."
            ),
            icon="upload",
            badge_text="PDF & DOCX",
            badge_variant="info",
            meta="Privacy rule: uploaded resume text will never be logged.",
        )
        st.file_uploader(
            "Select a resume file (PDF or DOCX)",
            type=["pdf", "docx"],
            disabled=True,
            key="resume_upload_placeholder",
            help="Disabled during Phase 1 UI foundation; parsing starts in Phase 4.",
        )
        render_info_banner(
            title="Parsing Not Yet Active",
            message=(
                "This uploader is a Phase 1 visual placeholder. No file processing, "
                "skill extraction, or temporary storage occurs yet."
            ),
            variant="warning",
        )

    with right:
        render_section_header(
            title="Profile & Extracted Skills",
            subtitle="Normalized skill review and explainable matching arrive in Phases 4–5.",
        )
        render_card(
            title="Candidate Skill Profile",
            description=(
                "Detected skills will be normalized against a curated dictionary and "
                "presented transparently so you can inspect matched vs. missing skills."
            ),
            icon="sparkles",
            badge_text="Phase 4–5 Upcoming",
            badge_variant="upcoming",
            meta="Scores will be shown as deterministic estimates, never hiring probabilities.",
        )
        render_empty_state(
            title="No Resume Profile Available",
            description=(
                "Upload and parse a resume once Phase 4 is active to view your "
                "extracted skill profile and rank compatible job listings."
            ),
            icon="file-text",
            badge_text="Profile Empty",
            badge_variant="neutral",
            suggestions=[
                "Phase 4: PDF/DOCX validation, text extraction, and skill normalization.",
                "Phase 5: Explainable skills-overlap scoring (|M| / |J| x 100).",
            ],
        )


if __name__ == "__main__":
    render()
