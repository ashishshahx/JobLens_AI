"""Jooble REST API provider adapter."""

from __future__ import annotations

from typing import Any

import requests

from src.providers.base import (
    BaseJobProvider,
    ProviderError,
    ProviderSearchResult,
    raise_for_http_status,
    sanitize_secret_text,
)
from src.providers.normalizer import normalize_jooble_job, utc_now_iso


class JoobleProvider(BaseJobProvider):
    """Adapter for the Jooble REST API (POST {base_url}/{api_key})."""

    name = "Jooble"

    def __init__(
        self,
        api_key: str,
        base_url: str = "https://in.jooble.org/api",
        timeout_seconds: float = 15.0,
        session: requests.Session | None = None,
    ) -> None:
        self._api_key = api_key.strip()
        self._base_url = base_url.strip().rstrip("/") or "https://in.jooble.org/api"
        self._timeout_seconds = timeout_seconds
        self._session = session or requests.Session()

    def is_configured(self) -> bool:
        """Return True when a Jooble API key is configured."""
        return bool(self._api_key)

    def search_jobs(
        self,
        query: str,
        location: str = "",
        page: int = 1,
        limit: int = 20,
    ) -> ProviderSearchResult:
        """Query Jooble and normalize the returned job items."""
        if not self.is_configured():
            raise ProviderError(
                self.name,
                "Jooble API key is not configured.",
                is_auth_error=True,
            )

        endpoint = f"{self._base_url}/{self._api_key}"
        payload: dict[str, Any] = {
            "keywords": query.strip(),
            "location": location.strip(),
            "page": max(1, page),
            "ResultOnPage": max(1, min(limit, 50)),
        }

        try:
            response = self._session.post(
                endpoint,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=self._timeout_seconds,
            )
        except requests.Timeout as exc:
            raise ProviderError(
                self.name,
                f"Jooble request timed out after {self._timeout_seconds:g}s.",
                is_timeout=True,
            ) from exc
        except requests.RequestException as exc:
            safe_msg = sanitize_secret_text(str(exc), secrets=(self._api_key,))
            raise ProviderError(
                self.name,
                f"Jooble network request failed: {safe_msg}",
            ) from exc

        raise_for_http_status(self.name, response.status_code)

        try:
            data = response.json()
        except ValueError as exc:
            raise ProviderError(
                self.name,
                "Jooble returned an invalid JSON response.",
            ) from exc

        if not isinstance(data, dict) or not isinstance(data.get("jobs"), list):
            raise ProviderError(
                self.name,
                "Jooble returned an unexpected response structure.",
            )

        fetched_at = utc_now_iso()
        jobs = [
            normalize_jooble_job(item, fetched_at=fetched_at)
            for item in data["jobs"]
            if isinstance(item, dict)
        ]
        total_count = data.get("totalCount")
        parsed_total = total_count if isinstance(total_count, int) else None

        return ProviderSearchResult(
            provider=self.name,
            jobs=jobs,
            total_count=parsed_total,
            fetched_at=fetched_at,
        )
