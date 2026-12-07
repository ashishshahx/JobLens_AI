"""Parameterized SQLite repository for user-saved jobs and watchlist status."""

from __future__ import annotations

import logging
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Generic, TypeVar

from src.database.connection import get_connection, initialize_database
from src.providers.normalizer import NormalizedJob, utc_now_iso, validate_job_url

logger = logging.getLogger(__name__)

WATCHLIST_STATUSES: tuple[str, ...] = ("Mark for Watch", "Watching", "Watched")
T = TypeVar("T")


@dataclass(slots=True)
class SavedJobRecord:
    """Minimal persisted snapshot of a user-saved job."""

    id: int
    job_id: str
    provider: str
    title: str
    company: str
    location: str
    job_type: str
    posted_date: str
    job_url: str
    data_status: str
    user_status: str
    saved_at: str
    updated_at: str


@dataclass(slots=True)
class RepositoryResult(Generic[T]):
    """Structured repository response so database errors never crash the UI."""

    ok: bool
    data: T | None = None
    error_message: str | None = None
    already_exists: bool = False


class SavedJobsRepository:
    """SQLite persistence for user-saved jobs and watchlist tracking."""

    def __init__(self, db_path: str | Path) -> None:
        self._db_path = Path(db_path)

    def save_job(
        self,
        job: NormalizedJob,
        user_status: str = "Mark for Watch",
    ) -> RepositoryResult[bool]:
        """Persist a minimal job snapshot if not already saved."""
        if user_status not in WATCHLIST_STATUSES:
            return RepositoryResult(
                ok=False,
                error_message=f"Invalid watchlist status '{user_status}'.",
            )

        now_iso = utc_now_iso()
        is_demo = (job.data_status or "").strip().lower() == "demo"
        safe_url = "" if is_demo else validate_job_url(job.job_url)
        status_tag = "demo" if is_demo else (job.data_status or "live").lower()

        try:
            initialize_database(self._db_path)
            with get_connection(self._db_path) as conn:
                cursor = conn.execute(
                    """
                    INSERT INTO saved_jobs (
                        job_id, provider, title, company, location,
                        job_type, posted_date, job_url, data_status,
                        user_status, saved_at, updated_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(provider, job_id) DO NOTHING
                    """,
                    (
                        job.job_id,
                        job.source,
                        job.title or "Untitled Role",
                        job.company or "",
                        job.location or "",
                        job.job_type or "",
                        job.posted_date or "",
                        safe_url,
                        status_tag,
                        user_status,
                        now_iso,
                        now_iso,
                    ),
                )
                inserted = cursor.rowcount > 0
                return RepositoryResult(
                    ok=True,
                    data=inserted,
                    already_exists=not inserted,
                )
        except sqlite3.Error as exc:
            logger.warning("Failed to save job to SQLite: %s", exc)
            return RepositoryResult(
                ok=False,
                error_message="Unable to save job to the local SQLite library.",
            )

    def remove_job(self, provider: str, job_id: str) -> RepositoryResult[bool]:
        """Remove a saved job by provider and job_id."""
        try:
            initialize_database(self._db_path)
            with get_connection(self._db_path) as conn:
                cursor = conn.execute(
                    """
                    DELETE FROM saved_jobs
                    WHERE provider = ? AND job_id = ?
                    """,
                    (provider, job_id),
                )
                return RepositoryResult(ok=True, data=cursor.rowcount > 0)
        except sqlite3.Error as exc:
            logger.warning("Failed to remove saved job: %s", exc)
            return RepositoryResult(
                ok=False,
                error_message="Unable to remove job from the local SQLite library.",
            )

    def update_status(
        self,
        provider: str,
        job_id: str,
        new_status: str,
    ) -> RepositoryResult[bool]:
        """Update the user-managed watchlist status for a saved job."""
        if new_status not in WATCHLIST_STATUSES:
            return RepositoryResult(
                ok=False,
                error_message=f"Invalid watchlist status '{new_status}'.",
            )

        now_iso = utc_now_iso()
        try:
            initialize_database(self._db_path)
            with get_connection(self._db_path) as conn:
                cursor = conn.execute(
                    """
                    UPDATE saved_jobs
                    SET user_status = ?, updated_at = ?
                    WHERE provider = ? AND job_id = ?
                    """,
                    (new_status, now_iso, provider, job_id),
                )
                return RepositoryResult(ok=True, data=cursor.rowcount > 0)
        except sqlite3.Error as exc:
            logger.warning("Failed to update watchlist status: %s", exc)
            return RepositoryResult(
                ok=False,
                error_message="Unable to update watchlist status in SQLite.",
            )

    def list_saved_jobs(
        self,
        status_filter: str = "All",
    ) -> RepositoryResult[list[SavedJobRecord]]:
        """List saved jobs ordered by most recently saved."""
        try:
            initialize_database(self._db_path)
            with get_connection(self._db_path) as conn:
                if status_filter and status_filter not in ("All", "All Saved Jobs"):
                    rows = conn.execute(
                        """
                        SELECT id, job_id, provider, title, company, location,
                               job_type, posted_date, job_url, data_status,
                               user_status, saved_at, updated_at
                        FROM saved_jobs
                        WHERE user_status = ?
                        ORDER BY saved_at DESC, id DESC
                        """,
                        (status_filter,),
                    ).fetchall()
                else:
                    rows = conn.execute(
                        """
                        SELECT id, job_id, provider, title, company, location,
                               job_type, posted_date, job_url, data_status,
                               user_status, saved_at, updated_at
                        FROM saved_jobs
                        ORDER BY saved_at DESC, id DESC
                        """
                    ).fetchall()

                records = [
                    SavedJobRecord(
                        id=row["id"],
                        job_id=row["job_id"],
                        provider=row["provider"],
                        title=row["title"],
                        company=row["company"],
                        location=row["location"],
                        job_type=row["job_type"],
                        posted_date=row["posted_date"],
                        job_url=row["job_url"],
                        data_status=row["data_status"],
                        user_status=row["user_status"],
                        saved_at=row["saved_at"],
                        updated_at=row["updated_at"],
                    )
                    for row in rows
                ]
                return RepositoryResult(ok=True, data=records)
        except sqlite3.Error as exc:
            logger.warning("Failed to list saved jobs: %s", exc)
            return RepositoryResult(
                ok=False,
                data=[],
                error_message="Unable to load saved jobs from SQLite.",
            )

    def get_saved_job_keys(self) -> set[tuple[str, str]]:
        """Return the set of (provider, job_id) pairs currently saved."""
        res = self.list_saved_jobs()
        if not res.ok or not res.data:
            return set()
        return {(item.provider, item.job_id) for item in res.data}

    def count_saved_jobs(self) -> int:
        """Return the number of saved jobs without crashing on DB errors."""
        try:
            initialize_database(self._db_path)
            with get_connection(self._db_path) as conn:
                row = conn.execute("SELECT COUNT(*) FROM saved_jobs").fetchone()
                return int(row[0]) if row else 0
        except sqlite3.Error as exc:
            logger.warning("Failed to count saved jobs: %s", exc)
            return 0

    def clear_all_saved_jobs(self) -> RepositoryResult[int]:
        """Delete all saved jobs from the local SQLite library."""
        try:
            initialize_database(self._db_path)
            with get_connection(self._db_path) as conn:
                cursor = conn.execute("DELETE FROM saved_jobs")
                return RepositoryResult(ok=True, data=cursor.rowcount)
        except sqlite3.Error as exc:
            logger.warning("Failed to clear saved jobs: %s", exc)
            return RepositoryResult(
                ok=False,
                error_message="Unable to clear saved jobs from SQLite.",
            )
