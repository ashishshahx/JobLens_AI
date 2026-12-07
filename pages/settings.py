"""JobLens AI — Settings page."""

from __future__ import annotations

import streamlit as st

from src.config.settings import (
    APP_VERSION,
    get_health_status,
    get_provider_config_status,
    load_configuration,
)
from src.ui import (
    render_card,
    render_empty_state,
    render_error_state,
    render_loading_state,
    render_page_header,
    render_section_header,
    render_stat_card,
    setup_page_shell,
)


def render() -> None:
    """Render the Settings page."""
    setup_page_shell()
    config = load_configuration()
    health = get_health_status(config)
    provider_status = get_provider_config_status()

    render_page_header(
        title="Settings",
        subtitle=(
            "Manage UI preferences, inspect planned job data sources, and verify "
            "application runtime health."
        ),
        badge_text=f"Health: {health['status']}",
        badge_variant="success" if health["status"] == "Healthy" else "warning",
    )

    tab_prefs, tab_sources, tab_app = st.tabs(
        ["Application Preferences", "Data Source Information", "Application Info & Health"]
    )

    with tab_prefs:
        render_section_header(
            title="Display & UI State Controls",
            subtitle="Preferences below apply to the current browser session.",
        )
        density = st.selectbox(
            "Card Layout Density",
            options=["Comfortable", "Compact"],
            index=0
            if st.session_state.get("layout_density", "Comfortable") == "Comfortable"
            else 1,
            key="settings_density_select",
        )
        if density != st.session_state.get("layout_density"):
            st.session_state["layout_density"] = density
            st.rerun()

        preview_state = st.selectbox(
            "Inspect Reusable UI State Component",
            options=["None", "Empty State", "Loading State", "Error State"],
            key="settings_state_preview_select",
            help="Preview the shared empty, loading, and error components built in Phase 1.",
        )
        if preview_state == "Empty State":
            render_empty_state(
                title="Sample Reusable Empty State",
                description="Used whenever a list, library, or search result has no records to display.",
                icon="inbox",
                badge_text="Empty",
            )
        elif preview_state == "Loading State":
            render_loading_state(
                "Sample Reusable Loading State: checking request status..."
            )
        elif preview_state == "Error State":
            render_error_state(
                title="Sample Reusable Error State",
                message="Displays clear, user-friendly error feedback without exposing secrets or stack traces.",
            )

    with tab_sources:
        render_section_header(
            title="Configured Job Providers",
            subtitle="External API adapters are planned for Phase 2. Credentials are never displayed.",
        )
        providers = [
            (
                "Jooble (Primary — ADR-003)",
                "Planned primary job search API. Endpoint and India domain terms to be verified in Phase 2.",
                provider_status["jooble"],
                "Phase 2 Target",
            ),
            (
                "Adzuna (Secondary — ADR-003)",
                "Planned secondary job search API supporting India ('in') listings, pending registration & terms check.",
                provider_status["adzuna"],
                "Phase 2 Evaluation",
            ),
            (
                "JSearch via RapidAPI (Optional — ADR-004)",
                "Deferred optional provider; evaluated only if primary and secondary coverage is insufficient.",
                provider_status["jsearch"],
                "Deferred",
            ),
        ]
        for name, desc, configured, stage in providers:
            cred_text = (
                "Environment variable detected"
                if configured
                else "Credentials not configured"
            )
            render_card(
                title=name,
                description=desc,
                icon="database",
                badge_text=f"{stage} | Not Connected",
                badge_variant="upcoming",
                meta=f"Credential check: {cred_text}",
            )

    with tab_app:
        render_section_header(
            title="Application Health & Phase 0 Foundation",
            subtitle="Live runtime checks preserved from Phase 0.",
        )
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            render_stat_card(
                label="Application Status",
                value=health["status"],
                hint="Baseline directories verified",
                icon="shield",
            )
        with col2:
            render_stat_card(
                label="Python Runtime",
                value=health["python_version"],
                hint="Project-local .venv",
                icon="info",
            )
        with col3:
            render_stat_card(
                label="Streamlit",
                value=health["streamlit_version"],
                hint=f"App build {APP_VERSION}",
                icon="info",
            )
        with col4:
            render_stat_card(
                label="Environment",
                value=health["app_env"],
                hint=".env active" if health["env_file_present"] else "Using defaults (.env.example)",
                icon="settings",
            )

        left, right = st.columns(2)
        with left:
            st.markdown("**Runtime Configuration**")
            st.write(f"- `.env.example` present: `{'Yes' if health['env_example_present'] else 'No'}`")
            st.write(f"- Local `.env` configured: `{'Yes' if health['env_file_present'] else 'No (using defaults)'}`")
            st.write(f"- Configured DB path: `{config['database_path']}`")
            st.write(f"- Cache TTL (minutes): `{config['cache_ttl_minutes']}`")
            st.write(f"- Request timeout (seconds): `{config['request_timeout_seconds']}`")
            st.write(f"- Max resume size (MB): `{config['max_resume_size_mb']}`")

        with right:
            st.markdown("**Baseline Project Directories**")
            for folder, exists in health["directories"].items():
                state = "Present" if exists else "Missing"
                st.write(f"- `{folder}/`: **{state}**")


if __name__ == "__main__":
    render()
