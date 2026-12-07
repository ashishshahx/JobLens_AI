"""Reusable lavender SaaS UI components and navigation."""

from src.ui.components import (
    chip_html,
    company_initials,
    format_salary_range,
    render_about_card,
    render_action_card_header,
    render_empty_state,
    render_error_state,
    render_feature_card,
    render_feature_cards_grid,
    render_info_banner,
    render_job_details,
    render_page_title,
    render_saas_job_card,
    render_welcome_hero,
)
from src.ui.icons import about_target_svg, hero_laptop_svg, lucide_svg
from src.ui.navigation import (
    PAGE_PATHS,
    init_session_state,
    navigate_to,
    setup_page_shell,
)
from src.ui.styles import apply_global_styles, load_theme_css

__all__ = [
    "PAGE_PATHS",
    "about_target_svg",
    "apply_global_styles",
    "chip_html",
    "company_initials",
    "format_salary_range",
    "hero_laptop_svg",
    "init_session_state",
    "load_theme_css",
    "lucide_svg",
    "navigate_to",
    "render_about_card",
    "render_action_card_header",
    "render_empty_state",
    "render_error_state",
    "render_feature_card",
    "render_feature_cards_grid",
    "render_info_banner",
    "render_job_details",
    "render_page_title",
    "render_saas_job_card",
    "render_welcome_hero",
    "setup_page_shell",
]
