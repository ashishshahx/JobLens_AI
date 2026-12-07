"""Unit and AppTest verification for Phase 6 SQLite persistence and Library."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from src.database import (
    CURRENT_SCHEMA_VERSION,
    ResumeProfileRepository,
    SavedJobsRepository,
    SearchHistoryRepository,
    get_connection,
    initialize_database,
)
from src.providers import NormalizedJob
from src.resume import ResumeProfile
from src.services import JobSearchResponse

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _sample_job(
    job_id: str = "jooble:101",
    source: str = "Jooble",
    title: str = "Python Backend Engineer",
    company: str = "",
    location: str = "",
    job_url: str = "https://in.jooble.org/desc/101",
    data_status: str = "live",
) -> NormalizedJob:
    return NormalizedJob(
        job_id=job_id,
        title=title,
        company=company,
        location=location,
        description="Full resume text must never be stored; Jooble cache remains off.",
        job_type="",
        salary_min=None,
        salary_max=None,
        posted_date="",
        source=source,
        job_url=job_url,
        fetched_at="2026-12-08T00:00:00+00:00",
        data_status=data_status,
    )


class TestSavedJobsRepository(unittest.TestCase):
    """Test SQLite persistence, deduplication, watchlist status, errors, and privacy."""

    def test_save_deduplicate_update_filter_remove_and_restart_persistence(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "library_test.db"
            initialize_database(db_path)

            repo = SavedJobsRepository(db_path)
            live_job = _sample_job()
            first = repo.save_job(live_job)
            self.assertTrue(first.ok and first.data is True)
            self.assertFalse(first.already_exists)

            dup = repo.save_job(live_job)
            self.assertTrue(dup.ok and dup.data is False)
            self.assertTrue(dup.already_exists)
            self.assertEqual(repo.count_saved_jobs(), 1)

            no_url_job = _sample_job(
                job_id="jooble:202",
                source="Jooble",
                title="Role Without URL",
                job_url="javascript:alert(1)",
                data_status="live",
            )
            self.assertTrue(repo.save_job(no_url_job).ok)

            # Update watchlist status
            upd = repo.update_status("Jooble", "jooble:101", "Watching")
            self.assertTrue(upd.ok and upd.data is True)
            bad_upd = repo.update_status("Jooble", "jooble:101", "Hired")
            self.assertFalse(bad_upd.ok)

            # Simulate app restart with a fresh repository instance
            restarted_repo = SavedJobsRepository(db_path)
            watching = restarted_repo.list_saved_jobs("Watching")
            self.assertTrue(watching.ok)
            self.assertEqual(len(watching.data or []), 1)
            self.assertEqual((watching.data or [])[0].title, "Python Backend Engineer")

            all_saved = restarted_repo.list_saved_jobs("All")
            sanitized_rec = next(r for r in (all_saved.data or []) if r.job_id == "jooble:202")
            self.assertEqual(sanitized_rec.job_url, "")  # Unsafe URL rejected

            # Remove and clear
            rem = restarted_repo.remove_job("Jooble", "jooble:101")
            self.assertTrue(rem.ok and rem.data is True)
            self.assertEqual(restarted_repo.count_saved_jobs(), 1)

            cleared = restarted_repo.clear_all_saved_jobs()
            self.assertTrue(cleared.ok and cleared.data == 1)
            self.assertEqual(restarted_repo.count_saved_jobs(), 0)

    def test_privacy_and_cache_isolation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "privacy_test.db"
            repo = SavedJobsRepository(db_path)
            repo.save_job(_sample_job())

            with get_connection(db_path) as conn:
                tables = {
                    row["name"]
                    for row in conn.execute(
                        "SELECT name FROM sqlite_master WHERE type='table'"
                    ).fetchall()
                }
                self.assertIn("resume_profiles", tables)
                self.assertIn("resume_skills", tables)
                self.assertIn("search_history", tables)
                cache_count = conn.execute("SELECT COUNT(*) FROM jobs_cache").fetchone()[0]
                self.assertEqual(cache_count, 0)

                cols = {
                    row["name"]
                    for row in conn.execute("PRAGMA table_info(saved_jobs)").fetchall()
                }
                self.assertNotIn("description", cols)
                self.assertNotIn("extracted_text", cols)

                prof_cols = {
                    row["name"]
                    for row in conn.execute("PRAGMA table_info(resume_profiles)").fetchall()
                }
                self.assertNotIn("raw_bytes", prof_cols)
                self.assertNotIn("extracted_text", prof_cols)

                mig = conn.execute(
                    "SELECT version FROM schema_migrations WHERE version = ?",
                    (CURRENT_SCHEMA_VERSION,),
                ).fetchone()
                self.assertIsNotNone(mig)

    def test_database_error_handled_gracefully(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            corrupt_db = Path(tmp) / "corrupt.db"
            corrupt_db.write_text("not a valid sqlite database", encoding="utf-8")
            repo = SavedJobsRepository(corrupt_db)

            res = repo.list_saved_jobs()
            self.assertFalse(res.ok)
            self.assertIsNotNone(res.error_message)
            self.assertEqual(repo.count_saved_jobs(), 0)


class TestSavedJobsInJobSearchUIIntegration(unittest.TestCase):
    """Test saving from Job Search and managing saved jobs via AppTest."""

    def test_save_from_job_search_and_manage_saved_view(self) -> None:
        mocked_resp = JobSearchResponse(
            ok=True,
            jobs=[_sample_job(title="Junior Python Developer")],
            active_provider="Jooble",
            data_status="live",
        )
        with tempfile.TemporaryDirectory() as tmp:
            db_path = str(Path(tmp) / "app_ui_test.db")
            with (
                patch.dict(os.environ, {"DATABASE_PATH": db_path}, clear=False),
                patch("src.services.search_jobs", return_value=mocked_resp),
            ):
                # Search on Job Search and save first listing
                at_find = AppTest.from_file(
                    str(PROJECT_ROOT / "pages" / "job_search.py"), default_timeout=10
                )
                at_find.run()
                at_find.text_input[0].input("Python")
                at_find.button[0].click().run()
                save_btn = next(b for b in at_find.button if b.label == "Save")
                save_btn.click().run()
                self.assertFalse(at_find.exception)

                # Switch to Saved Jobs view inside Job Search
                at_find.radio("job_search_view_radio").set_value("Saved Jobs").run()
                self.assertFalse(at_find.exception)
                html = "\n".join(md.value for md in at_find.markdown)
                self.assertIn("Junior Python Developer", html)
                self.assertEqual(len(at_find.get("link_button")), 1)

                # Update status to Watching
                status_sel = next(
                    s for s in at_find.selectbox if s.key.startswith("saved_status_")
                )
                status_sel.select("Watching")
                upd_btn = next(b for b in at_find.button if b.label == "Update")
                upd_btn.click().run()
                self.assertFalse(at_find.exception)
                html_watching = "\n".join(md.value for md in at_find.markdown)
                self.assertIn("Watching", html_watching)

                # Remove item -> empty saved state
                rem_btn = next(b for b in at_find.button if b.label == "Remove")
                rem_btn.click().run()
                self.assertFalse(at_find.exception)
                html_empty = "\n".join(md.value for md in at_find.markdown)
                self.assertIn("No Saved Jobs Yet", html_empty)


class TestResumeAndHistoryRepositories(unittest.TestCase):
    """Test SQLite persistence for analyzed resumes, skills, and search history."""

    def test_resume_profile_repository_persistence_deduplication_and_clear(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "resume_repo.db"
            repo = ResumeProfileRepository(db_path)

            profile = ResumeProfile(
                filename="candidate.pdf",
                file_type="pdf",
                file_size_bytes=4096,
                extracted_text="Aarav Sharma\nTarget Role: Backend Engineer\nPython FastAPI SQLite",
                skills=["FastAPI", "Python", "SQLite"],
                parse_status="success",
                page_count=1,
                char_count=68,
                candidate_name="Aarav Sharma",
                target_role="Backend Engineer",
                experience_summary="2+ years experience",
                professional_summary="Backend developer specializing in Python APIs.",
                work_experience=["Built microservices with FastAPI"],
                education=["B.Tech Computer Science"],
            )
            first = repo.save_profile(profile)
            self.assertTrue(first.ok)
            self.assertFalse(first.already_exists)

            # Saving same resume again updates without creating duplicate row
            second = repo.save_profile(profile)
            self.assertTrue(second.ok)
            self.assertTrue(second.already_exists)
            self.assertEqual(repo.count_profiles(), 1)

            # Simulate app restart with fresh repository instance
            restarted = ResumeProfileRepository(db_path).get_latest_profile()
            self.assertTrue(restarted.ok)
            self.assertIsNotNone(restarted.data)
            assert restarted.data is not None
            self.assertEqual(restarted.data.filename, "candidate.pdf")
            self.assertEqual(restarted.data.target_role, "Backend Engineer")
            self.assertEqual(restarted.data.skills, ["FastAPI", "Python", "SQLite"])
            self.assertEqual(restarted.data.work_experience, ["Built microservices with FastAPI"])
            self.assertEqual(restarted.data.education, ["B.Tech Computer Science"])

            cleared = repo.clear_profiles()
            self.assertTrue(cleared.ok)
            self.assertEqual(repo.count_profiles(), 0)

    def test_search_history_repository(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "history.db"
            hist = SearchHistoryRepository(db_path)
            self.assertTrue(
                hist.record_search(
                    query="Python Developer",
                    location="Bengaluru",
                    provider="Jooble",
                    result_count=15,
                    data_status="live",
                ).ok
            )
            listed = hist.list_recent_searches()
            self.assertTrue(listed.ok)
            self.assertEqual(len(listed.data or []), 1)
            self.assertEqual((listed.data or [])[0]["query"], "Python Developer")


if __name__ == "__main__":
    unittest.main()
