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
    SavedJobsRepository,
    get_connection,
    initialize_database,
)
from src.providers import NormalizedJob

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

            demo_job = _sample_job(
                job_id="demo:001",
                source="Demo Dataset",
                title="Sample Dev",
                job_url="https://should-be-stripped.example",
                data_status="demo",
            )
            self.assertTrue(repo.save_job(demo_job).ok)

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
            demo_rec = next(r for r in (all_saved.data or []) if r.provider == "Demo Dataset")
            self.assertEqual(demo_rec.data_status, "demo")
            self.assertEqual(demo_rec.job_url, "")  # Demo URLs never persisted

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
                self.assertNotIn("resume_profiles", tables)
                cache_count = conn.execute("SELECT COUNT(*) FROM jobs_cache").fetchone()[0]
                self.assertEqual(cache_count, 0)

                cols = {
                    row["name"]
                    for row in conn.execute("PRAGMA table_info(saved_jobs)").fetchall()
                }
                self.assertNotIn("description", cols)
                self.assertNotIn("extracted_text", cols)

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


class TestLibraryAndSaveUIIntegration(unittest.TestCase):
    """Test saving from Find Jobs and managing watchlist in My Library via AppTest."""

    def test_save_from_find_jobs_and_manage_in_library(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = str(Path(tmp) / "app_ui_test.db")
            with patch.dict(os.environ, {"DATABASE_PATH": db_path}, clear=False):
                # Switch Find Jobs to Demo Mode and save first listing
                at_find = AppTest.from_file(
                    str(PROJECT_ROOT / "pages" / "find_jobs.py"), default_timeout=10
                )
                at_find.run()
                at_find.radio[0].set_value("Demo Mode (Sample Data)").run()
                save_btn = next(b for b in at_find.button if b.label == "Save")
                save_btn.click().run()
                self.assertFalse(at_find.exception)

                # Verify saved job appears in My Library and can be updated
                at_lib = AppTest.from_file(
                    str(PROJECT_ROOT / "pages" / "library.py"), default_timeout=10
                )
                at_lib.run()
                self.assertFalse(at_lib.exception)
                html = "\n".join(md.value for md in at_lib.markdown)
                self.assertIn("1 Saved Job(s)", html)
                self.assertIn("Junior Python Developer", html)
                self.assertIn("DEMO", html)
                self.assertEqual(len(at_lib.get("link_button")), 0)

                # Update status to Watching
                status_sel = next(
                    s for s in at_lib.selectbox if s.key.startswith("lib_status_select_")
                )
                status_sel.select("Watching")
                upd_btn = next(b for b in at_lib.button if b.label == "Update Status")
                upd_btn.click().run()
                self.assertFalse(at_lib.exception)

                # Filter by Watching -> still visible
                at_lib.selectbox("library_status_filter").select("Watching").run()
                html_watching = "\n".join(md.value for md in at_lib.markdown)
                self.assertIn("1 Saved Job(s)", html_watching)

                # Remove item -> library empty
                rem_btn = next(b for b in at_lib.button if b.label == "Remove")
                rem_btn.click().run()
                self.assertFalse(at_lib.exception)
                at_lib.selectbox("library_status_filter").select("All Saved Jobs").run()
                html_empty = "\n".join(md.value for md in at_lib.markdown)
                self.assertIn("No Saved Jobs Found", html_empty)


if __name__ == "__main__":
    unittest.main()
