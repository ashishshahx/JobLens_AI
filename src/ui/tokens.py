"""Design tokens for the JobLens AI SaaS UI system."""

from __future__ import annotations

COLORS: dict[str, str] = {
    "primary": "#2563EB",
    "primary_hover": "#1D4ED8",
    "primary_soft": "#EFF6FF",
    "primary_border": "#BFDBFE",
    "bg_app": "#F8FAFC",
    "bg_surface": "#FFFFFF",
    "bg_subtle": "#F1F5F9",
    "border": "#E2E8F0",
    "border_strong": "#CBD5E1",
    "text_primary": "#0F172A",
    "text_secondary": "#475569",
    "text_muted": "#64748B",
    "success": "#15803D",
    "success_bg": "#F0FDF4",
    "success_border": "#BBF7D0",
    "warning": "#B45309",
    "warning_bg": "#FFFBEB",
    "warning_border": "#FDE68A",
    "error": "#B91C1C",
    "error_bg": "#FEF2F2",
    "error_border": "#FECACA",
    "info": "#1D4ED8",
    "info_bg": "#EFF6FF",
    "info_border": "#BFDBFE",
}

TYPOGRAPHY: dict[str, str] = {
    "font_sans": "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif",
    "font_mono": "'JetBrains Mono', 'Cascadia Code', Consolas, monospace",
    "size_hero": "1.75rem",
    "size_h2": "1.25rem",
    "size_h3": "1.05rem",
    "size_body": "0.9375rem",
    "size_small": "0.8125rem",
    "size_badge": "0.75rem",
}

SPACING: dict[str, str] = {
    "xs": "0.25rem",
    "sm": "0.5rem",
    "md": "0.75rem",
    "lg": "1rem",
    "xl": "1.5rem",
    "2xl": "2rem",
}

RADIUS: dict[str, str] = {
    "sm": "6px",
    "md": "10px",
    "lg": "12px",
    "xl": "16px",
    "pill": "9999px",
}

SHADOWS: dict[str, str] = {
    "xs": "0 1px 2px rgba(15, 23, 42, 0.04)",
    "sm": "0 1px 3px rgba(15, 23, 42, 0.06), 0 1px 2px rgba(15, 23, 42, 0.04)",
    "md": "0 4px 12px rgba(15, 23, 42, 0.05)",
}
