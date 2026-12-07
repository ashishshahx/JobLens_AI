"""Comprehensive unit and AppTest verification for Phase 3."""

from __future__ import annotations

import os
import sqlite3
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import MagicMock, patch

from streamlit.testing.v1 import AppTest

from src.database import get_connection, initialize_database
from src.jobs import (
    JobCacheService,
    JobFilterCriteria,
    ProviderCachePolicy,
    apply_job_filters,
    build_search_key,
    get_available_filter_options,
)
from src.providers import JoobleProvider, NormalizedJob, ProviderError
from src.services.job_search import JobSearchResponse, search_jobs

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _make_job(
    job_id: str = "test:1",
    title: str = "Python Developer",
    company: str = "Acme",
    location: str = "Bengaluru, India",
    description: str = "Build Python APIs and SQLite tools.",
    job_type: str = "Full-time",
    salary_min: float | None = 500000.0,
    salary_max: float | None = 800000.0,
    posted_date: str = "2026-12-06T10:00:00+00:00",
    source: str = "TestProvider",
    job_url: str = "https://example.com/jobs/1",
    data_status: str = "live",
) -> NormalizedJob:
    return NormalizedJob(
        job_id=job_id,
        title=title,
        company=company,
        location=location,
        description=description,
        job_type=job_type,
        salary_min=salary_min,
        salary_max=salary_max,
        posted_date=posted_date,
        source=source,
        job_url=job_url,
        fetched_at="2026-12-07T10:00:00+00:00",
        data_status=data_status,
    )


class TestSQLiteCacheAndPolicies(unittest.TestCase):
    """Tests 9–14: SQLite init, read/write, TTL expiration, duplicates, and policy."""

    def test_sqlite_init_and_read_write_with_permitted_provider(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "test_cache.db"
            initialize_database(db_path)

            with get_connection(db_path) as conn:
                tables = {
                    row["name"]
                    for row in conn.execute(
                        "SELECT name FROM sqlite_master WHERE type='table'"
                    ).fetchall()
                }
            self.assertTrue({"cache_queries", "jobs_cache", "cache_query_jobs"} <= tables)

            cache = JobCacheService(
                db_path,
                ttl_minutes=60,
                policy_overrides={
                    "TestProvider": ProviderCachePolicy(True, "Permitted in test")
                },
            )
            jobs = [_make_job("t:1"), _make_job("t:1")]  # duplicate ID in batch
            persisted, note = cache.store_search_results(
                "Python Developer",
                "Bengaluru",
                "TestProvider",
                jobs,
                fetched_at="2026-12-07T10:00:00+00:00",
            )
            self.assertTrue(persisted)
            self.assertIsNone(note)

            with get_connection(db_path) as conn:
                count = conn.execute("SELECT COUNT(*) FROM jobs_cache").fetchone()[0]
            self.assertEqual(count, 1)

            lookup = cache.get_cached_results(
                "  python   developer ",
                "BENGALURU",
                "TestProvider",
                now=datetime(2026, 12, 7, 10, 30, tzinfo=timezone.utc),
            )
            self.assertTrue(lookup.hit)
            self.assertTrue(lookup.is_fresh)
            self.assertEqual(lookup.data_status, "cached")
            self.assertEqual(len(lookup.jobs or []), 1)
            self.assertEqual((lookup.jobs or [])[0].data_status, "cached")

    def test_cache_expiration_returns_stale(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "test_cache.db"
            cache = JobCacheService(
                db_path,
                ttl_minutes=30,
                policy_overrides={
                    "TestProvider": ProviderCachePolicy(True, "Permitted in test")
                },
            )
            cache.store_search_results(
                "Python",
                "India",
                "TestProvider",
                [_make_job("t:2")],
                fetched_at="2026-12-07T10:00:00+00:00",
            )
            expired = cache.get_cached_results(
                "Python",
                "India",
                "TestProvider",
                now=datetime(2026, 12, 7, 11, 0, tzinfo=timezone.utc),
            )
            self.assertTrue(expired.hit)
            self.assertFalse(expired.is_fresh)
            self.assertEqual(expired.data_status, "stale")
            self.assertEqual((expired.jobs or [])[0].data_status, "stale")

    def test_duplicate_query_key_normalization(self) -> None:
        k1 = build_search_key("Python Developer", "Bengaluru", "Jooble")
        k2 = build_search_key("  python   developer ", " bengaluru ", "jooble")
        self.assertEqual(k1, k2)

    def test_jooble_caching_restricted_by_default_keeps_live_search_working(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "test_cache.db"
            cache = JobCacheService(db_path, ttl_minutes=60)
            permitted, reason = cache.is_caching_permitted("Jooble")
            self.assertFalse(permitted)
            self.assertIn("terms", reason.lower())

            session = MagicMock()
            session.post.return_value = MagicMock(
                status_code=200,
                json=MagicMock(
                    return_value={
                        "totalCount": 1,
                        "jobs": [
                            {
                                "id": "j1",
                                "title": "Python Dev",
                                "link": "https://in.jooble.org/desc/j1",
                            }
                        ],
                    }
                ),
            )
            provider = JoobleProvider(api_key="key", session=session)
            resp = search_jobs(
                "Python Dev",
                "India",
                providers=[provider],
                cache_service=cache,
            )
            self.assertTrue(resp.ok)
            self.assertEqual(resp.data_status, "live")
            self.assertFalse(resp.cache_persisted)
            self.assertIn("Jooble", resp.cache_notice or "")
            self.assertFalse(db_path.exists())

    def test_live_failure_serves_stale_for_permitted_provider_only(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "test_cache.db"
            cache = JobCacheService(
                db_path,
                ttl_minutes=1,
                policy_overrides={
                    "Jooble": ProviderCachePolicy(True, "Test override")
                },
            )
            cache.store_search_results(
                "Python",
                "India",
                "Jooble",
                [_make_job("j:stale", source="Jooble")],
                fetched_at=(
                    datetime.now(timezone.utc) - timedelta(hours=2)
                ).isoformat(),
            )

            failing_provider = MagicMock()
            failing_provider.name = "Jooble"
            failing_provider.is_configured.return_value = True
            failing_provider.search_jobs.side_effect = ProviderError(
                "Jooble", "Jooble timed out", is_timeout=True
            )

            resp = search_jobs(
                "Python",
                "India",
                providers=[failing_provider],
                cache_service=cache,
            )
            self.assertTrue(resp.ok)
            self.assertEqual(resp.data_status, "stale")
            self.assertEqual(len(resp.jobs), 1)


class TestJobFilters(unittest.TestCase):
    """Tests 5–8: Individual, combined, empty, and data-aware filters."""

    def setUp(self) -> None:
        self.now = datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc)
        self.jobs = [
            _make_job(
                "1",
                title="Python Backend Developer",
                company="Alpha Labs",
                location="Bengaluru, India",
                job_type="Full-time",
                salary_min=700000,
                salary_max=1000000,
                posted_date="2026-12-05T10:00:00+00:00",
            ),
            _make_job(
                "2",
                title="Data Science Intern",
                company="Beta Analytics",
                location="Pune, India",
                job_type="Internship",
                salary_min=200000,
                salary_max=250000,
                posted_date="2026-11-01T10:00:00+00:00",
            ),
        ]

    def test_available_filter_options_hide_missing_fields(self) -> None:
        no_salary_jobs = [_make_job("x", salary_min=None, salary_max=None, posted_date="", job_type="")]
        opts = get_available_filter_options(no_salary_jobs)
        self.assertFalse(opts["has_salaries"])
        self.assertFalse(opts["has_dates"])
        self.assertEqual(opts["job_types"], [])

    def test_individual_and_combined_filters_and_empty_result(self) -> None:
        self.assertEqual(
            len(apply_job_filters(self.jobs, JobFilterCriteria(keyword="Backend"), now=self.now)),
            1,
        )
        self.assertEqual(
            len(apply_job_filters(self.jobs, JobFilterCriteria(location="Pune"), now=self.now)),
            1,
        )
        self.assertEqual(
            len(apply_job_filters(self.jobs, JobFilterCriteria(company="Alpha Labs"), now=self.now)),
            1,
        )
        self.assertEqual(
            len(apply_job_filters(self.jobs, JobFilterCriteria(job_type="Internship"), now=self.now)),
            1,
        )
        self.assertEqual(
            len(apply_job_filters(self.jobs, JobFilterCriteria(posted_within="Last 7 days"), now=self.now)),
            1,
        )
        self.assertEqual(
            len(apply_job_filters(self.jobs, JobFilterCriteria(min_salary=500000), now=self.now)),
            1,
        )
        combined = apply_job_filters(
            self.jobs,
            JobFilterCriteria(
                keyword="Python",
                location="Bengaluru",
                company="Alpha Labs",
                job_type="Full-time",
                min_salary=600000,
            ),
            now=self.now,
        )
        self.assertEqual([j.job_id for j in combined], ["1"])

        empty = apply_job_filters(
            self.jobs,
            JobFilterCriteria(keyword="Rust", location="Delhi"),
            now=self.now,
        )
        self.assertEqual(empty, [])


class TestDetailsFiltersAndJobSearchUI(unittest.TestCase):
    """Tests 1–4, 7–8, 14: Details view, missing fields, Apply, and filters UI."""

    def test_job_search_filters_clear_and_details_with_live_response(self) -> None:
        mocked_resp = JobSearchResponse(
            ok=True,
            jobs=[
                _make_job(
                    job_id="jooble:1",
                    title="Junior Python Developer",
                    company="Tech One",
                    location="Bengaluru, India",
                    job_type="Full-time",
                    description="Python developer with 1-3 years experience.",
                    source="Jooble",
                    job_url="https://in.jooble.org/desc/1",
                    data_status="live",
                ),
                _make_job(
                    job_id="jooble:2",
                    title="Data Analyst Intern",
                    company="Tech Two",
                    location="Pune, India",
                    job_type="Internship",
                    description="Internship for freshers.",
                    source="Jooble",
                    job_url="",
                    data_status="live",
                ),
            ],
            active_provider="Jooble",
            attempted_providers=["Jooble"],
            fetched_at="2026-12-07T18:00:00+00:00",
            data_status="live",
        )
        with patch("src.services.search_jobs", return_value=mocked_resp):
            at = AppTest.from_file(
                str(PROJECT_ROOT / "pages" / "job_search.py"), default_timeout=10
            )
            at.run()
            at.text_input[0].input("Python")
            at.button[0].click().run()
            self.assertFalse(at.exception)
            self.assertEqual(len(at.get("link_button")), 1)

            # Filter by Job Type (Internship) and Experience (Fresher)
            at.checkbox("filter_intern").check().run()
            html_intern = "\n".join(md.value for md in at.markdown)
            self.assertIn("Found 1 Jobs", html_intern)
            self.assertIn("Data Analyst Intern", html_intern)

            # Filter to empty (Full-time + Internship impossible? No, check Full-time + Pune)
            at.selectbox("filter_location").select("Bengaluru, India").run()
            html_empty = "\n".join(md.value for md in at.markdown)
            self.assertIn("No Jobs Match Selected Filters", html_empty)

            # Clear All restores all results
            at.button("clear_all_filters_btn").click().run()
            self.assertFalse(at.exception)
            html_cleared = "\n".join(md.value for md in at.markdown)
            self.assertIn("Found 2 Jobs", html_cleared)

            # Open View Details on first job and return
            view_btn = next(b for b in at.button if b.label == "View Details →")
            view_btn.click().run()
            self.assertFalse(at.exception)
            html_details = "\n".join(md.value for md in at.markdown)
            self.assertIn("Job Description", html_details)
            self.assertEqual(len(at.get("link_button")), 1)

            at.button("back_to_search_btn").click().run()
            self.assertFalse(at.exception)

    def test_live_details_missing_fields_and_apply_button(self) -> None:
        mocked_resp = JobSearchResponse(
            ok=True,
            jobs=[
                _make_job(
                    job_id="jooble:99",
                    title="Python Intern",
                    company="",
                    location="",
                    job_type="",
                    salary_min=None,
                    salary_max=None,
                    posted_date="",
                    source="Jooble",
                    job_url="https://in.jooble.org/desc/99",
                    data_status="live",
                )
            ],
            active_provider="Jooble",
            attempted_providers=["Jooble"],
            fetched_at="2026-12-07T18:00:00+00:00",
            data_status="live",
            cache_persisted=False,
            cache_notice="Jooble caching disabled by policy.",
        )
        with patch("src.services.search_jobs", return_value=mocked_resp):
            at = AppTest.from_file(
                str(PROJECT_ROOT / "pages" / "job_search.py"), default_timeout=10
            )
            at.run()
            at.text_input[0].input("Python Intern")
            at.button[0].click().run()
            self.assertFalse(at.exception)
            self.assertEqual(len(at.get("link_button")), 1)
            self.assertEqual(
                at.get("link_button")[0].url, "https://in.jooble.org/desc/99"
            )

            view_btn = next(b for b in at.button if b.label == "View Details →")
            view_btn.click().run()
            self.assertFalse(at.exception)
            html_details = "\n".join(md.value for md in at.markdown)
            self.assertIn("Not provided", html_details)
            self.assertEqual(len(at.get("link_button")), 1)

    def test_job_search_pagination_next_prev_pages(self) -> None:
        page1_jobs = [
            _make_job(f"jooble:{i}", title=f"Python Role {i}", job_url=f"https://in.jooble.org/desc/{i}")
            for i in range(1, 21)
        ]
        page2_jobs = [
            _make_job("jooble:21", title="Page Two Senior Python Role", job_url="https://in.jooble.org/desc/21")
        ]

        def _fake_search(query: str, location: str = "", page: int = 1, limit: int = 20):
            return JobSearchResponse(
                ok=True,
                jobs=page2_jobs if page == 2 else page1_jobs,
                active_provider="Jooble",
                attempted_providers=["Jooble"],
                total_count=25,
                data_status="live",
            )

        with tempfile.TemporaryDirectory() as tmp:
            db_path = str(Path(tmp) / "page_test.db")
            with (
                patch.dict(os.environ, {"DATABASE_PATH": db_path}, clear=False),
                patch("src.services.search_jobs", side_effect=_fake_search) as mocked_search,
            ):
                at = AppTest.from_file(
                    str(PROJECT_ROOT / "pages" / "job_search.py"), default_timeout=10
                )
                at.run()
                at.text_input[0].input("Python")
                at.button[0].click().run()
                self.assertFalse(at.exception)
                self.assertIn("Page 1", "\n".join(md.value for md in at.markdown))

                at.button("search_next_page_btn").click().run()
                self.assertFalse(at.exception)
                html_p2 = "\n".join(md.value for md in at.markdown)
                self.assertIn("Page 2", html_p2)
                self.assertIn("Page Two Senior Python Role", html_p2)
                self.assertEqual(mocked_search.call_args_list[-1].kwargs.get("page"), 2)

                at.button("search_prev_page_btn").click().run()
                self.assertFalse(at.exception)
                self.assertIn("Page 1", "\n".join(md.value for md in at.markdown))


if __name__ == "__main__":
    unittest.main()
