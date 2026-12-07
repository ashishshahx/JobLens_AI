"""Normalized job model and provider-specific normalization helpers."""

from __future__ import annotations

import hashlib
import html
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any
from urllib.parse import urlparse

_HTML_TAG_RE = re.compile(r"<[^>]+>")
_WHITESPACE_RE = re.compile(r"\s+")


@dataclass(slots=True)
class NormalizedJob:
    """Provider-independent representation of a job listing."""

    job_id: str
    title: str
    company: str
    location: str
    description: str
    job_type: str
    salary_min: float | None
    salary_max: float | None
    posted_date: str
    source: str
    job_url: str
    fetched_at: str
    data_status: str = "live"


def utc_now_iso() -> str:
    """Return the current UTC timestamp in ISO-8601 format."""
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def clean_text(value: Any) -> str:
    """Strip HTML tags, unescape entities, and normalize whitespace."""
    if value is None:
        return ""
    text = html.unescape(str(value))
    text = _HTML_TAG_RE.sub(" ", text)
    return _WHITESPACE_RE.sub(" ", text).strip()


def validate_job_url(url: Any) -> str:
    """Return the exact URL if it uses http/https with a host, else empty string."""
    if not isinstance(url, str):
        return ""
    candidate = url.strip()
    if not candidate:
        return ""
    parsed = urlparse(candidate)
    if parsed.scheme.lower() in {"http", "https"} and parsed.netloc:
        return candidate
    return ""


def parse_optional_number(value: Any) -> float | None:
    """Convert a numeric salary field to float if valid, otherwise None."""
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        cleaned = value.strip()
        if not cleaned:
            return None
        try:
            return float(cleaned)
        except ValueError:
            return None
    return None


def resolve_job_id(
    provider_prefix: str,
    raw_id: Any,
    title: str,
    company: str,
    job_url: str,
) -> str:
    """Use provider ID when available; otherwise generate a deterministic hash."""
    if raw_id is not None and str(raw_id).strip():
        return f"{provider_prefix}:{str(raw_id).strip()}"
    digest_input = f"{provider_prefix}|{title}|{company}|{job_url}".encode("utf-8")
    digest = hashlib.sha256(digest_input).hexdigest()[:16]
    return f"{provider_prefix}:hash-{digest}"


def normalize_jooble_job(
    raw: dict[str, Any],
    fetched_at: str | None = None,
) -> NormalizedJob:
    """Normalize a single Jooble API job object into NormalizedJob."""
    title = clean_text(raw.get("title")) or "Untitled Role"
    company = clean_text(raw.get("company"))
    location = clean_text(raw.get("location"))
    description = clean_text(raw.get("snippet"))
    job_type = clean_text(raw.get("type"))
    posted_date = clean_text(raw.get("updated"))
    job_url = validate_job_url(raw.get("link"))
    job_id = resolve_job_id("jooble", raw.get("id"), title, company, job_url)

    # Jooble supplies salary as an unstructured string; do not fabricate min/max bounds.
    return NormalizedJob(
        job_id=job_id,
        title=title,
        company=company,
        location=location,
        description=description,
        job_type=job_type,
        salary_min=None,
        salary_max=None,
        posted_date=posted_date,
        source="Jooble",
        job_url=job_url,
        fetched_at=fetched_at or utc_now_iso(),
        data_status="live",
    )


def normalize_adzuna_job(
    raw: dict[str, Any],
    fetched_at: str | None = None,
) -> NormalizedJob:
    """Normalize a single Adzuna API job object into NormalizedJob."""
    title = clean_text(raw.get("title")) or "Untitled Role"
    company_obj = raw.get("company")
    company = (
        clean_text(company_obj.get("display_name"))
        if isinstance(company_obj, dict)
        else ""
    )
    location_obj = raw.get("location")
    location = (
        clean_text(location_obj.get("display_name"))
        if isinstance(location_obj, dict)
        else ""
    )
    description = clean_text(raw.get("description"))

    contract_time = clean_text(raw.get("contract_time"))
    contract_type = clean_text(raw.get("contract_type"))
    job_type = " / ".join(part for part in (contract_time, contract_type) if part)

    salary_min = parse_optional_number(raw.get("salary_min"))
    salary_max = parse_optional_number(raw.get("salary_max"))
    posted_date = clean_text(raw.get("created"))
    job_url = validate_job_url(raw.get("redirect_url"))
    job_id = resolve_job_id("adzuna", raw.get("id"), title, company, job_url)

    return NormalizedJob(
        job_id=job_id,
        title=title,
        company=company,
        location=location,
        description=description,
        job_type=job_type,
        salary_min=salary_min,
        salary_max=salary_max,
        posted_date=posted_date,
        source="Adzuna",
        job_url=job_url,
        fetched_at=fetched_at or utc_now_iso(),
        data_status="live",
    )
