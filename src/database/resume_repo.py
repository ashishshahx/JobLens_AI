"""Parameterized SQLite repositories for analyzed resume profiles and search history."""

from __future__ import annotations

import hashlib
import json
import logging
import sqlite3
from pathlib import Path

from src.database.connection import get_connection, initialize_database
from src.database.saved_jobs_repo import RepositoryResult
from src.providers.normalizer import utc_now_iso
from src.resume.profile import ResumeProfile

logger = logging.getLogger(__name__)


def _compute_profile_hash(profile: ResumeProfile) -> str:
    payload = f"{profile.filename}|{profile.file_size_bytes}|{profile.extracted_text}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


class ResumeProfileRepository:
    """SQLite persistence for structured resume analysis results and extracted skills."""

    def __init__(self, db_path: str | Path) -> None:
        self._db_path = Path(db_path)

    def save_profile(self, profile: ResumeProfile) -> RepositoryResult[int]:
        """Persist or deduplicate an analyzed resume profile and its normalized skills."""
        if not profile.is_valid:
            return RepositoryResult(
                ok=False,
                error_message="Cannot persist an invalid or unparsed resume profile.",
            )

        content_hash = _compute_profile_hash(profile)
        now_iso = utc_now_iso()
        skills_list = sorted({s.strip() for s in profile.skills if s and s.strip()})
        skills_json = json.dumps(skills_list)
        work_json = json.dumps(list(profile.work_experience))
        edu_json = json.dumps(list(profile.education))

        try:
            initialize_database(self._db_path)
            with get_connection(self._db_path) as conn:
                existing = conn.execute(
                    "SELECT id FROM resume_profiles WHERE content_hash = ?",
                    (content_hash,),
                ).fetchone()
                already_exists = existing is not None

                conn.execute(
                    """
                    INSERT INTO resume_profiles (
                        content_hash, filename, file_type, file_size_bytes,
                        page_count, char_count, candidate_name, candidate_email,
                        target_role, experience_summary, professional_summary,
                        work_experience_json, education_json, skills_json,
                        created_at, updated_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(content_hash) DO UPDATE SET
                        filename = excluded.filename,
                        file_type = excluded.file_type,
                        file_size_bytes = excluded.file_size_bytes,
                        page_count = excluded.page_count,
                        char_count = excluded.char_count,
                        candidate_name = excluded.candidate_name,
                        candidate_email = excluded.candidate_email,
                        target_role = excluded.target_role,
                        experience_summary = excluded.experience_summary,
                        professional_summary = excluded.professional_summary,
                        work_experience_json = excluded.work_experience_json,
                        education_json = excluded.education_json,
                        skills_json = excluded.skills_json,
                        updated_at = excluded.updated_at
                    """,
                    (
                        content_hash,
                        profile.filename,
                        profile.file_type,
                        int(profile.file_size_bytes),
                        int(profile.page_count),
                        int(profile.char_count),
                        profile.candidate_name,
                        profile.candidate_email,
                        profile.target_role,
                        profile.experience_summary,
                        profile.professional_summary,
                        work_json,
                        edu_json,
                        skills_json,
                        now_iso,
                        now_iso,
                    ),
                )

                row = conn.execute(
                    "SELECT id FROM resume_profiles WHERE content_hash = ?",
                    (content_hash,),
                ).fetchone()
                if row is None:
                    return RepositoryResult(ok=False, error_message="Profile insert verification failed.")

                profile_id = int(row["id"])
                conn.execute(
                    "DELETE FROM resume_skills WHERE profile_id = ?",
                    (profile_id,),
                )
                if skills_list:
                    conn.executemany(
                        "INSERT INTO resume_skills (profile_id, skill_name) VALUES (?, ?)",
                        [(profile_id, skill) for skill in skills_list],
                    )

                logger.info(
                    "Persisted analyzed resume profile id=%s status=%s skills=%d",
                    profile_id,
                    profile.parse_status,
                    len(skills_list),
                )
                return RepositoryResult(
                    ok=True,
                    data=profile_id,
                    already_exists=already_exists,
                )
        except sqlite3.Error as exc:
            logger.warning("Failed to save resume profile to SQLite: %s", exc)
            return RepositoryResult(
                ok=False,
                error_message="Unable to persist analyzed resume profile to SQLite.",
            )

    def get_latest_profile(self) -> RepositoryResult[ResumeProfile | None]:
        """Load the most recently analyzed resume profile and its extracted skills."""
        try:
            initialize_database(self._db_path)
            with get_connection(self._db_path) as conn:
                row = conn.execute(
                    """
                    SELECT id, filename, file_type, file_size_bytes,
                           page_count, char_count, candidate_name, candidate_email,
                           target_role, experience_summary, professional_summary,
                           work_experience_json, education_json, skills_json,
                           created_at
                    FROM resume_profiles
                    ORDER BY updated_at DESC, id DESC
                    LIMIT 1
                    """
                ).fetchone()
                if row is None:
                    return RepositoryResult(ok=True, data=None)

                skill_rows = conn.execute(
                    """
                    SELECT skill_name FROM resume_skills
                    WHERE profile_id = ?
                    ORDER BY skill_name ASC
                    """,
                    (row["id"],),
                ).fetchall()
                skills = (
                    [str(r["skill_name"]) for r in skill_rows]
                    if skill_rows
                    else list(json.loads(row["skills_json"] or "[]"))
                )

                profile = ResumeProfile(
                    filename=str(row["filename"]),
                    file_type=str(row["file_type"]),
                    file_size_bytes=int(row["file_size_bytes"]),
                    extracted_text="",
                    skills=skills,
                    parse_status="success",
                    page_count=int(row["page_count"]),
                    char_count=int(row["char_count"]),
                    created_at=str(row["created_at"]),
                    candidate_name=str(row["candidate_name"]),
                    candidate_email=str(row["candidate_email"]),
                    target_role=str(row["target_role"]),
                    experience_summary=str(row["experience_summary"]),
                    professional_summary=str(row["professional_summary"]),
                    work_experience=list(json.loads(row["work_experience_json"] or "[]")),
                    education=list(json.loads(row["education_json"] or "[]")),
                )
                return RepositoryResult(ok=True, data=profile)
        except (sqlite3.Error, json.JSONDecodeError, ValueError) as exc:
            logger.warning("Failed to load resume profile from SQLite: %s", exc)
            return RepositoryResult(
                ok=False,
                data=None,
                error_message="Unable to load stored resume profile from SQLite.",
            )

    def count_profiles(self) -> int:
        """Return total persisted resume profiles without raising on DB errors."""
        try:
            initialize_database(self._db_path)
            with get_connection(self._db_path) as conn:
                row = conn.execute("SELECT COUNT(*) FROM resume_profiles").fetchone()
                return int(row[0]) if row else 0
        except sqlite3.Error as exc:
            logger.warning("Failed to count resume profiles: %s", exc)
            return 0

    def clear_profiles(self) -> RepositoryResult[int]:
        """Remove persisted analyzed resume profiles and cascaded skills."""
        try:
            initialize_database(self._db_path)
            with get_connection(self._db_path) as conn:
                cursor = conn.execute("DELETE FROM resume_profiles")
                return RepositoryResult(ok=True, data=cursor.rowcount)
        except sqlite3.Error as exc:
            logger.warning("Failed to clear resume profiles: %s", exc)
            return RepositoryResult(
                ok=False,
                error_message="Unable to clear stored resume profiles from SQLite.",
            )


class SearchHistoryRepository:
    """SQLite persistence for recent manual job search queries (non-PII)."""

    def __init__(self, db_path: str | Path) -> None:
        self._db_path = Path(db_path)

    def record_search(
        self,
        *,
        query: str,
        location: str,
        provider: str,
        result_count: int,
        data_status: str,
    ) -> RepositoryResult[bool]:
        """Insert a search history record and prune older rows beyond 25 entries."""
        cleaned_query = (query or "").strip()
        if not cleaned_query:
            return RepositoryResult(ok=False, error_message="Empty search query cannot be recorded.")
        now_iso = utc_now_iso()
        try:
            initialize_database(self._db_path)
            with get_connection(self._db_path) as conn:
                conn.execute(
                    """
                    INSERT INTO search_history (
                        query, location, provider, result_count, data_status, searched_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        cleaned_query,
                        (location or "").strip(),
                        (provider or "").strip(),
                        max(0, int(result_count)),
                        (data_status or "live").strip().lower(),
                        now_iso,
                    ),
                )
                conn.execute(
                    """
                    DELETE FROM search_history
                    WHERE id NOT IN (
                        SELECT id FROM search_history
                        ORDER BY searched_at DESC, id DESC
                        LIMIT 25
                    )
                    """
                )
                return RepositoryResult(ok=True, data=True)
        except sqlite3.Error as exc:
            logger.warning("Failed to record search history: %s", exc)
            return RepositoryResult(
                ok=False,
                error_message="Unable to record search history in SQLite.",
            )

    def list_recent_searches(self, limit: int = 5) -> RepositoryResult[list[dict[str, object]]]:
        """Return recent search history entries ordered newest first."""
        try:
            initialize_database(self._db_path)
            with get_connection(self._db_path) as conn:
                rows = conn.execute(
                    """
                    SELECT query, location, provider, result_count, data_status, searched_at
                    FROM search_history
                    ORDER BY searched_at DESC, id DESC
                    LIMIT ?
                    """,
                    (max(1, int(limit)),),
                ).fetchall()
                items = [
                    {
                        "query": str(r["query"]),
                        "location": str(r["location"]),
                        "provider": str(r["provider"]),
                        "result_count": int(r["result_count"]),
                        "data_status": str(r["data_status"]),
                        "searched_at": str(r["searched_at"]),
                    }
                    for r in rows
                ]
                return RepositoryResult(ok=True, data=items)
        except sqlite3.Error as exc:
            logger.warning("Failed to list search history: %s", exc)
            return RepositoryResult(
                ok=False,
                data=[],
                error_message="Unable to load search history from SQLite.",
            )
