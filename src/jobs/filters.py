"""Deterministic job filtering based only on available job fields."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any, Sequence

from src.providers.normalizer import NormalizedJob


@dataclass(slots=True)
class JobFilterCriteria:
    """Filter values selected by the user."""

    keyword: str = ""
    location: str = ""
    company: str = "All"
    job_type: str = "All"
    posted_within: str = "All"
    min_salary: float | None = None


def _parse_iso_datetime(value: str) -> datetime | None:
    if not value or not value.strip():
        return None
    candidate = value.strip()
    if candidate.endswith("Z"):
        candidate = f"{candidate[:-1]}+00:00"
    try:
        parsed = datetime.fromisoformat(candidate)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed


def get_available_filter_options(jobs: Sequence[NormalizedJob]) -> dict[str, Any]:
    """Inspect jobs to expose only filters backed by actual data."""
    companies = sorted({j.company for j in jobs if j.company.strip()})
    job_types = sorted({j.job_type for j in jobs if j.job_type.strip()})
    has_dates = any(_parse_iso_datetime(j.posted_date) is not None for j in jobs)

    salary_values: list[float] = []
    for job in jobs:
        if job.salary_min is not None:
            salary_values.append(job.salary_min)
        if job.salary_max is not None:
            salary_values.append(job.salary_max)

    salary_bounds = (
        (min(salary_values), max(salary_values)) if salary_values else None
    )

    return {
        "companies": companies,
        "job_types": job_types,
        "has_dates": has_dates,
        "has_salaries": salary_bounds is not None,
        "salary_bounds": salary_bounds,
    }


def apply_job_filters(
    jobs: Sequence[NormalizedJob],
    criteria: JobFilterCriteria,
    *,
    now: datetime | None = None,
) -> list[NormalizedJob]:
    """Filter normalized jobs using only populated attributes."""
    kw = criteria.keyword.strip().lower()
    loc = criteria.location.strip().lower()
    company = criteria.company.strip()
    job_type = criteria.job_type.strip()
    posted_within = criteria.posted_within.strip()
    min_salary = criteria.min_salary

    current_time = now or datetime.now(timezone.utc)
    cutoff: datetime | None = None
    if posted_within == "Last 7 days":
        cutoff = current_time - timedelta(days=7)
    elif posted_within == "Last 30 days":
        cutoff = current_time - timedelta(days=30)

    filtered: list[NormalizedJob] = []
    for job in jobs:
        if kw:
            haystack = f"{job.title} {job.company} {job.description}".lower()
            if kw not in haystack:
                continue
        if loc and loc not in job.location.lower():
            continue
        if company and company != "All" and job.company != company:
            continue
        if job_type and job_type != "All" and job.job_type != job_type:
            continue
        if cutoff is not None:
            posted_dt = _parse_iso_datetime(job.posted_date)
            if posted_dt is None or posted_dt < cutoff:
                continue
        if min_salary is not None and min_salary > 0:
            upper = job.salary_max if job.salary_max is not None else job.salary_min
            if upper is None or upper < min_salary:
                continue
        filtered.append(job)

    return filtered
