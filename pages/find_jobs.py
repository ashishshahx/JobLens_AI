"""JobLens AI — Find Jobs page (Phase 3: Details, Filters, Cache & Demo Mode)."""

from __future__ import annotations

import streamlit as st

import src.services as job_services
from src.config.settings import load_configuration
from src.database import SavedJobsRepository
from src.jobs.filters import (
    JobFilterCriteria,
    apply_job_filters,
    get_available_filter_options,
)
from src.services import JobSearchResponse
from src.ui import (
    render_card,
    render_empty_state,
    render_error_state,
    render_info_banner,
    render_job_card,
    render_job_details,
    render_page_header,
    render_section_header,
    setup_page_shell,
)

MAX_QUERY_LENGTH = 120


def _clear_filters() -> None:
    """Reset all active result filters in session state."""
    st.session_state["filter_keyword"] = ""
    st.session_state["filter_location"] = ""
    st.session_state["filter_company"] = "All"
    st.session_state["filter_job_type"] = "All"
    st.session_state["filter_posted_within"] = "All"
    st.session_state["filter_min_salary"] = 0


def _render_status_banner(
    response: JobSearchResponse,
    query: str,
    location: str,
) -> None:
    """Render an accurate data-freshness banner for LIVE, CACHED, STALE, or DEMO."""
    provider_label = response.active_provider or "Unknown"
    loc_label = f" in '{location}'" if location else ""
    status = response.data_status.lower()

    if status == "demo":
        render_info_banner(
            title="DEMO MODE",
            message=(
                f"Showing {len(response.jobs)} illustrative sample listing(s). "
                "These are fictional roles, not live open vacancies, and Apply Now is disabled."
            ),
            variant="warning",
        )
        return

    if status == "cached":
        render_info_banner(
            title=f"CACHED · {provider_label}",
            message=(
                f"Showing {len(response.jobs)} cached listing(s) for '{query}'{loc_label} "
                f"(fetched {response.fetched_at or 'unknown'}). {response.cache_notice or ''}"
            ).strip(),
            variant="info",
        )
        return

    if status == "stale":
        render_info_banner(
            title=f"STALE CACHE · {provider_label}",
            message=(
                f"Live provider failed ({response.fallback_reason or 'unavailable'}). "
                f"Showing expired cached results from {response.fetched_at or 'unknown'}."
            ),
            variant="warning",
        )
        return

    render_info_banner(
        title=f"LIVE · {provider_label}",
        message=(
            f"Found {len(response.jobs)} live listing(s) for '{query}'{loc_label} "
            f"(fetched {response.fetched_at or 'just now'})."
        ),
        variant="success",
    )
    if response.cache_notice and not response.cache_persisted:
        st.caption(f"Cache policy note: {response.cache_notice}")


def _render_filter_panel(jobs: list) -> list:
    """Render only filters supported by the available jobs and return filtered jobs."""
    options = get_available_filter_options(jobs)

    render_card(
        title="Filters",
        description="Refine current results using fields actually supplied by the data.",
        icon="sliders",
        badge_text=f"{len(jobs)} Total",
        badge_variant="info",
    )

    if st.button("Clear Filters", key="clear_filters_btn", use_container_width=True):
        _clear_filters()
        st.rerun()

    keyword_val = st.text_input(
        "Filter by keyword",
        key="filter_keyword",
        placeholder="e.g., Django, SQL",
    )
    location_val = st.text_input(
        "Filter by location",
        key="filter_location",
        placeholder="e.g., Bengaluru, Remote",
    )

    company_val = "All"
    if options["companies"]:
        company_options = ["All", *options["companies"]]
        if st.session_state.get("filter_company") not in company_options:
            st.session_state["filter_company"] = "All"
        company_val = st.selectbox(
            "Company",
            options=company_options,
            key="filter_company",
        )

    job_type_val = "All"
    if options["job_types"]:
        type_options = ["All", *options["job_types"]]
        if st.session_state.get("filter_job_type") not in type_options:
            st.session_state["filter_job_type"] = "All"
        job_type_val = st.selectbox(
            "Job Type",
            options=type_options,
            key="filter_job_type",
        )

    posted_val = "All"
    if options["has_dates"]:
        posted_val = st.selectbox(
            "Date Posted",
            options=["All", "Last 7 days", "Last 30 days"],
            key="filter_posted_within",
        )

    min_salary_val: float | None = None
    if options["has_salaries"] and options["salary_bounds"] is not None:
        sal_min, sal_max = options["salary_bounds"]
        if sal_max > sal_min:
            selected_sal = st.slider(
                "Minimum Salary",
                min_value=0,
                max_value=int(sal_max),
                step=max(1, int((sal_max - sal_min) // 10)),
                key="filter_min_salary",
            )
            min_salary_val = float(selected_sal) if selected_sal > 0 else None

    criteria = JobFilterCriteria(
        keyword=keyword_val,
        location=location_val,
        company=company_val,
        job_type=job_type_val,
        posted_within=posted_val,
        min_salary=min_salary_val,
    )
    return apply_job_filters(jobs, criteria)


def render() -> None:
    """Render the Find Jobs page."""
    setup_page_shell()

    mode = st.radio(
        "Search Mode",
        options=["Live Search (Jooble)", "Demo Mode (Sample Data)"],
        horizontal=True,
        key="search_mode",
        help="Demo Mode uses fictional sample jobs and never mixes with live results.",
    )
    is_demo = mode == "Demo Mode (Sample Data)"

    render_page_header(
        title="Find Jobs — Demo Mode" if is_demo else "Find Jobs",
        subtitle=(
            "Explore illustrative fictional listings without API credentials."
            if is_demo
            else "Search live external job listings, inspect full details, and apply via original URLs."
        ),
        badge_text="DEMO MODE" if is_demo else "Phase 3 — Details & Filters",
        badge_variant="upcoming" if is_demo else "info",
    )

    repo = SavedJobsRepository(load_configuration()["database_path"])
    saved_keys = repo.get_saved_job_keys()

    def _toggle_save(job_obj: object, currently_saved: bool) -> None:
        if currently_saved:
            res = repo.remove_job(
                getattr(job_obj, "source", ""),
                getattr(job_obj, "job_id", ""),
            )
            if res.ok:
                st.rerun()
            elif res.error_message:
                render_error_state("Library Error", res.error_message)
        else:
            res = repo.save_job(job_obj)
            if res.ok:
                st.rerun()
            elif res.error_message:
                render_error_state("Library Error", res.error_message)

    selected_job = st.session_state.get("selected_job")
    if selected_job is not None:
        if st.button("← Back to Search Results", key="back_to_results_btn"):
            st.session_state["selected_job"] = None
            st.rerun()
        is_selected_saved = (
            selected_job.source,
            selected_job.job_id,
        ) in saved_keys
        render_job_details(
            selected_job,
            is_saved=is_selected_saved,
            on_toggle_save=_toggle_save,
        )
        return

    main_col, filter_col = st.columns([3, 1.25], gap="large")

    with main_col:
        render_section_header(
            title="Search Demo Listings" if is_demo else "Search Job Listings",
            subtitle=(
                "Filters the fictional sample dataset in data/demo_jobs.json."
                if is_demo
                else "Uses Jooble live search with data-driven filters and job details."
            ),
        )

        with st.form("find_jobs_search_form"):
            c1, c2 = st.columns([3, 2])
            with c1:
                query = st.text_input(
                    "Job title or keywords",
                    value=st.session_state.get("search_query", ""),
                    placeholder="e.g., Python Developer, Data Analyst",
                )
            with c2:
                location = st.text_input(
                    "Location",
                    value=st.session_state.get("search_location", ""),
                    placeholder="e.g., India, Bengaluru, Mumbai",
                )
            submitted = st.form_submit_button(
                "Load Demo Listings" if is_demo else "Search Jobs",
                type="primary",
                use_container_width=True,
            )

        if submitted:
            cleaned_query = query.strip()
            cleaned_location = location.strip()
            st.session_state["search_query"] = cleaned_query
            st.session_state["search_location"] = cleaned_location
            st.session_state["selected_job"] = None
            _clear_filters()

            if is_demo:
                st.session_state["last_search_attempt"] = {
                    "query": cleaned_query,
                    "location": cleaned_location,
                }
                st.session_state["last_search_response"] = (
                    job_services.get_demo_search_response(
                        query=cleaned_query,
                        location=cleaned_location,
                    )
                )
            elif not cleaned_query:
                st.session_state["last_search_attempt"] = None
                st.session_state["last_search_response"] = None
                render_error_state(
                    title="Invalid Search Query",
                    message="Please enter a job title or keyword.",
                    guidance="No external provider request was made.",
                )
            elif len(cleaned_query) > MAX_QUERY_LENGTH:
                st.session_state["last_search_attempt"] = None
                st.session_state["last_search_response"] = None
                render_error_state(
                    title="Search Query Too Long",
                    message=f"Keep your search query within {MAX_QUERY_LENGTH} characters.",
                )
            else:
                st.session_state["last_search_attempt"] = {
                    "query": cleaned_query,
                    "location": cleaned_location,
                }
                with st.spinner("Searching configured job providers..."):
                    st.session_state["last_search_response"] = job_services.search_jobs(
                        query=cleaned_query,
                        location=cleaned_location,
                    )

        if is_demo and (
            st.session_state.get("last_search_response") is None
            or st.session_state["last_search_response"].data_status != "demo"
        ):
            st.session_state["last_search_response"] = (
                job_services.get_demo_search_response()
            )
        elif (
            not is_demo
            and st.session_state.get("last_search_response") is not None
            and st.session_state["last_search_response"].data_status == "demo"
        ):
            st.session_state["last_search_response"] = None

        stored_response: JobSearchResponse | None = st.session_state.get(
            "last_search_response"
        )

        filtered_jobs = []
        if stored_response is not None and stored_response.ok:
            with filter_col:
                filtered_jobs = _render_filter_panel(stored_response.jobs)
        else:
            with filter_col:
                render_card(
                    title="Filters",
                    description="Run a search or switch to Demo Mode to filter available results.",
                    icon="sliders",
                    badge_text="No Active Results",
                    badge_variant="neutral",
                )

        render_section_header(
            title="Search Results",
            subtitle=(
                f"Showing {len(filtered_jobs)} of {len(stored_response.jobs)} listing(s)."
                if stored_response is not None and stored_response.ok
                else "Results display freshness status, details view, and verified Apply links."
            ),
        )

        if stored_response is None:
            render_empty_state(
                title="Ready to Search",
                description=(
                    "Enter a keyword and optional India location above, or switch to "
                    "Demo Mode to explore sample listings without API credentials."
                ),
                icon="search",
                badge_text="No Search Run Yet",
                badge_variant="neutral",
            )
        elif not stored_response.ok:
            render_error_state(
                title="Job Search Unavailable",
                message=stored_response.error_message or "Unable to fetch job listings.",
                guidance="Verify JOOBLE_API_KEY in .env or switch to Demo Mode above.",
            )
        else:
            last_attempt = st.session_state.get("last_search_attempt") or {}
            _render_status_banner(
                stored_response,
                query=last_attempt.get("query", st.session_state.get("search_query", "")),
                location=last_attempt.get(
                    "location", st.session_state.get("search_location", "")
                ),
            )
            if not stored_response.jobs:
                render_empty_state(
                    title="No Matching Jobs Found",
                    description=(
                        f"{stored_response.active_provider or 'Provider'} returned 0 listings. "
                        "Try broadening your keywords or location."
                    ),
                    icon="search",
                    badge_text="0 Results",
                    badge_variant="neutral",
                )
            elif not filtered_jobs:
                render_empty_state(
                    title="No Listings Match Current Filters",
                    description="Adjust or clear your active filters to see the fetched listings.",
                    icon="sliders",
                    badge_text="Filtered Out",
                    badge_variant="neutral",
                )
            else:
                for idx, job in enumerate(filtered_jobs):
                    job_is_saved = (job.source, job.job_id) in saved_keys
                    if render_job_card(
                        job,
                        index=idx,
                        is_saved=job_is_saved,
                        on_toggle_save=_toggle_save,
                    ):
                        st.session_state["selected_job"] = job
                        st.rerun()


if __name__ == "__main__":
    render()
