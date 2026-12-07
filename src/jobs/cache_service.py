"""Policy-aware SQLite job cache service."""

from __future__ import annotations

import hashlib
import logging
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Mapping, Sequence

from src.database.connection import get_connection, initialize_database
from src.providers.normalizer import NormalizedJob, utc_now_iso

logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class ProviderCachePolicy:
    """Represents whether persistent SQLite caching is permitted for a provider."""

    permitted: bool
    reason: str


DEFAULT_PROVIDER_CACHE_POLICIES: dict[str, ProviderCachePolicy] = {
    "Jooble": ProviderCachePolicy(
        permitted=False,
        reason=(
            "Jooble public API terms do not explicitly authorize persistent SQLite "
            "storage of job listings; retention limits are unclear without a "
            "commercial agreement. Live search remains active without DB persistence."
        ),
    ),
    "Adzuna": ProviderCachePolicy(
        permitted=False,
        reason=(
            "Adzuna persistent caching is disabled until live terms and retention "
            "rules are verified for your account."
        ),
    ),
}


@dataclass(slots=True)
class CacheLookupResult:
    """Result returned when querying the SQLite job cache."""

    hit: bool
    is_fresh: bool = False
    data_status: str = "miss"
    jobs: list[NormalizedJob] | None = None
    fetched_at: str | None = None
    expires_at: str | None = None
    error_message: str | None = None


def build_search_key(query: str, location: str, provider: str) -> str:
    """Create a deterministic normalized cache key for a search query."""
    norm_query = " ".join(query.strip().lower().split())
    norm_location = " ".join(location.strip().lower().split())
    norm_provider = provider.strip().lower()
    raw = f"{norm_provider}|{norm_query}|{norm_location}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


class JobCacheService:
    """Manages SQLite job caching with TTL and provider policy enforcement."""

    def __init__(
        self,
        db_path: str | Path,
        ttl_minutes: int = 60,
        policy_overrides: Mapping[str, ProviderCachePolicy] | None = None,
    ) -> None:
        self._db_path = Path(db_path)
        self._ttl_minutes = max(1, ttl_minutes)
        self._policies = dict(DEFAULT_PROVIDER_CACHE_POLICIES)
        if policy_overrides:
            self._policies.update(policy_overrides)

    def is_caching_permitted(self, provider: str) -> tuple[bool, str]:
        """Check whether persistent caching is permitted for the given provider."""
        policy = self._policies.get(provider)
        if policy is None:
            return (
                False,
                f"No explicit caching permission configured for provider '{provider}'.",
            )
        return policy.permitted, policy.reason

    def get_cached_results(
        self,
        query: str,
        location: str,
        provider: str,
        *,
        now: datetime | None = None,
    ) -> CacheLookupResult:
        """Fetch cached jobs for a normalized query if permitted and present."""
        permitted, _ = self.is_caching_permitted(provider)
        if not permitted:
            return CacheLookupResult(hit=False, data_status="miss")

        search_key = build_search_key(query, location, provider)
        current_time = now or datetime.now(timezone.utc)

        try:
            initialize_database(self._db_path)
            with get_connection(self._db_path) as conn:
                query_row = conn.execute(
                    """
                    SELECT fetched_at, expires_at
                    FROM cache_queries
                    WHERE search_key = ?
                    """,
                    (search_key,),
                ).fetchone()
                if query_row is None:
                    return CacheLookupResult(hit=False, data_status="miss")

                expires_at_dt = datetime.fromisoformat(query_row["expires_at"])
                if expires_at_dt.tzinfo is None:
                    expires_at_dt = expires_at_dt.replace(tzinfo=timezone.utc)
                is_fresh = current_time < expires_at_dt
                status = "cached" if is_fresh else "stale"

                rows = conn.execute(
                    """
                    SELECT j.job_id, j.provider, j.title, j.company, j.location,
                           j.description, j.job_type, j.salary_min, j.salary_max,
                           j.posted_date, j.job_url, j.fetched_at
                    FROM cache_query_jobs cqj
                    JOIN jobs_cache j
                      ON j.provider = cqj.provider AND j.job_id = cqj.job_id
                    WHERE cqj.search_key = ?
                    ORDER BY cqj.position ASC
                    """,
                    (search_key,),
                ).fetchall()

                jobs = [
                    NormalizedJob(
                        job_id=row["job_id"],
                        title=row["title"],
                        company=row["company"],
                        location=row["location"],
                        description=row["description"],
                        job_type=row["job_type"],
                        salary_min=row["salary_min"],
                        salary_max=row["salary_max"],
                        posted_date=row["posted_date"],
                        source=row["provider"],
                        job_url=row["job_url"],
                        fetched_at=row["fetched_at"],
                        data_status=status,
                    )
                    for row in rows
                ]
                return CacheLookupResult(
                    hit=True,
                    is_fresh=is_fresh,
                    data_status=status,
                    jobs=jobs,
                    fetched_at=query_row["fetched_at"],
                    expires_at=query_row["expires_at"],
                )
        except (sqlite3.Error, ValueError) as exc:
            logger.warning("SQLite cache read failed: %s", exc)
            return CacheLookupResult(
                hit=False,
                data_status="miss",
                error_message="Local job cache is temporarily unavailable.",
            )

    def store_search_results(
        self,
        query: str,
        location: str,
        provider: str,
        jobs: Sequence[NormalizedJob],
        *,
        fetched_at: str | None = None,
    ) -> tuple[bool, str | None]:
        """Persist normalized jobs if provider terms permit caching."""
        permitted, reason = self.is_caching_permitted(provider)
        if not permitted:
            return False, reason

        search_key = build_search_key(query, location, provider)
        fetched_iso = fetched_at or utc_now_iso()
        fetched_dt = datetime.fromisoformat(fetched_iso)
        if fetched_dt.tzinfo is None:
            fetched_dt = fetched_dt.replace(tzinfo=timezone.utc)
        expires_iso = (
            fetched_dt + timedelta(minutes=self._ttl_minutes)
        ).isoformat()

        try:
            initialize_database(self._db_path)
            with get_connection(self._db_path) as conn:
                conn.execute(
                    """
                    INSERT INTO cache_queries (
                        search_key, query, location, provider,
                        fetched_at, expires_at, result_count
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(search_key) DO UPDATE SET
                        fetched_at = excluded.fetched_at,
                        expires_at = excluded.expires_at,
                        result_count = excluded.result_count
                    """,
                    (
                        search_key,
                        query.strip(),
                        location.strip(),
                        provider,
                        fetched_iso,
                        expires_iso,
                        len(jobs),
                    ),
                )
                conn.execute(
                    "DELETE FROM cache_query_jobs WHERE search_key = ?",
                    (search_key,),
                )

                seen_ids: set[str] = set()
                position = 0
                for job in jobs:
                    if job.job_id in seen_ids:
                        continue
                    seen_ids.add(job.job_id)
                    conn.execute(
                        """
                        INSERT INTO jobs_cache (
                            job_id, provider, title, company, location,
                            description, job_type, salary_min, salary_max,
                            posted_date, job_url, fetched_at
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        ON CONFLICT(provider, job_id) DO UPDATE SET
                            title = excluded.title,
                            company = excluded.company,
                            location = excluded.location,
                            description = excluded.description,
                            job_type = excluded.job_type,
                            salary_min = excluded.salary_min,
                            salary_max = excluded.salary_max,
                            posted_date = excluded.posted_date,
                            job_url = excluded.job_url,
                            fetched_at = excluded.fetched_at
                        """,
                        (
                            job.job_id,
                            provider,
                            job.title,
                            job.company,
                            job.location,
                            job.description,
                            job.job_type,
                            job.salary_min,
                            job.salary_max,
                            job.posted_date,
                            job.job_url,
                            job.fetched_at or fetched_iso,
                        ),
                    )
                    conn.execute(
                        """
                        INSERT INTO cache_query_jobs (
                            search_key, provider, job_id, position
                        )
                        VALUES (?, ?, ?, ?)
                        """,
                        (search_key, provider, job.job_id, position),
                    )
                    position += 1

                conn.commit()
            return True, None
        except sqlite3.Error as exc:
            logger.warning("SQLite cache write failed: %s", exc)
            return False, "Unable to persist results to local SQLite cache."
