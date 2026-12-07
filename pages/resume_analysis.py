"""JobLens AI — Resume Analysis page."""

from __future__ import annotations

import streamlit as st

from src.config.settings import load_configuration
from src.database import ResumeProfileRepository
from src.resume import ResumeProfile, parse_resume
from src.ui import (
    chip_html,
    lucide_svg,
    navigate_to,
    render_error_state,
    render_feature_cards_grid,
    render_info_banner,
    render_page_title,
    setup_page_shell,
)


def _render_analysis_results(profile: ResumeProfile, db_path: str) -> None:
    """Display extracted resume sections honestly without fabricating missing details."""
    render_info_banner(
        title="Resume Analyzed",
        message=(
            f"Extracted {profile.char_count} characters and {len(profile.skills)} "
            f"skill(s) from '{profile.filename}' (in-memory session only)."
        ),
        variant="success",
    )

    act_col1, act_col2, _ = st.columns([1.2, 1.2, 2])
    with act_col1:
        if st.button(
            "View Recommendations →",
            type="primary",
            key="resume_view_recs_btn",
            use_container_width=True,
        ):
            navigate_to("recommendations")
    with act_col2:
        if st.button(
            "Clear Resume",
            key="resume_clear_btn",
            use_container_width=True,
        ):
            ResumeProfileRepository(db_path).clear_profiles()
            st.session_state["resume_profile"] = None
            st.session_state["resume_explicitly_cleared"] = True
            st.rerun()

    col_left, col_right = st.columns(2, gap="large")
    with col_left:
        with st.container(border=False, key="jl_card_personal"):
            st.markdown('<h4 class="jl-card-heading">Personal Information</h4>', unsafe_allow_html=True)
            st.write(f"- **Name:** {profile.candidate_name or 'Not detected in resume'}")
            st.write(f"- **Email:** {profile.candidate_email or 'Not detected in resume'}")
            st.write(f"- **Target Role:** {profile.target_role or 'Not detected in resume'}")
            st.write(
                f"- **File:** `{profile.filename}` ({profile.file_type.upper()}, "
                f"{profile.file_size_bytes / 1024:.1f} KB)"
            )

        with st.container(border=False, key="jl_card_summary"):
            st.markdown('<h4 class="jl-card-heading">Professional Summary</h4>', unsafe_allow_html=True)
            if profile.professional_summary:
                st.write(profile.professional_summary)
            else:
                st.caption("Not detected in resume.")

        with st.container(border=False, key="jl_card_education"):
            st.markdown('<h4 class="jl-card-heading">Education</h4>', unsafe_allow_html=True)
            if profile.education:
                for item in profile.education:
                    st.write(f"- {item}")
            else:
                st.caption("Not detected in resume.")

    with col_right:
        with st.container(border=False, key="jl_card_skills"):
            st.markdown('<h4 class="jl-card-heading">Technical Skills</h4>', unsafe_allow_html=True)
            if profile.skills:
                pills = " ".join(chip_html(skill, variant="purple") for skill in profile.skills)
                st.markdown(pills, unsafe_allow_html=True)
            else:
                st.caption("No dictionary skills detected in resume text.")

        with st.container(border=False, key="jl_card_experience"):
            st.markdown('<h4 class="jl-card-heading">Work Experience</h4>', unsafe_allow_html=True)
            if profile.experience_summary:
                st.write(f"**Detected Experience:** {profile.experience_summary}")
            if profile.work_experience:
                for item in profile.work_experience:
                    st.write(f"- {item}")
            elif not profile.experience_summary:
                st.caption("Not detected in resume.")

    with st.expander("Preview Extracted Text (In-Memory Session Only)"):
        if profile.extracted_text:
            st.text(profile.extracted_text[:4000])
        else:
            st.caption(
                "Extracted text is kept in memory only during upload and omitted after "
                "app restart for privacy. Your structured profile and skills remain loaded."
            )


def render() -> None:
    """Render the Resume Analysis page."""
    setup_page_shell()
    config = load_configuration()
    db_path = config["database_path"]
    try:
        max_size_mb = float(config.get("max_resume_size_mb", "10"))
    except ValueError:
        max_size_mb = 10.0

    resume_repo = ResumeProfileRepository(db_path)
    if (
        st.session_state.get("resume_profile") is None
        and not st.session_state.get("resume_explicitly_cleared", False)
    ):
        stored = resume_repo.get_latest_profile()
        if stored.ok and stored.data is not None:
            st.session_state["resume_profile"] = stored.data

    render_page_title(
        title="Resume Analysis",
        subtitle="Upload your resume and let AI analyze it to extract your skills, experience, and key details.",
    )

    _, center_col, _ = st.columns([0.4, 3.2, 0.4])
    with center_col:
        with st.container(border=False, key="jl_card_upload"):
            st.markdown(
                f'<div class="jl-upload-intro">'
                f'<div class="jl-upload-icon-circle">{lucide_svg("upload-cloud", size=28)}</div>'
                f'<h3 class="jl-card-heading">Upload Your Resume</h3>'
                f'<p class="jl-card-text">Drag and drop your resume here, or click to browse.</p>'
                f'</div>',
                unsafe_allow_html=True,
            )

            uploaded = st.file_uploader(
                "Choose File",
                type=["pdf", "docx"],
                key="resume_analysis_uploader",
                label_visibility="collapsed",
            )

            st.markdown(
                f'<p class="jl-upload-note">Supported formats: PDF, DOCX | Maximum file size: {max_size_mb:g} MB</p>',
                unsafe_allow_html=True,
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
                    with st.spinner("Analyzing resume..."):
                        parsed = parse_resume(
                            filename=uploaded.name,
                            raw_bytes=raw_bytes,
                            max_size_mb=max_size_mb,
                        )
                        st.session_state["resume_profile"] = parsed
                        st.session_state["resume_explicitly_cleared"] = False
                        if parsed.is_valid:
                            save_res = resume_repo.save_profile(parsed)
                            if not save_res.ok and save_res.error_message:
                                render_error_state("Profile Save Error", save_res.error_message)

    profile: ResumeProfile | None = st.session_state.get("resume_profile")
    if profile is not None:
        if not profile.is_valid:
            render_error_state(
                title="Resume Analysis Failed",
                message=profile.error_message or "Could not extract text from the uploaded file.",
                guidance="Please upload a valid text-based PDF or DOCX file under 10 MB.",
            )
            if st.button("Retry Upload", key="resume_retry_btn"):
                st.session_state["resume_profile"] = None
                st.rerun()
        else:
            _render_analysis_results(profile, db_path)

    render_feature_cards_grid(
        [
            (
                "Extracts Key Details",
                "Name, skills, experience and more.",
                "file-text",
            ),
            (
                "Identifies Your Skills",
                "Technical and soft skills from your resume.",
                "bar-chart",
            ),
            (
                "Used for Recommendations",
                "Get better job matches instantly.",
                "sparkles",
            ),
        ],
        columns=3,
    )


if __name__ == "__main__":
    render()
