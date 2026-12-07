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


def render_job_card(job: object, index: int) -> None:
    """Render a normalized job listing card with provenance and Apply Now link."""
    title = getattr(job, "title", "") or "Untitled Role"
    company = getattr(job, "company", "") or "Company not provided"
    location = getattr(job, "location", "") or "Location not provided"
    description = getattr(job, "description", "") or "No description preview supplied by provider."
    if len(description) > 280:
        description = f"{description[:277].rstrip()}..."
    job_type = getattr(job, "job_type", "")
    posted_date = getattr(job, "posted_date", "")
    source = getattr(job, "source", "Unknown")
    data_status = getattr(job, "data_status", "live").capitalize()
    job_url = getattr(job, "job_url", "")

    badges = [badge_html(f"{data_status} · {source}", variant="success" if data_status == "Live" else "neutral")]
    if job_type:
        badges.append(badge_html(job_type, variant="info"))

    meta_parts = [f"Company: {company}", f"Location: {location}"]
    if posted_date:
        meta_parts.append(f"Posted: {posted_date}")

    with st.container(border=True):
        top_left, top_right = st.columns([3, 1.3])
        with top_left:
            st.markdown(f"**{escape(title)}**")
            st.caption(" · ".join(meta_parts))
        with top_right:
            st.markdown(
                f"<div style='text-align:right;'>{' '.join(badges)}</div>",
                unsafe_allow_html=True,
            )

        st.write(description)

        action_left, action_right = st.columns([3, 1.3])
        with action_left:
            if source == "Adzuna":
                st.caption("Jobs by Adzuna")
        with action_right:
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
                    key=f"apply_unavailable_{index}_{getattr(job, 'job_id', index)}",
                    use_container_width=True,
                )
