"""Design tokens for the JobLens AI lavender/purple SaaS UI system."""

from __future__ import annotations

COLORS: dict[str, str] = {
    "primary": "#6C3CF0",
    "primary_hover": "#5528D8",
    "primary_soft": "#F1EBFF",
    "primary_tint": "#F6F3FE",
    "primary_border": "#DDD5FA",
    "bg_app": "#F8F9FD",
    "bg_surface": "#FFFFFF",
    "bg_subtle": "#F6F3FE",
    "border": "#E7E5F0",
    "border_strong": "#D5D1E5",
    "text_primary": "#17152B",
    "text_secondary": "#6B6880",
    "text_muted": "#8A879E",
    "success": "#16A34A",
    "success_bg": "#DCFCE7",
    "success_border": "#BBF7D0",
    "warning": "#B45309",
    "warning_bg": "#FEF3C7",
    "warning_border": "#FDE68A",
    "error": "#DC2626",
    "error_bg": "#FEE2E2",
    "error_border": "#FECACA",
    "info": "#6C3CF0",
    "info_bg": "#F1EBFF",
    "info_border": "#DDD5FA",
}

TYPOGRAPHY: dict[str, str] = {
    "font_sans": "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif",
    "font_mono": "'JetBrains Mono', 'Cascadia Code', Consolas, monospace",
    "size_welcome": "32px",
    "size_hero": "30px",
    "size_section": "22px",
    "size_h2": "22px",
    "size_h3": "18px",
    "size_job_title": "17px",
    "size_body": "14px",
    "size_secondary": "13px",
    "size_small": "12px",
    "size_badge": "12px",
}

SPACING: dict[str, str] = {
    "xs": "4px",
    "sm": "8px",
    "md": "12px",
    "lg": "16px",
    "xl": "24px",
    "section": "28px",
    "major": "36px",
}

RADIUS: dict[str, str] = {
    "sm": "8px",
    "md": "12px",
    "lg": "14px",
    "xl": "16px",
    "pill": "9999px",
}

SHADOWS: dict[str, str] = {
    "xs": "0 1px 2px rgba(23, 21, 43, 0.04)",
    "sm": "0 2px 8px rgba(23, 21, 43, 0.05)",
    "md": "0 6px 20px rgba(108, 60, 240, 0.08)",
}
