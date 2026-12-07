"""Job search orchestration service with provider priority and fallback."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Sequence

from src.config.settings import load_configuration, load_provider_credentials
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
    """Structured outcome from executing a live job search."""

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


def search_jobs(
    query: str,
    location: str = "",
    *,
    providers: Sequence[BaseJobProvider] | None = None,
    page: int = 1,
    limit: int = 20,
) -> JobSearchResponse:
    """Execute a live job search using Jooble primary and Adzuna fallback."""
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
                "and configure JOOBLE_API_KEY (or ADZUNA_APP_ID and ADZUNA_APP_KEY) locally."
            ),
            data_status="unavailable",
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
            logger.info(
                "Job search completed via %s: %d results",
                provider.name,
                len(result.jobs),
            )
            fallback_used = index > 0
            return JobSearchResponse(
                ok=True,
                jobs=result.jobs,
                active_provider=provider.name,
                attempted_providers=attempted,
                fallback_used=fallback_used,
                fallback_reason="; ".join(errors) if fallback_used and errors else None,
                fetched_at=result.fetched_at,
                total_count=result.total_count,
                data_status="live",
            )
        except ProviderError as exc:
            logger.warning("Provider %s failed: %s", provider.name, exc.message)
            errors.append(exc.message)

    return JobSearchResponse(
        ok=False,
        attempted_providers=attempted,
        error_message=" ".join(errors),
        data_status="unavailable",
    )
