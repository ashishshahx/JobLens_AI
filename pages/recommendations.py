"""JobLens AI — Recommendations page (Phase 5: Explainable Skill-Overlap Matching)."""

from __future__ import annotations

from html import escape

import streamlit as st

import src.services as job_services
from src.config.settings import load_configuration
from src.database import SavedJobsRepository
from src.matching import (
    RecommendationPreferences,
    RecommendationResult,
    recommend_jobs,
)
from src.resume import ResumeProfile
from src.services import JobSearchResponse
from src.ui import (
    badge_html,
    format_salary_range,
    navigate_to,
    render_empty_state,
    render_info_banner,
    render_page_header,
    render_section_header,
    render_stat_card,
    setup_page_shell,
)


def _render_recommendation_card(
    result: RecommendationResult,
    index: int,
    *,
    is_saved: bool = False,
    on_toggle_save: object = None,
) -> None:
    """Render a ranked recommendation card with transparent score and skill breakdown."""
    job = result.job
    company = job.company or "Not provided"
    location = job.location or "Not provided"
    job_type = job.job_type or "Not provided"
    salary_text = format_salary_range(job.salary_min, job.salary_max)
    data_status = job.data_status.lower()

    if result.insufficient_data or result.score is None:
        score_badge = badge_html("Insufficient Description", variant="neutral")
    elif result.score >= 70:
        score_badge = badge_html(f"{result.score:.0f}% Match Estimate", variant="success")
    elif result.score >= 40:
        score_badge = badge_html(f"{result.score:.0f}% Match Estimate", variant="info")
    else:
        score_badge = badge_html(f"{result.score:.0f}% Match Estimate", variant="warning")

    source_variant = {
        "live": "success",
        "cached": "info",
        "stale": "warning",
        "demo": "upcoming",
    }.get(data_status, "neutral")
    source_badge = badge_html(f"{data_status.upper()} · {job.source}", variant=source_variant)

    with st.container(border=True):
        top_left, top_right = st.columns([2.8, 1.5])
        with top_left:
            st.markdown(f"**{escape(job.title)}**")
            st.caption(f"{company} · {location} · {job_type} · Salary: {salary_text}")
        with top_right:
            st.markdown(
                f"<div style='text-align:right;'>{score_badge} {source_badge}</div>",
                unsafe_allow_html=True,
            )

        st.write(result.explanation)

        if result.matched_skills:
            matched_html = " ".join(
                badge_html(skill, variant="success") for skill in result.matched_skills
            )
            st.markdown(f"**Matched Skills:** {matched_html}", unsafe_allow_html=True)

        if result.missing_skills:
            missing_html = " ".join(
                badge_html(skill, variant="warning") for skill in result.missing_skills
            )
            st.markdown(f"**Missing Skills:** {missing_html}", unsafe_allow_html=True)

        if callable(on_toggle_save):
            c_left, c_save, c_right = st.columns([2.2, 0.9, 1.2])
        else:
            c_left, c_right = st.columns([3, 1.2])
            c_save = None
        with c_left:
            st.caption(
                f"Method: `{result.scoring_method}` · Heuristic estimate, not a hiring probability."
            )
        if c_save is not None and callable(on_toggle_save):
            with c_save:
                if st.button(
                    "Remove" if is_saved else "Save",
                    key=f"rec_save_toggle_{index}_{job.job_id}",
                    use_container_width=True,
                ):
                    on_toggle_save(job, is_saved)
        with c_right:
            if data_status == "demo":
                st.button(
                    "Apply Disabled (Demo)",
                    disabled=True,
                    key=f"rec_apply_demo_{index}_{job.job_id}",
                    use_container_width=True,
                )
            elif job.job_url:
                st.link_button(
                    "Apply Now",
                    url=job.job_url,
                    type="primary",
                    use_container_width=True,
                )
            else:
                st.button(
                    "Apply Link Unavailable",
                    disabled=True,
                    key=f"rec_apply_missing_{index}_{job.job_id}",
                    use_container_width=True,
                )


def render() -> None:
    """Render the Recommendations page."""
    setup_page_shell()

    render_page_header(
        title="Recommendations",
        subtitle=(
            "Compare your parsed resume skills against available job listings using "
            "deterministic, explainable skill-overlap scoring."
        ),
        badge_text="Phase 5 — Skill-Overlap Matching",
        badge_variant="info",
    )

    profile: ResumeProfile | None = st.session_state.get("resume_profile")
    if profile is None or not profile.is_valid:
        render_empty_state(
            title="Upload a Resume First",
            description=(
                "Recommendations require a parsed PDF or DOCX resume profile. "
                "Upload your resume on the Resume & Profile page to extract skills."
            ),
            icon="file-text",
            badge_text="Resume Required",
            badge_variant="neutral",
        )
        if st.button(
            "Go to Resume & Profile",
            type="primary",
            key="rec_go_resume_btn",
        ):
            navigate_to("resume_profile")
        return

    if not profile.skills:
        render_info_banner(
            title="No Resume Skills Detected",
            message=(
                f"'{profile.filename}' was parsed, but no dictionary skills were "
                "detected. Recommendations cannot be scored without resume skills."
            ),
            variant="warning",
        )
        return

    response: JobSearchResponse | None = st.session_state.get("last_search_response")
    if response is None or not response.ok or not response.jobs:
        render_empty_state(
            title="No Job Pool Loaded Yet",
            description=(
                "Run a job search on Find Jobs first, or explicitly load the fictional "
                "Demo Dataset below to preview explainable recommendations."
            ),
            icon="briefcase",
            badge_text="Job Pool Empty",
            badge_variant="neutral",
        )
        c1, c2 = st.columns(2)
        with c1:
            if st.button(
                "Go to Find Jobs",
                type="primary",
                key="rec_go_find_jobs_btn",
                use_container_width=True,
            ):
                navigate_to("find_jobs")
        with c2:
            if st.button(
                "Load Demo Dataset for Recommendations",
                key="rec_load_demo_btn",
                use_container_width=True,
            ):
                st.session_state["last_search_response"] = (
                    job_services.get_demo_search_response()
                )
                st.rerun()
        return

    if response.data_status == "demo":
        render_info_banner(
            title="DEMO MODE",
            message=(
                "Ranking illustrative fictional sample jobs from data/demo_jobs.json. "
                "Scores are heuristic skill-overlap estimates only."
            ),
            variant="warning",
        )

    render_section_header(
        title="Optional Alignment Preferences",
        subtitle="Used as transparent tie-breakers and explanation context alongside skill overlap.",
    )
    p1, p2 = st.columns(2)
    with p1:
        pref_location = st.text_input(
            "Preferred Location (optional)",
            value="",
            placeholder="e.g., Bengaluru, Pune, Remote",
            key="rec_pref_location",
        )
    with p2:
        pref_job_type = st.selectbox(
            "Preferred Job Type (optional)",
            options=["All", "Full-time", "Internship", "Contract"],
            key="rec_pref_job_type",
        )

    prefs = RecommendationPreferences(
        preferred_location=pref_location,
        preferred_job_type=pref_job_type,
    )
    results = recommend_jobs(profile.skills, response.jobs, preferences=prefs)
    scorable = [r for r in results if not r.insufficient_data]

    s1, s2, s3 = st.columns(3)
    with s1:
        render_stat_card(
            label="Resume Skills",
            value=str(len(profile.skills)),
            hint=f"From {profile.filename}",
            icon="sparkles",
        )
    with s2:
        render_stat_card(
            label="Jobs Evaluated",
            value=str(len(results)),
            hint=f"Source: {response.active_provider or 'Unknown'} ({response.data_status.upper()})",
            icon="briefcase",
        )
    with s3:
        top_score = f"{scorable[0].score:.0f}%" if scorable and scorable[0].score is not None else "N/A"
        render_stat_card(
            label="Top Match Estimate",
            value=top_score,
            hint="Skill-overlap estimate, not hiring odds",
            icon="check-circle",
        )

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

    render_section_header(
        title="Ranked Recommendations",
        subtitle="Formula: matched_unique_job_skills / total_unique_job_skills x 100.",
    )
    for idx, result in enumerate(results):
        job_saved = (result.job.source, result.job.job_id) in saved_keys
        _render_recommendation_card(
            result,
            index=idx,
            is_saved=job_saved,
            on_toggle_save=_toggle_save,
        )


if __name__ == "__main__":
    render()
