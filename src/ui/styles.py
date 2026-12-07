"""Stylesheet loading and global CSS injection for JobLens AI."""

from __future__ import annotations

import streamlit as st

from src.config.settings import PROJECT_ROOT

THEME_CSS_PATH = PROJECT_ROOT / "assets" / "styles" / "theme.css"


@st.cache_data
def load_theme_css() -> str:
    """Read the central design-system stylesheet from disk."""
    if not THEME_CSS_PATH.is_file():
        return ""
    return THEME_CSS_PATH.read_text(encoding="utf-8")


def apply_global_styles(compact_density: bool = False) -> None:
    """Inject the shared SaaS stylesheet into the current Streamlit page."""
    css = load_theme_css()
    if css:
        st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
    if compact_density:
        st.markdown(
            '<div class="jl-density-compact"></div>',
            unsafe_allow_html=True,
        )
