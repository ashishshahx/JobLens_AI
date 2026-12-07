"""Explicit Demo Mode dataset loader (never mixes with live/cached vacancies)."""

from __future__ import annotations

import json
from pathlib import Path

from src.config.settings import PROJECT_ROOT
from src.providers.normalizer import NormalizedJob, utc_now_iso

DEMO_DATA_PATH = PROJECT_ROOT / "data" / "demo_jobs.json"


def load_demo_jobs(
    query: str = "",
    location: str = "",
    *,
    dataset_path: Path | None = None,
) -> list[NormalizedJob]:
    """Load illustrative fictional demo jobs, optionally filtered by query/location.

    Demo listings always enforce ``data_status='demo'`` and ``job_url=''`` so
    Apply Now cannot open fake external URLs.
    """
    path = dataset_path or DEMO_DATA_PATH
    if not path.is_file():
        return []

    raw_items = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw_items, list):
        return []

    now_iso = utc_now_iso()
    cleaned_query = query.strip().lower()
    cleaned_location = location.strip().lower()

    results: list[NormalizedJob] = []
    for idx, item in enumerate(raw_items):
        if not isinstance(item, dict):
            continue
        job = NormalizedJob(
            job_id=str(item.get("job_id") or f"demo:{idx + 1}"),
            title=str(item.get("title") or "Sample Role"),
            company=str(item.get("company") or ""),
            location=str(item.get("location") or ""),
            description=str(item.get("description") or ""),
            job_type=str(item.get("job_type") or ""),
            salary_min=(
                float(item["salary_min"])
                if isinstance(item.get("salary_min"), (int, float))
                else None
            ),
            salary_max=(
                float(item["salary_max"])
                if isinstance(item.get("salary_max"), (int, float))
                else None
            ),
            posted_date=str(item.get("posted_date") or ""),
            source="Demo Dataset",
            job_url="",
            fetched_at=str(item.get("fetched_at") or now_iso),
            data_status="demo",
        )
        if cleaned_query:
            haystack = f"{job.title} {job.company} {job.description}".lower()
            if cleaned_query not in haystack:
                continue
        if cleaned_location and cleaned_location not in job.location.lower():
            continue
        results.append(job)

    return results
