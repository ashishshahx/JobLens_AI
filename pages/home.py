"""JobLens AI — Home page."""

from __future__ import annotations

import streamlit as st

from src.ui import (
    navigate_to,
    render_about_card,
    render_action_card_header,
    render_feature_cards_grid,
    render_welcome_hero,
    setup_page_shell,
)


def render() -> None:
    """Render the Home page."""
    setup_page_shell()

    render_welcome_hero()

    with st.container(key="home_action_row"):
        act_left, act_right = st.columns(2, gap="large")
        with act_left:
            with st.container(border=False, key="home_action_left"):
                render_action_card_header(
                    title="Search Jobs",
                    description="Explore real job opportunities from top platforms.",
                    icon="search",
                )
                if st.button(
                    "Explore Jobs →",
                    type="primary",
                    key="home_explore_jobs_btn",
                    use_container_width=True,
                ):
                    navigate_to("job_search")

        with act_right:
            with st.container(border=False, key="home_action_right"):
                render_action_card_header(
                    title="Upload Your Resume",
                    description="Analyze your resume and get personalized job matches.",
                    icon="upload",
                )
                if st.button(
                    "Upload Resume →",
                    type="primary",
                    key="home_upload_resume_btn",
                    use_container_width=True,
                ):
                    navigate_to("resume_analysis")

    st.markdown('<h2 class="jl-section-title">Key Features</h2>', unsafe_allow_html=True)

    render_feature_cards_grid(
        [
            (
                "Smart Job Search",
                "Find relevant job opportunities with powerful search and filters.",
                "search",
            ),
            (
                "Resume Analysis",
                "Extract your skills, experience, and key details from your resume.",
                "file-text",
            ),
            (
                "AI Recommendations",
                "Get personalized job suggestions based on your resume and skills.",
                "sparkles",
            ),
            (
                "Save & Track",
                "Save interesting jobs and manage your job search easily.",
                "bookmark",
            ),
        ]
    )

    render_about_card()


if __name__ == "__main__":
    render()
