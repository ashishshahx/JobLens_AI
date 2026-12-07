"""Reusable SaaS UI components for JobLens AI."""

from __future__ import annotations

from html import escape
from typing import Iterable

import streamlit as st

from src.ui.icons import lucide_svg

BADGE_VARIANTS = {"neutral", "info", "success", "warning", "error", "upcoming"}
BANNER_VARIANTS = {"info", "warning", "error", "success"}


def badge_html(label: str, variant: str = "neutral") -> str:
    """Build sanitized HTML for a status or metadata badge."""
    safe_variant = variant if variant in BADGE_VARIANTS else "neutral"
    return f'<span class="jl-badge jl-badge-{safe_variant}">{escape(label)}</span>'


def render_badge(label: str, variant: str = "neutral") -> None:
    """Render a standalone status badge."""
    st.markdown(badge_html(label, variant=variant), unsafe_allow_html=True)


def render_page_header(
    title: str,
    subtitle: str,
    badge_text: str | None = None,
    badge_variant: str = "info",
) -> None:
    """Render the consistent top page header with optional status badge."""
    badge_markup = (
        badge_html(badge_text, variant=badge_variant) if badge_text else ""
    )
    st.markdown(
        f"""
        <div class="jl-page-header">
            <div class="jl-page-header-top">
                <h1 class="jl-page-title">{escape(title)}</h1>
                {badge_markup}
            </div>
            <p class="jl-page-subtitle">{escape(subtitle)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_section_header(title: str, subtitle: str | None = None) -> None:
    """Render a section heading with optional explanatory caption."""
    subtitle_html = (
        f'<p class="jl-section-subtitle">{escape(subtitle)}</p>'
        if subtitle
        else ""
    )
    st.markdown(
        f"""
        <div class="jl-section-header">
            <h2 class="jl-section-title">{escape(title)}</h2>
            {subtitle_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_card(
    title: str,
    description: str,
    icon: str = "briefcase",
    badge_text: str | None = None,
    badge_variant: str = "neutral",
    meta: str | None = None,
) -> None:
    """Render a structured surface card with optional Lucide icon, badge, and footer."""
    badge_markup = (
        badge_html(badge_text, variant=badge_variant) if badge_text else ""
    )
    meta_markup = (
        f'<div class="jl-card-meta">{escape(meta)}</div>' if meta else ""
    )
    st.markdown(
        f"""
        <div class="jl-card">
            <div class="jl-card-header">
                <div class="jl-card-title-wrap">
                    <span class="jl-card-icon">{lucide_svg(icon, size=18)}</span>
                    <h3 class="jl-card-title">{escape(title)}</h3>
                </div>
                {badge_markup}
            </div>
            <p class="jl-card-body">{escape(description)}</p>
            {meta_markup}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_stat_card(
    label: str,
    value: str,
    hint: str,
    icon: str = "info",
) -> None:
    """Render a compact metric card strictly from verified/local values."""
    st.markdown(
        f"""
        <div class="jl-stat-card">
            <div class="jl-stat-label">
                <span>{escape(label)}</span>
                <span>{lucide_svg(icon, size=15)}</span>
            </div>
            <div class="jl-stat-value">{escape(value)}</div>
            <div class="jl-stat-hint">{escape(hint)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_empty_state(
    title: str,
    description: str,
    icon: str = "inbox",
    badge_text: str | None = "Empty State",
    badge_variant: str = "neutral",
    suggestions: Iterable[str] | None = None,
) -> None:
    """Render an honest, centered empty-state container with next-step guidance."""
    badge_markup = (
        badge_html(badge_text, variant=badge_variant) if badge_text else ""
    )
    items_html = ""
    if suggestions:
        escaped_items = "".join(
            f"<li>{escape(item)}</li>" for item in suggestions
        )
        items_html = f'<ul class="jl-state-list">{escaped_items}</ul>'

    st.markdown(
        f"""
        <div class="jl-state-box">
            <div class="jl-state-icon">{lucide_svg(icon, size=22)}</div>
            <div>{badge_markup}</div>
            <h3 class="jl-state-title">{escape(title)}</h3>
            <p class="jl-state-desc">{escape(description)}</p>
            {items_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_info_banner(
    title: str,
    message: str,
    variant: str = "info",
    icon: str | None = None,
) -> None:
    """Render a semantic callout banner (info, warning, error, success)."""
    safe_variant = variant if variant in BANNER_VARIANTS else "info"
    default_icons = {
        "info": "info",
        "warning": "clock",
        "error": "alert-circle",
        "success": "check-circle",
    }
    icon_name = icon or default_icons[safe_variant]
    st.markdown(
        f"""
        <div class="jl-banner jl-banner-{safe_variant}">
            <span style="flex-shrink:0; margin-top:2px;">{lucide_svg(icon_name, size=18)}</span>
            <div><strong>{escape(title)}:</strong> {escape(message)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_loading_state(message: str = "Checking application state...") -> None:
    """Render a consistent loading status container."""
    st.markdown(
        f"""
        <div class="jl-loading-box">
            <span style="color: var(--jl-primary);">{lucide_svg("clock", size=18)}</span>
            <span>{escape(message)}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_error_state(
    title: str,
    message: str,
    guidance: str | None = None,
) -> None:
    """Render a consistent error message container without exposing internals."""
    detail = f"{message} {guidance}".strip() if guidance else message
    render_info_banner(
        title=title,
        message=detail,
        variant="error",
        icon="alert-circle",
    )


def _freshness_badge(data_status: str, source: str) -> str:
    """Return a consistent status badge for LIVE, CACHED, STALE, or DEMO."""
    normalized = (data_status or "live").strip().lower()
    variant_map = {
        "live": "success",
        "cached": "info",
        "stale": "warning",
        "demo": "upcoming",
    }
    label = f"{normalized.upper()} · {source}"
    return badge_html(label, variant=variant_map.get(normalized, "neutral"))


def format_salary_range(
    salary_min: float | None,
    salary_max: float | None,
) -> str:
    """Format optional numeric salary bounds without fabricating missing values."""
    if salary_min is not None and salary_max is not None:
        return f"{salary_min:,.0f} - {salary_max:,.0f}"
    if salary_min is not None:
        return f"From {salary_min:,.0f}"
    if salary_max is not None:
        return f"Up to {salary_max:,.0f}"
    return "Not provided"


def render_job_card(
    job: object,
    index: int,
    *,
    is_saved: bool = False,
    on_toggle_save: object = None,
) -> bool:
    """Render a normalized job listing card and return True if View Details is clicked."""
    title = getattr(job, "title", "") or "Untitled Role"
    company = getattr(job, "company", "") or "Not provided"
    location = getattr(job, "location", "") or "Not provided"
    description = (
        getattr(job, "description", "")
        or "No description preview supplied by provider."
    )
    if len(description) > 260:
        description = f"{description[:257].rstrip()}..."
    job_type = getattr(job, "job_type", "")
    posted_date = getattr(job, "posted_date", "")
    source = getattr(job, "source", "Unknown")
    data_status = getattr(job, "data_status", "live").lower()
    job_url = getattr(job, "job_url", "")
    job_id = getattr(job, "job_id", index)

    badges = [_freshness_badge(data_status, source)]
    if job_type:
        badges.append(badge_html(job_type, variant="info"))
    if is_saved:
        badges.append(badge_html("Saved", variant="success"))

    meta_parts = [f"Company: {company}", f"Location: {location}"]
    if posted_date:
        meta_parts.append(f"Posted: {posted_date[:10]}")

    view_clicked = False
    with st.container(border=True):
        top_left, top_right = st.columns([3, 1.4])
        with top_left:
            st.markdown(f"**{escape(title)}**")
            st.caption(" · ".join(meta_parts))
        with top_right:
            st.markdown(
                f"<div style='text-align:right;'>{' '.join(badges)}</div>",
                unsafe_allow_html=True,
            )

        st.write(description)

        if on_toggle_save is not None:
            c_attr, c_save, c_details, c_apply = st.columns([1.6, 0.9, 1.0, 1.1])
        else:
            c_attr, c_details, c_apply = st.columns([2, 1.1, 1.2])
            c_save = None

        with c_attr:
            if source == "Adzuna":
                st.caption("Jobs by Adzuna")
            elif data_status == "demo":
                st.caption("DEMO DATA — Illustrative sample only")
        if c_save is not None and callable(on_toggle_save):
            with c_save:
                if st.button(
                    "Remove" if is_saved else "Save",
                    key=f"save_toggle_{index}_{job_id}",
                    use_container_width=True,
                ):
                    on_toggle_save(job, is_saved)
        with c_details:
            view_clicked = st.button(
                "View Details",
                key=f"view_details_{index}_{job_id}",
                use_container_width=True,
            )
        with c_apply:
            if data_status == "demo":
                st.button(
                    "Apply Disabled (Demo)",
                    disabled=True,
                    key=f"apply_demo_{index}_{job_id}",
                    use_container_width=True,
                )
            elif job_url:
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
                    key=f"apply_unavailable_{index}_{job_id}",
                    use_container_width=True,
                )
    return view_clicked


def render_job_details(
    job: object,
    *,
    is_saved: bool = False,
    on_toggle_save: object = None,
) -> None:
    """Render the full Job Details view for a selected NormalizedJob."""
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
    data_status = getattr(job, "data_status", "live").lower()
    fetched_at = getattr(job, "fetched_at", "") or "Not provided"
    job_url = getattr(job, "job_url", "")

    if data_status == "demo":
        render_info_banner(
            title="DEMO MODE",
            message=(
                "This is an illustrative sample listing with fictional company data. "
                "It is not a live open vacancy and Apply Now is disabled."
            ),
            variant="warning",
        )

    with st.container(border=True):
        top_left, top_right = st.columns([3, 1.3])
        with top_left:
            st.subheader(title)
            st.caption(f"{company} · {location}")
        with top_right:
            st.markdown(
                f"<div style='text-align:right;'>{_freshness_badge(data_status, source)}</div>",
                unsafe_allow_html=True,
            )

        st.divider()

        m1, m2, m3, m4 = st.columns(4)
        with m1:
            st.markdown("**Job Type**")
            st.write(job_type)
        with m2:
            st.markdown("**Salary**")
            st.write(salary_text)
        with m3:
            st.markdown("**Posted Date**")
            st.write(posted_date)
        with m4:
            st.markdown("**Fetched At**")
            st.write(fetched_at)

        st.divider()
        st.markdown("**Job Description**")
        st.write(description)

        st.divider()
        st.markdown("**Source & Application Link**")
        st.write(f"- Source / Provider: `{source}` (`{data_status.upper()}`)")
        if callable(on_toggle_save):
            if st.button(
                "Remove from Library" if is_saved else "Save to Library",
                key=f"details_save_toggle_{getattr(job, 'job_id', 'job')}",
            ):
                on_toggle_save(job, is_saved)
        if data_status == "demo":
            st.write("- Original Application URL: `Disabled in Demo Mode`")
            st.button(
                "Apply Now (Disabled in Demo Mode)",
                disabled=True,
                key=f"details_apply_demo_{getattr(job, 'job_id', 'demo')}",
            )
        elif job_url:
            st.write(f"- Original Application URL: {job_url}")
            st.link_button("Apply Now", url=job_url, type="primary")
        else:
            st.write("- Original Application URL: `Unavailable`")
            st.button(
                "Apply Link Unavailable",
                disabled=True,
                key=f"details_apply_missing_{getattr(job, 'job_id', 'missing')}",
            )
