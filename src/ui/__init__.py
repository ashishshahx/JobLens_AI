"""Reusable UI design system and components for JobLens AI."""

from src.ui.components import (
    badge_html,
    format_salary_range,
    render_badge,
    render_card,
    render_empty_state,
    render_error_state,
    render_info_banner,
    render_job_card,
    render_job_details,
    render_loading_state,
    render_page_header,
    render_section_header,
    render_stat_card,
)
from src.ui.icons import lucide_svg
from src.ui.navigation import (
    PAGE_PATHS,
    init_session_state,
    navigate_to,
    setup_page_shell,
)
from src.ui.styles import apply_global_styles, load_theme_css

__all__ = [
    "PAGE_PATHS",
    "apply_global_styles",
    "badge_html",
    "format_salary_range",
    "init_session_state",
    "load_theme_css",
    "lucide_svg",
    "navigate_to",
    "render_badge",
    "render_card",
    "render_empty_state",
    "render_error_state",
    "render_info_banner",
    "render_job_card",
    "render_job_details",
    "render_loading_state",
    "render_page_header",
    "render_section_header",
    "render_stat_card",
    "setup_page_shell",
]
