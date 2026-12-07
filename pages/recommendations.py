"""JobLens AI — Job Recommendations page."""

from __future__ import annotations

from html import escape

import streamlit as st

from src.config.settings import load_configuration
from src.database import ResumeProfileRepository, SavedJobsRepository
from src.matching import RecommendationPreferences, recommend_jobs
from src.resume import ResumeProfile
from src.services import JobSearchResponse
from src.ui import (
    chip_html,
    lucide_svg,
    navigate_to,
    render_empty_state,
    render_error_state,
    render_info_banner,
    render_job_details,
    render_page_title,
    render_saas_job_card,
    setup_page_shell,
)


def render() -> None:
    """Render the Job Recommendations page."""
    setup_page_shell()

    render_page_title(
        title="Job Recommendations",
        subtitle="Personalized job recommendations based on your resume, skills, and profile.",
    )

    db_path = load_configuration()["database_path"]
    if (
        st.session_state.get("resume_profile") is None
        and not st.session_state.get("resume_explicitly_cleared", False)
    ):
        stored_profile = ResumeProfileRepository(db_path).get_latest_profile()
        if stored_profile.ok and stored_profile.data is not None:
            st.session_state["resume_profile"] = stored_profile.data

    profile: ResumeProfile | None = st.session_state.get("resume_profile")
    if profile is None or not profile.is_valid:
        render_empty_state(
            title="Your Recommendations Are Waiting",
            description=(
                "Upload and analyze your resume to discover job opportunities "
                "matched to your skills and experience."
            ),
            icon="sparkles",
        )
        _, c_btn, _ = st.columns([1.4, 1.2, 1.4])
        with c_btn:
            if st.button(
                "Analyze My Resume",
                type="primary",
                key="rec_analyze_resume_btn",
                use_container_width=True,
            ):
                navigate_to("resume_analysis")
        return

    role_label = profile.target_role or profile.candidate_name or profile.filename
    exp_label = profile.experience_summary or "Experience not specified in resume"
    skill_pills = (
        "".join(chip_html(skill, variant="purple") for skill in profile.skills)
        if profile.skills
        else '<span style="color:var(--jl-text-secondary);font-size:0.85rem;">No dictionary skills extracted</span>'
    )

    st.markdown(
        f'<div class="jl-profile-banner">'
        f'<div class="jl-profile-left">'
        f'<span class="jl-icon-box">{lucide_svg("user", size=22)}</span>'
        f'<div>'
        f'<h3 class="jl-profile-title">Your Profile Summary</h3>'
        f'<p class="jl-profile-sub">{escape(role_label)}  |  {escape(exp_label)}</p>'
        f'</div>'
        f'</div>'
        f'<div class="jl-profile-divider">'
        f'<p class="jl-profile-skills-label">Top Skills</p>'
        f'<div>{skill_pills}</div>'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    if not profile.skills:
        render_info_banner(
            title="No Skills Detected",
            message=(
                f"'{profile.filename}' was parsed, but no dictionary skills were "
                "detected to match against job descriptions."
            ),
            variant="warning",
        )
        return

    repo = SavedJobsRepository(load_configuration()["database_path"])
    saved_keys = repo.get_saved_job_keys()

    def _toggle_save(job_obj: object, currently_saved: bool) -> None:
        if currently_saved:
            res = repo.remove_job(
                getattr(job_obj, "source", ""),
                getattr(job_obj, "job_id", ""),
            )
        else:
            res = repo.save_job(job_obj)
        if res.ok:
            st.rerun()
        elif res.error_message:
            render_error_state("Library Error", res.error_message)

    selected_rec_job = st.session_state.get("selected_rec_job")
    if selected_rec_job is not None:
        if st.button("← Back to Recommendations", key="back_to_recs_btn"):
            st.session_state["selected_rec_job"] = None
            st.rerun()
        is_sel_saved = (selected_rec_job.source, selected_rec_job.job_id) in saved_keys
        render_job_details(
            selected_rec_job,
            is_saved=is_sel_saved,
            on_toggle_save=_toggle_save,
        )
        return

    response: JobSearchResponse | None = st.session_state.get("last_search_response")
    if response is None or not response.ok or not response.jobs:
        render_empty_state(
            title="No Job Listings Loaded Yet",
            description=(
                "Run a search on Job Search to load real vacancies, then return here "
                "to see skill-matched rankings."
            ),
            icon="search",
        )
        _, c_btn, _ = st.columns([1.4, 1.2, 1.4])
        with c_btn:
            if st.button(
                "Go to Job Search",
                type="primary",
                key="rec_go_job_search_btn",
                use_container_width=True,
            ):
                navigate_to("job_search")
        return

    results = recommend_jobs(
        profile.skills,
        response.jobs,
        preferences=RecommendationPreferences(
            preferred_location=st.session_state.get("search_location", ""),
        ),
        target_role=profile.target_role,
        experience_summary=profile.experience_summary,
    )

    st.markdown(
        f'<h2 class="jl-section-title jl-section-title-tight">Recommended Jobs ({len(results)})</h2>',
        unsafe_allow_html=True,
    )
    st.caption(
        "Match percentages are deterministic estimates based on skill overlap, title relevance, and experience compatibility."
    )

    if results and all((r.score or 0.0) <= 0.0 for r in results):
        render_info_banner(
            title="Low Skill Overlap",
            message=(
                "No loaded jobs matched skills in your resume profile. "
                "Try searching with different keywords or location on Job Search."
            ),
            variant="info",
        )

    for idx, result in enumerate(results):
        job = result.job
        job_saved = (job.source, job.job_id) in saved_keys
        if render_saas_job_card(
            job,
            index=idx,
            match_score=result.score,
            insufficient_match=result.insufficient_data,
            explanation=result.explanation,
            matched_skills=result.matched_skills,
            missing_skills=result.missing_skills,
            is_saved=job_saved,
            on_toggle_save=_toggle_save,
            key_prefix="rec",
        ):
            st.session_state["selected_rec_job"] = job
            st.rerun()


if __name__ == "__main__":
    render()
