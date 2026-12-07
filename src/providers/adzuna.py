"""Adzuna REST API provider adapter."""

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
from src.providers.normalizer import normalize_adzuna_job, utc_now_iso


class AdzunaProvider(BaseJobProvider):
    """Adapter for the Adzuna Job Search API."""

    name = "Adzuna"

    def __init__(
        self,
        app_id: str,
        app_key: str,
        country: str = "in",
        base_url: str = "https://api.adzuna.com/v1/api",
        timeout_seconds: float = 15.0,
        session: requests.Session | None = None,
    ) -> None:
        self._app_id = app_id.strip()
        self._app_key = app_key.strip()
        self._country = country.strip().lower() or "in"
        self._base_url = base_url.strip().rstrip("/")
        self._timeout_seconds = timeout_seconds
        self._session = session or requests.Session()

    def is_configured(self) -> bool:
        """Return True when both Adzuna app_id and app_key are configured."""
        return bool(self._app_id and self._app_key)

    def search_jobs(
        self,
        query: str,
        location: str = "",
        page: int = 1,
        limit: int = 20,
    ) -> ProviderSearchResult:
        """Query Adzuna for the configured country and normalize results."""
        if not self.is_configured():
            raise ProviderError(
                self.name,
                "Adzuna credentials (app_id / app_key) are not configured.",
                is_auth_error=True,
            )

        safe_page = max(1, page)
        endpoint = f"{self._base_url}/jobs/{self._country}/search/{safe_page}"
        params: dict[str, Any] = {
            "app_id": self._app_id,
            "app_key": self._app_key,
            "what": query.strip(),
            "results_per_page": max(1, min(limit, 50)),
        }
        if location.strip():
            params["where"] = location.strip()

        try:
            response = self._session.get(
                endpoint,
                params=params,
                headers={"Accept": "application/json"},
                timeout=self._timeout_seconds,
            )
        except requests.Timeout as exc:
            raise ProviderError(
                self.name,
                f"Adzuna request timed out after {self._timeout_seconds:g}s.",
                is_timeout=True,
            ) from exc
        except requests.RequestException as exc:
            safe_msg = sanitize_secret_text(
                str(exc), secrets=(self._app_id, self._app_key)
            )
            raise ProviderError(
                self.name,
                f"Adzuna network request failed: {safe_msg}",
            ) from exc

        raise_for_http_status(self.name, response.status_code)

        try:
            data = response.json()
        except ValueError as exc:
            raise ProviderError(
                self.name,
                "Adzuna returned an invalid JSON response.",
            ) from exc

        if not isinstance(data, dict) or not isinstance(data.get("results"), list):
            raise ProviderError(
                self.name,
                "Adzuna returned an unexpected response structure.",
            )

        fetched_at = utc_now_iso()
        jobs = [
            normalize_adzuna_job(item, fetched_at=fetched_at)
            for item in data["results"]
            if isinstance(item, dict)
        ]
        total_count = data.get("count")
        parsed_total = total_count if isinstance(total_count, int) else None

        return ProviderSearchResult(
            provider=self.name,
            jobs=jobs,
            total_count=parsed_total,
            fetched_at=fetched_at,
        )
