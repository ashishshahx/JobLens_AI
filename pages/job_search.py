"""JobLens AI — Job Search page."""

from __future__ import annotations

from html import escape

import streamlit as st

import src.services as job_services
from src.config.settings import load_configuration
from src.database import WATCHLIST_STATUSES, SavedJobsRepository, SearchHistoryRepository
from src.jobs.filters import (
    EXPERIENCE_OPTIONS,
    JobFilterCriteria,
    apply_job_filters,
    get_available_filter_options,
)
from src.services import JobSearchResponse
from src.ui import (
    chip_html,
    lucide_svg,
    render_empty_state,
    render_error_state,
    render_info_banner,
    render_job_details,
    render_page_title,
    render_saas_job_card,
    setup_page_shell,
)

MAX_QUERY_LENGTH = 120
_SALARY_THRESHOLDS: dict[str, float | None] = {
    "Any Salary": None,
    "₹3+ LPA": 300000.0,
    "₹6+ LPA": 600000.0,
    "₹10+ LPA": 1000000.0,
    "₹15+ LPA": 1500000.0,
}


def _clear_all_filters() -> None:
    """Reset all job search filter controls."""
    st.session_state["filter_ft"] = False
    st.session_state["filter_pt"] = False
    st.session_state["filter_intern"] = False
    st.session_state["filter_contract"] = False
    st.session_state["filter_experience"] = "Any Experience"
    st.session_state["filter_location"] = "All Locations"
    st.session_state["filter_salary"] = "Any Salary"


def _sort_jobs(jobs: list, sort_by: str) -> list:
    if sort_by == "Newest First":
        return sorted(jobs, key=lambda j: j.posted_date or "", reverse=True)
    if sort_by == "Salary: High to Low":
        return sorted(
            jobs,
            key=lambda j: (j.salary_max or j.salary_min or -1.0),
            reverse=True,
        )
    return list(jobs)


def _render_saved_jobs_view(repo: SavedJobsRepository) -> None:
    """Render user's saved jobs and watchlist status management."""
    list_res = repo.list_saved_jobs()
    if not list_res.ok:
        render_error_state(
            "Unable to Load Saved Jobs",
            list_res.error_message or "SQLite read failed.",
        )
        return

    records = list_res.data or []
    if not records:
        render_empty_state(
            title="No Saved Jobs Yet",
            description="Click Save on any job listing to track it here across sessions.",
            icon="bookmark",
        )
        return

    for idx, rec in enumerate(records):
        with st.container(border=False, key=f"jl_card_saved_{idx}_{rec.id}"):
            c_left, c_status, c_upd, c_rem, c_apply = st.columns(
                [2.5, 1.3, 0.9, 0.8, 0.9],
                vertical_alignment="center",
            )
            with c_left:
                company = rec.company or "Not provided"
                loc = rec.location or "Not provided"
                st.markdown(
                    f'<h4 class="jl-job-title">{escape(rec.title)}</h4>'
                    f'<p class="jl-job-company">{escape(company)} · {escape(loc)} · Saved {escape(rec.saved_at[:10])}</p>'
                    f'<div style="margin-top:8px;">'
                    f'{chip_html(rec.user_status, variant="purple")}'
                    f'{chip_html(f"{rec.data_status.upper()} · {rec.provider}", variant="neutral")}'
                    f'</div>',
                    unsafe_allow_html=True,
                )
            with c_status:
                idx_default = (
                    WATCHLIST_STATUSES.index(rec.user_status)
                    if rec.user_status in WATCHLIST_STATUSES
                    else 0
                )
                chosen = st.selectbox(
                    "Status",
                    options=list(WATCHLIST_STATUSES),
                    index=idx_default,
                    key=f"saved_status_{idx}_{rec.id}",
                    label_visibility="collapsed",
                )
            with c_upd:
                if st.button("Update", key=f"saved_upd_{idx}_{rec.id}", use_container_width=True):
                    if repo.update_status(rec.provider, rec.job_id, chosen).ok:
                        st.rerun()
            with c_rem:
                if st.button("Remove", key=f"saved_rem_{idx}_{rec.id}", use_container_width=True):
                    if repo.remove_job(rec.provider, rec.job_id).ok:
                        st.rerun()
            with c_apply:
                if rec.job_url:
                    st.link_button("Apply", url=rec.job_url, type="primary", use_container_width=True)
                else:
                    st.button("No URL", disabled=True, key=f"saved_nourl_{idx}_{rec.id}", use_container_width=True)


def render() -> None:
    """Render the Job Search page."""
    setup_page_shell()

    render_page_title(
        title="Job Search",
        subtitle="Search real job opportunities from top platforms and apply filters to find the best match.",
    )

    db_path = load_configuration()["database_path"]
    repo = SavedJobsRepository(db_path)
    history_repo = SearchHistoryRepository(db_path)
    saved_keys = repo.get_saved_job_keys()
    saved_count = len(saved_keys)

    def _toggle_save(job_obj: object, currently_saved: bool) -> None:
        if currently_saved:
            res = repo.remove_job(
                getattr(job_obj, "source", ""),
                getattr(job_obj, "job_id", ""),
            )
        else:
            res = repo.save_job(job_obj)
        if res.ok:
            st.rerun()
        elif res.error_message:
            render_error_state("Library Error", res.error_message)

    selected_job = st.session_state.get("selected_job")
    if selected_job is not None:
        if st.button("← Back to Job Search", key="back_to_search_btn"):
            st.session_state["selected_job"] = None
            st.rerun()
        is_sel_saved = (selected_job.source, selected_job.job_id) in saved_keys
        render_job_details(
            selected_job,
            is_saved=is_sel_saved,
            on_toggle_save=_toggle_save,
        )
        return

    with st.form("job_search_bar_form"):
        s_query, s_loc, s_btn = st.columns([3.2, 1.5, 1.0], vertical_alignment="center")
        with s_query:
            query = st.text_input(
                "Search jobs",
                value=st.session_state.get("search_query", ""),
                placeholder="Search jobs (e.g., Software Engineer, Data Analyst...)",
                label_visibility="collapsed",
            )
        with s_loc:
            location = st.text_input(
                "Location",
                value=st.session_state.get("search_location", ""),
                placeholder="Location (e.g., Bengaluru, India)",
                label_visibility="collapsed",
            )
        with s_btn:
            submitted = st.form_submit_button(
                "Search",
                type="primary",
                use_container_width=True,
            )

    if submitted:
        cleaned_query = query.strip()
        cleaned_location = location.strip()
        st.session_state["search_query"] = cleaned_query
        st.session_state["search_location"] = cleaned_location
        st.session_state["selected_job"] = None
        st.session_state["job_search_view"] = "Search Results"
        _clear_all_filters()

        if not cleaned_query:
            st.session_state["last_search_attempt"] = None
            st.session_state["last_search_response"] = None
            render_error_state(
                title="Invalid Search Query",
                message="Please enter a job title or keyword before searching.",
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
            st.session_state["search_page"] = 1
            st.session_state["last_search_attempt"] = {
                "query": cleaned_query,
                "location": cleaned_location,
            }
            with st.spinner("Searching job platforms..."):
                resp = job_services.search_jobs(
                    query=cleaned_query,
                    location=cleaned_location,
                    page=1,
                    limit=20,
                )
                st.session_state["last_search_response"] = resp
                if resp.ok:
                    history_repo.record_search(
                        query=cleaned_query,
                        location=cleaned_location,
                        provider=resp.active_provider or "",
                        result_count=len(resp.jobs),
                        data_status=resp.data_status,
                    )

    view_choice = st.radio(
        "View",
        options=["Search Results", "Saved Jobs"],
        format_func=lambda opt: f"Saved Jobs ({saved_count})" if opt == "Saved Jobs" else opt,
        horizontal=True,
        label_visibility="collapsed",
        key="job_search_view_radio",
    )
    if view_choice == "Saved Jobs":
        _render_saved_jobs_view(repo)
        return

    stored_response: JobSearchResponse | None = st.session_state.get("last_search_response")
    jobs = stored_response.jobs if (stored_response and stored_response.ok) else []
    filter_options = get_available_filter_options(jobs)

    filter_col, results_col = st.columns([1.05, 2.75], gap="large")

    with filter_col:
        with st.container(border=False, key="jl_card_filters"):
            f_head, f_clear = st.columns([1.3, 1], vertical_alignment="center")
            with f_head:
                st.markdown(
                    f'<div class="jl-filters-heading">{lucide_svg("sliders", 18)} <span>Filters</span></div>',
                    unsafe_allow_html=True,
                )
            with f_clear:
                if st.button("Clear All", key="clear_all_filters_btn", use_container_width=True):
                    _clear_all_filters()
                    st.rerun()

            st.markdown('<p class="jl-filter-group-label">Job Type</p>', unsafe_allow_html=True)
            ft = st.checkbox("Full-time", key="filter_ft", disabled=not jobs)
            pt = st.checkbox("Part-time", key="filter_pt", disabled=not jobs)
            intern = st.checkbox("Internship", key="filter_intern", disabled=not jobs)
            contract = st.checkbox("Contract", key="filter_contract", disabled=not jobs)

            selected_types = [
                label
                for label, checked in (
                    ("full", ft),
                    ("part", pt),
                    ("intern", intern),
                    ("contract", contract),
                )
                if checked
            ]

            exp_val = st.selectbox(
                "Experience",
                options=list(EXPERIENCE_OPTIONS),
                key="filter_experience",
                disabled=not jobs,
            )

            loc_options = ["All Locations", *filter_options["locations"]]
            if st.session_state.get("filter_location") not in loc_options:
                st.session_state["filter_location"] = "All Locations"
            loc_val = st.selectbox(
                "Location",
                options=loc_options,
                key="filter_location",
                disabled=not jobs,
            )

            has_salaries = bool(filter_options["has_salaries"])
            sal_val = st.selectbox(
                "Salary (Annual)",
                options=list(_SALARY_THRESHOLDS.keys()),
                key="filter_salary",
                disabled=not (jobs and has_salaries),
                help=(
                    "Available when providers supply numeric salary ranges."
                    if not has_salaries
                    else None
                ),
            )

    with results_col:
        if stored_response is None:
            render_empty_state(
                title="Start Your Job Search",
                description="Enter a role, skill, or location above and click Search to fetch live listings.",
                icon="search",
            )
            return

        if not stored_response.ok:
            render_error_state(
                title="Job Search Unavailable",
                message=stored_response.error_message or "Unable to fetch job listings.",
                guidance="Verify JOOBLE_API_KEY in .env and try again.",
            )
            return

        criteria = JobFilterCriteria(
            location="" if loc_val == "All Locations" else loc_val,
            job_types=selected_types,
            experience=exp_val,
            min_salary=_SALARY_THRESHOLDS.get(sal_val),
        )
        filtered = apply_job_filters(jobs, criteria)

        top_count, top_sort = st.columns([2, 1.2], vertical_alignment="center")
        with top_count:
            st.markdown(
                f'<h2 class="jl-section-title jl-section-title-tight">Found {len(filtered)} Jobs</h2>',
                unsafe_allow_html=True,
            )
            if stored_response.active_provider:
                st.caption(
                    f"Source: {stored_response.active_provider} ({stored_response.data_status.upper()})"
                    + (
                        f" · Fetched {stored_response.fetched_at}"
                        if stored_response.fetched_at
                        else ""
                    )
                )
        with top_sort:
            sort_choice = st.selectbox(
                "Sort by",
                options=["Most Relevant", "Newest First", "Salary: High to Low"],
                key="sort_jobs_by",
                label_visibility="collapsed",
            )

        sorted_jobs = _sort_jobs(filtered, sort_choice)

        if not jobs:
            render_empty_state(
                title="No Matching Jobs Found",
                description="Try broader keywords or a different city/country.",
                icon="search",
            )
        elif not sorted_jobs:
            render_empty_state(
                title="No Jobs Match Selected Filters",
                description="Click Clear All in the Filters panel to view all fetched results.",
                icon="sliders",
            )
        else:
            for idx, job in enumerate(sorted_jobs):
                job_saved = (job.source, job.job_id) in saved_keys
                if render_saas_job_card(
                    job,
                    index=idx,
                    is_saved=job_saved,
                    on_toggle_save=_toggle_save,
                    key_prefix="search",
                ):
                    st.session_state["selected_job"] = job
                    st.rerun()

            current_page = int(st.session_state.get("search_page", 1) or 1)
            attempt = st.session_state.get("last_search_attempt") or {}
            can_paginate = bool(attempt.get("query"))
            total_avail = stored_response.total_count
            has_next = len(jobs) >= 20 and (
                total_avail is None or current_page * 20 < total_avail
            )
            if can_paginate and (current_page > 1 or has_next):
                p_prev, p_info, p_next = st.columns([1, 1.2, 1], vertical_alignment="center")
                with p_prev:
                    if st.button(
                        "← Previous Page",
                        key="search_prev_page_btn",
                        disabled=current_page <= 1,
                        use_container_width=True,
                    ):
                        new_page = max(1, current_page - 1)
                        st.session_state["search_page"] = new_page
                        with st.spinner("Loading previous results..."):
                            st.session_state["last_search_response"] = job_services.search_jobs(
                                query=str(attempt["query"]),
                                location=str(attempt.get("location", "")),
                                page=new_page,
                                limit=20,
                            )
                        st.rerun()
                with p_info:
                    st.markdown(
                        f'<p class="jl-upload-note">Page {current_page}</p>',
                        unsafe_allow_html=True,
                    )
                with p_next:
                    if st.button(
                        "Next Page →",
                        key="search_next_page_btn",
                        disabled=not has_next,
                        use_container_width=True,
                    ):
                        new_page = current_page + 1
                        st.session_state["search_page"] = new_page
                        with st.spinner("Loading next results..."):
                            st.session_state["last_search_response"] = job_services.search_jobs(
                                query=str(attempt["query"]),
                                location=str(attempt.get("location", "")),
                                page=new_page,
                                limit=20,
                            )
                        st.rerun()


if __name__ == "__main__":
    render()
