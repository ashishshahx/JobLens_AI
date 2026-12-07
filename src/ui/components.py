"""Reusable lavender SaaS UI components for JobLens AI."""

from __future__ import annotations

from html import escape

import streamlit as st

from src.jobs.filters import extract_experience_label
from src.ui.icons import about_target_svg, hero_laptop_svg, lucide_svg

CHIP_VARIANTS = {"purple", "green", "amber", "neutral"}
BANNER_VARIANTS = {"info", "success", "warning", "error"}


def _compact_html(markup: str) -> str:
    """Collapse multi-line HTML indentation so CommonMark stays in HTML block mode."""
    return " ".join(line.strip() for line in markup.splitlines() if line.strip())


def chip_html(label: str, variant: str = "neutral") -> str:
    """Build sanitized HTML for a pill chip or match badge."""
    safe_variant = variant if variant in CHIP_VARIANTS else "neutral"
    return f'<span class="jl-chip jl-chip-{safe_variant}">{escape(label)}</span>'


def render_page_title(title: str, subtitle: str) -> None:
    """Render a clean SaaS page heading and subtitle."""
    st.markdown(
        _compact_html(
            f"""
            <div class="jl-page-title-block">
                <h1 class="jl-page-h1">{escape(title)}</h1>
                <p class="jl-page-sub">{escape(subtitle)}</p>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def render_welcome_hero() -> None:
    """Render the Home welcome banner with lavender gradient and illustration."""
    st.markdown(
        _compact_html(
            f"""
            <div class="jl-welcome-hero">
                <div class="jl-welcome-copy">
                    <h1 class="jl-welcome-title">
                        Welcome to <span class="jl-welcome-accent">JobLens AI</span> 👋
                    </h1>
                    <p class="jl-welcome-desc">
                        Find the right jobs, analyze your resume, and get AI-powered job
                        recommendations — all in one place.
                    </p>
                </div>
                <div class="jl-welcome-art">{hero_laptop_svg()}</div>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def render_action_card_header(
    title: str,
    description: str,
    icon: str,
) -> None:
    """Render the top surface of a primary Home action card."""
    st.markdown(
        _compact_html(
            f"""
            <div class="jl-action-card">
                <span class="jl-icon-box">{lucide_svg(icon, size=22)}</span>
                <div class="jl-action-copy">
                    <h3 class="jl-card-heading">{escape(title)}</h3>
                    <p class="jl-card-text">{escape(description)}</p>
                </div>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def feature_card_html(
    title: str,
    description: str,
    icon: str,
) -> str:
    """Return sanitized compact HTML for a single feature card."""
    return _compact_html(
        f"""
        <div class="jl-feature-card">
            <span class="jl-icon-box jl-icon-box-sm">{lucide_svg(icon, size=18)}</span>
            <h4 class="jl-feature-title">{escape(title)}</h4>
            <p class="jl-feature-desc">{escape(description)}</p>
        </div>
        """
    )


def render_feature_card(
    title: str,
    description: str,
    icon: str,
) -> None:
    """Render an informational Key Features card."""
    st.markdown(feature_card_html(title=title, description=description, icon=icon), unsafe_allow_html=True)


def render_feature_cards_grid(
    cards: list[tuple[str, str, str]],
    columns: int = 4,
) -> None:
    """Render equal-height feature cards inside a desktop CSS Grid."""
    grid_cls = "jl-features-grid-3" if columns == 3 else "jl-features-grid"
    cards_html = "".join(
        feature_card_html(title=title, description=description, icon=icon)
        for title, description, icon in cards
    )
    st.markdown(
        f'<div class="{grid_cls}">{cards_html}</div>',
        unsafe_allow_html=True,
    )


def render_about_card() -> None:
    """Render the About JobLens AI informational card."""
    st.markdown(
        _compact_html(
            f"""
            <div class="jl-about-card">
                <div class="jl-about-left">
                    <span class="jl-icon-box jl-icon-box-sm">{lucide_svg("info", size=18)}</span>
                    <div>
                        <h3 class="jl-about-title">About JobLens AI</h3>
                        <p class="jl-about-desc">
                            JobLens AI is an AI-powered job search and recommendation platform
                            that helps you find the right opportunities, analyze your resume,
                            and discover relevant jobs based on your skills and experience.
                            Manage your job search and save interesting opportunities — all in one place.
                        </p>
                    </div>
                </div>
                <div class="jl-about-art">{about_target_svg()}</div>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def render_empty_state(
    title: str,
    description: str,
    icon: str = "inbox",
) -> None:
    """Render a clean centered empty state."""
    st.markdown(
        _compact_html(
            f"""
            <div class="jl-empty-box">
                <span class="jl-icon-box" style="margin: 0 auto;">{lucide_svg(icon, size=24)}</span>
                <h3 class="jl-empty-title">{escape(title)}</h3>
                <p class="jl-empty-desc">{escape(description)}</p>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def render_info_banner(
    title: str,
    message: str,
    variant: str = "info",
    icon: str | None = None,
) -> None:
    """Render a semantic callout banner (info, success, warning, error)."""
    safe_variant = variant if variant in BANNER_VARIANTS else "info"
    default_icons = {
        "info": "info",
        "success": "check-circle",
        "warning": "clock",
        "error": "alert-circle",
    }
    icon_name = icon or default_icons[safe_variant]
    st.markdown(
        _compact_html(
            f"""
            <div class="jl-banner jl-banner-{safe_variant}">
                <span style="flex-shrink:0; margin-top:2px;">{lucide_svg(icon_name, size=18)}</span>
                <div><strong>{escape(title)}:</strong> {escape(message)}</div>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def render_error_state(
    title: str,
    message: str,
    guidance: str | None = None,
) -> None:
    """Render a consistent user-friendly error banner."""
    detail = f"{message} {guidance}".strip() if guidance else message
    render_info_banner(
        title=title,
        message=detail,
        variant="error",
        icon="alert-circle",
    )


def format_salary_range(
    salary_min: float | None,
    salary_max: float | None,
) -> str:
    """Format optional numeric salary bounds without fabricating missing values."""
    if salary_min is not None and salary_max is not None:
        return f"₹{salary_min:,.0f} – ₹{salary_max:,.0f}"
    if salary_min is not None:
        return f"From ₹{salary_min:,.0f}"
    if salary_max is not None:
        return f"Up to ₹{salary_max:,.0f}"
    return "Not provided"


def company_initials(company: str) -> str:
    """Return 2-character initials for a company avatar fallback."""
    words = [w for w in (company or "").strip().split() if w and w[0].isalnum()]
    if not words:
        return "JL"
    if len(words) == 1:
        return words[0][:2].upper()
    return f"{words[0][0]}{words[1][0]}".upper()


def render_saas_job_card(
    job: object,
    index: int,
    *,
    match_score: float | None = None,
    insufficient_match: bool = False,
    explanation: str | None = None,
    matched_skills: list[str] | None = None,
    missing_skills: list[str] | None = None,
    is_saved: bool = False,
    on_toggle_save: object = None,
    key_prefix: str = "job",
) -> bool:
    """Render a modern SaaS job card matching the reference layout."""
    title = getattr(job, "title", "") or "Untitled Role"
    company = getattr(job, "company", "") or "Not provided"
    location = getattr(job, "location", "") or "Not provided"
    job_type = getattr(job, "job_type", "")
    posted_raw = getattr(job, "posted_date", "")
    posted_label = posted_raw[:10] if posted_raw else ""
    salary_min = getattr(job, "salary_min", None)
    salary_max = getattr(job, "salary_max", None)
    salary_text = (
        format_salary_range(salary_min, salary_max)
        if (salary_min is not None or salary_max is not None)
        else ""
    )
    experience_label = extract_experience_label(job) if hasattr(job, "title") else ""
    source = getattr(job, "source", "Unknown")
    data_status = getattr(job, "data_status", "live").upper()
    job_url = getattr(job, "job_url", "")
    job_id = getattr(job, "job_id", index)

    initials = company_initials(company if company != "Not provided" else title)

    meta_items: list[str] = []
    if job_type:
        meta_items.append(
            f'<span class="jl-job-meta-item">{lucide_svg("briefcase", 14)} {escape(job_type)}</span>'
        )
    if experience_label:
        meta_items.append(
            f'<span class="jl-job-meta-item">{lucide_svg("clock", 14)} {escape(experience_label)}</span>'
        )
    if salary_text:
        meta_items.append(
            f'<span class="jl-job-meta-item">{escape(salary_text)}</span>'
        )
    meta_items.append(chip_html(f"{data_status} · {source}", variant="neutral"))

    view_clicked = False
    with st.container(border=False, key=f"jl_card_{key_prefix}_{index}_{job_id}"):
        c_logo, c_main, c_actions = st.columns([0.65, 3.4, 1.55], gap="medium")

        with c_logo:
            st.markdown(
                f'<div class="jl-company-avatar">{escape(initials)}</div>',
                unsafe_allow_html=True,
            )

        with c_main:
            st.markdown(
                _compact_html(
                    f"""
                    <h4 class="jl-job-title">{escape(title)}</h4>
                    <p class="jl-job-company">{escape(company)} · {escape(location)}</p>
                    <div class="jl-job-meta">{"".join(meta_items)}</div>
                    """
                ),
                unsafe_allow_html=True,
            )

            if explanation:
                st.markdown(
                    f'<p class="jl-job-match-explain">{escape(explanation)}</p>',
                    unsafe_allow_html=True,
                )
            if matched_skills:
                pills = " ".join(chip_html(s, variant="purple") for s in matched_skills)
                st.markdown(
                    f'<div class="jl-job-skills-row">Matched: {pills}</div>',
                    unsafe_allow_html=True,
                )
            if missing_skills:
                m_pills = " ".join(chip_html(s, variant="amber") for s in missing_skills)
                st.markdown(
                    f'<div class="jl-job-skills-row">Missing: {m_pills}</div>',
                    unsafe_allow_html=True,
                )

        with c_actions:
            right_badges: list[str] = []
            if insufficient_match:
                right_badges.append(chip_html("Insufficient Data", variant="neutral"))
            elif match_score is not None:
                variant = "green" if match_score >= 60 else "purple"
                right_badges.append(chip_html(f"{match_score:.0f}% Match", variant=variant))
            elif posted_label:
                right_badges.append(chip_html(posted_label, variant="neutral"))

            if right_badges:
                st.markdown(
                    f"<div style='text-align:right; margin-bottom:0.45rem;'>{''.join(right_badges)}</div>",
                    unsafe_allow_html=True,
                )

            view_clicked = st.button(
                "View Details →",
                type="primary",
                key=f"{key_prefix}_details_{index}_{job_id}",
                use_container_width=True,
            )

            btn_col1, btn_col2 = st.columns(2)
            with btn_col1:
                if job_url:
                    st.link_button(
                        "Apply",
                        url=job_url,
                        use_container_width=True,
                    )
                else:
                    st.button(
                        "No URL",
                        disabled=True,
                        key=f"{key_prefix}_nourl_{index}_{job_id}",
                        use_container_width=True,
                    )
            with btn_col2:
                if callable(on_toggle_save):
                    if st.button(
                        "Saved ✓" if is_saved else "Save",
                        key=f"{key_prefix}_save_{index}_{job_id}",
                        use_container_width=True,
                    ):
                        on_toggle_save(job, is_saved)

    return view_clicked


def render_job_details(
    job: object,
    *,
    is_saved: bool = False,
    on_toggle_save: object = None,
) -> None:
    """Render full job details and original Apply Now link."""
    title = getattr(job, "title", "") or "Untitled Role"
    company = getattr(job, "company", "") or "Not provided"
    location = getattr(job, "location", "") or "Not provided"
    description = getattr(job, "description", "") or "No description provided by source."
    job_type = getattr(job, "job_type", "") or "Not provided"
    salary_text = format_salary_range(
        getattr(job, "salary_min", None),
        getattr(job, "salary_max", None),
    )
    posted_date = getattr(job, "posted_date", "") or "Not provided"
    source = getattr(job, "source", "Unknown")
    data_status = getattr(job, "data_status", "live").upper()
    fetched_at = getattr(job, "fetched_at", "") or "Not provided"
    job_url = getattr(job, "job_url", "")
    experience = extract_experience_label(job) if hasattr(job, "title") else ""

    with st.container(border=False, key=f"jl_card_details_{getattr(job, 'job_id', 'item')}"):
        top_left, top_right = st.columns([3, 1.3], vertical_alignment="center")
        with top_left:
            st.markdown(
                _compact_html(
                    f"""
                    <h2 class="jl-section-title jl-section-title-tight">{escape(title)}</h2>
                    <p class="jl-job-company">{escape(company)} · {escape(location)}</p>
                    """
                ),
                unsafe_allow_html=True,
            )
        with top_right:
            st.markdown(
                f"<div style='text-align:right;'>{chip_html(f'{data_status} · {source}', variant='purple')}</div>",
                unsafe_allow_html=True,
            )

        st.divider()
        m1, m2, m3, m4 = st.columns(4)
        with m1:
            st.markdown("**Job Type**")
            st.write(job_type)
        with m2:
            st.markdown("**Experience**")
            st.write(experience or "Not specified")
        with m3:
            st.markdown("**Salary**")
            st.write(salary_text)
        with m4:
            st.markdown("**Posted Date**")
            st.write(posted_date[:10] if posted_date != "Not provided" else "Not provided")

        st.divider()
        st.markdown("**Job Description**")
        st.write(description)

        st.divider()
        st.markdown("**Source & Application Link**")
        st.caption(f"Source: {source} ({data_status}) · Fetched: {fetched_at}")

        a1, a2, _ = st.columns([1.2, 1.2, 2])
        with a1:
            if job_url:
                st.link_button(
                    "Apply Now",
                    url=job_url,
                    type="primary",
                    use_container_width=True,
                )
            else:
                st.button(
                    "Apply Link Unavailable",
                    disabled=True,
                    key=f"details_apply_missing_{getattr(job, 'job_id', 'missing')}",
                    use_container_width=True,
                )
        with a2:
            if callable(on_toggle_save):
                if st.button(
                    "Remove from Saved" if is_saved else "Save Job",
                    key=f"details_save_{getattr(job, 'job_id', 'job')}",
                    use_container_width=True,
                ):
                    on_toggle_save(job, is_saved)
