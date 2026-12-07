"""Common provider interface, error types, and credential redaction utilities."""

from __future__ import annotations

import re
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Iterable

from src.providers.normalizer import NormalizedJob

_JOOBLE_KEY_URL_RE = re.compile(r"(jooble\.org/api/)([^/\s?]+)", re.IGNORECASE)
_QUERY_SECRET_RE = re.compile(
    r"([?&](?:app_id|app_key|api_key|key)=)([^&\s]+)", re.IGNORECASE
)


def sanitize_secret_text(text: str, secrets: Iterable[str] = ()) -> str:
    """Redact API keys and credential query/path segments from error or log text."""
    sanitized = text
    for secret in secrets:
        if secret and secret.strip():
            sanitized = sanitized.replace(secret.strip(), "[REDACTED]")
    sanitized = _JOOBLE_KEY_URL_RE.sub(r"\1[REDACTED]", sanitized)
    sanitized = _QUERY_SECRET_RE.sub(r"\1[REDACTED]", sanitized)
    return sanitized


class ProviderError(Exception):
    """Sanitized exception raised when an external job provider call fails."""

    def __init__(
        self,
        provider: str,
        message: str,
        *,
        status_code: int | None = None,
        is_timeout: bool = False,
        is_rate_limit: bool = False,
        is_auth_error: bool = False,
    ) -> None:
        super().__init__(message)
        self.provider = provider
        self.message = message
        self.status_code = status_code
        self.is_timeout = is_timeout
        self.is_rate_limit = is_rate_limit
        self.is_auth_error = is_auth_error


@dataclass(slots=True)
class ProviderSearchResult:
    """Structured response returned by a single provider adapter."""

    provider: str
    jobs: list[NormalizedJob]
    total_count: int | None
    fetched_at: str


class BaseJobProvider(ABC):
    """Abstract base class for external job search provider adapters."""

    name: str

    @abstractmethod
    def is_configured(self) -> bool:
        """Return True if required credentials are present."""

    @abstractmethod
    def search_jobs(
        self,
        query: str,
        location: str = "",
        page: int = 1,
        limit: int = 20,
    ) -> ProviderSearchResult:
        """Fetch and normalize job listings from the provider."""


def raise_for_http_status(
    provider: str,
    status_code: int,
) -> None:
    """Translate non-2xx HTTP status codes into sanitized ProviderError."""
    if 200 <= status_code < 300:
        return
    if status_code in (401, 403):
        raise ProviderError(
            provider,
            f"{provider} rejected authentication credentials (HTTP {status_code}).",
            status_code=status_code,
            is_auth_error=True,
        )
    if status_code == 429:
        raise ProviderError(
            provider,
            f"{provider} rate limit exceeded (HTTP 429). Please wait before retrying.",
            status_code=status_code,
            is_rate_limit=True,
        )
    raise ProviderError(
        provider,
        f"{provider} returned HTTP {status_code}.",
        status_code=status_code,
    )
