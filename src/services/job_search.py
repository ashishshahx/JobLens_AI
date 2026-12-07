"""Job search orchestration service with provider priority and policy-aware cache."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Sequence

from src.config.settings import load_configuration, load_provider_credentials
from src.jobs.cache_service import JobCacheService
from src.providers import (
    AdzunaProvider,
    BaseJobProvider,
    JoobleProvider,
    NormalizedJob,
    ProviderError,
)

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class JobSearchResponse:
    """Structured outcome from executing a job search."""

    ok: bool
    jobs: list[NormalizedJob] = field(default_factory=list)
    active_provider: str | None = None
    attempted_providers: list[str] = field(default_factory=list)
    fallback_used: bool = False
    fallback_reason: str | None = None
    error_message: str | None = None
    fetched_at: str | None = None
    total_count: int | None = None
    data_status: str = "unavailable"
    cache_persisted: bool = False
    cache_notice: str | None = None


def build_configured_providers() -> list[BaseJobProvider]:
    """Instantiate configured providers in priority order (Jooble -> Adzuna)."""
    config = load_configuration()
    creds = load_provider_credentials()
    try:
        timeout = float(config.get("request_timeout_seconds", "15"))
    except ValueError:
        timeout = 15.0

    candidates: list[BaseJobProvider] = [
        JoobleProvider(
            api_key=creds["jooble_api_key"],
            base_url=creds["jooble_api_base_url"],
            timeout_seconds=timeout,
        ),
        AdzunaProvider(
            app_id=creds["adzuna_app_id"],
            app_key=creds["adzuna_app_key"],
            country=creds["adzuna_country"],
            timeout_seconds=timeout,
        ),
    ]
    return [provider for provider in candidates if provider.is_configured()]


def _deduplicate_jobs(jobs: Sequence[NormalizedJob]) -> list[NormalizedJob]:
    """Preserve order while removing duplicate job listings by provider/id or signature."""
    seen_ids: set[tuple[str, str]] = set()
    seen_sigs: set[tuple[str, str, str]] = set()
    unique: list[NormalizedJob] = []
    for job in jobs:
        id_key = (job.source.strip().lower(), job.job_id.strip())
        sig_key = (
            job.title.strip().lower(),
            job.company.strip().lower(),
            job.job_url.strip(),
        )
        if id_key[1] and id_key in seen_ids:
            continue
        if sig_key[2] and sig_key in seen_sigs:
            continue
        if id_key[1]:
            seen_ids.add(id_key)
        if sig_key[2]:
            seen_sigs.add(sig_key)
        unique.append(job)
    return unique


def _default_cache_service() -> JobCacheService:
    config = load_configuration()
    try:
        ttl = int(config.get("cache_ttl_minutes", "60"))
    except ValueError:
        ttl = 60
    return JobCacheService(
        db_path=config.get("database_path", "data/job_lens.db"),
        ttl_minutes=ttl,
    )


def search_jobs(
    query: str,
    location: str = "",
    *,
    providers: Sequence[BaseJobProvider] | None = None,
    cache_service: JobCacheService | None = None,
    use_cache: bool = True,
    page: int = 1,
    limit: int = 20,
) -> JobSearchResponse:
    """Execute a job search using permitted SQLite cache and configured live providers."""
    cleaned_query = query.strip()
    cleaned_location = location.strip()

    if not cleaned_query:
        return JobSearchResponse(
            ok=False,
            error_message="Search query must not be empty.",
            data_status="unavailable",
        )

    active_providers = (
        [p for p in providers if p.is_configured()]
        if providers is not None
        else build_configured_providers()
    )

    if not active_providers:
        return JobSearchResponse(
            ok=False,
            error_message=(
                "No job provider credentials are configured. Copy .env.example to .env "
                "and configure JOOBLE_API_KEY locally."
            ),
            data_status="unavailable",
        )

    cache = cache_service or _default_cache_service()
    stale_candidates: list[tuple[str, list[NormalizedJob], str | None]] = []

    if use_cache:
        for provider in active_providers:
            lookup = cache.get_cached_results(
                cleaned_query, cleaned_location, provider.name
            )
            if lookup.hit and lookup.is_fresh and lookup.jobs is not None:
                return JobSearchResponse(
                    ok=True,
                    jobs=lookup.jobs,
                    active_provider=provider.name,
                    attempted_providers=[provider.name],
                    fetched_at=lookup.fetched_at,
                    total_count=len(lookup.jobs),
                    data_status="cached",
                    cache_persisted=True,
                    cache_notice=f"Served from local SQLite cache (expires {lookup.expires_at}).",
                )
            if lookup.hit and not lookup.is_fresh and lookup.jobs is not None:
                stale_candidates.append(
                    (provider.name, lookup.jobs, lookup.fetched_at)
                )

    attempted: list[str] = []
    errors: list[str] = []

    for index, provider in enumerate(active_providers):
        attempted.append(provider.name)
        try:
            result = provider.search_jobs(
                query=cleaned_query,
                location=cleaned_location,
                page=page,
                limit=limit,
            )
            deduped_jobs = _deduplicate_jobs(result.jobs)
            logger.info(
                "Job search completed via %s: %d results",
                provider.name,
                len(deduped_jobs),
            )
            persisted, policy_note = cache.store_search_results(
                cleaned_query,
                cleaned_location,
                provider.name,
                deduped_jobs,
                fetched_at=result.fetched_at,
            )
            fallback_used = index > 0
            return JobSearchResponse(
                ok=True,
                jobs=deduped_jobs,
                active_provider=provider.name,
                attempted_providers=attempted,
                fallback_used=fallback_used,
                fallback_reason="; ".join(errors) if fallback_used and errors else None,
                fetched_at=result.fetched_at,
                total_count=result.total_count,
                data_status="live",
                cache_persisted=persisted,
                cache_notice=policy_note,
            )
        except ProviderError as exc:
            logger.warning("Provider %s failed: %s", provider.name, exc.message)
            errors.append(exc.message)

    if stale_candidates:
        provider_name, stale_jobs, stale_fetched_at = stale_candidates[0]
        return JobSearchResponse(
            ok=True,
            jobs=stale_jobs,
            active_provider=provider_name,
            attempted_providers=attempted,
            fallback_used=True,
            fallback_reason="; ".join(errors),
            fetched_at=stale_fetched_at,
            total_count=len(stale_jobs),
            data_status="stale",
            cache_persisted=True,
            cache_notice="Live provider failed; showing expired cached results.",
        )

    return JobSearchResponse(
        ok=False,
        attempted_providers=attempted,
        error_message=" ".join(errors),
        data_status="unavailable",
    )
