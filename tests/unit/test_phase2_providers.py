"""Mocked unit and integration tests for Phase 2 job providers."""

from __future__ import annotations

import os
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import requests
from streamlit.testing.v1 import AppTest

from src.providers import (
    AdzunaProvider,
    JoobleProvider,
    NormalizedJob,
    ProviderError,
    normalize_adzuna_job,
    normalize_jooble_job,
    sanitize_secret_text,
    validate_job_url,
)
from src.services.job_search import JobSearchResponse, build_configured_providers, search_jobs

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _mock_response(status_code: int = 200, json_data: object = None, json_error: bool = False) -> MagicMock:
    resp = MagicMock()
    resp.status_code = status_code
    if json_error:
        resp.json.side_effect = ValueError("Invalid JSON")
    else:
        resp.json.return_value = json_data
    return resp


class TestProviderConfigurationAndSanitization(unittest.TestCase):
    """Test credential detection and secret redaction."""

    def test_is_configured_checks(self) -> None:
        self.assertFalse(JoobleProvider(api_key="").is_configured())
        self.assertTrue(JoobleProvider(api_key="secret-key").is_configured())
        self.assertFalse(AdzunaProvider(app_id="id", app_key="").is_configured())
        self.assertTrue(AdzunaProvider(app_id="id", app_key="key").is_configured())

    def test_build_configured_providers_respects_env(self) -> None:
        with patch.dict(
            os.environ,
            {
                "JOOBLE_API_KEY": "test-jooble",
                "ADZUNA_APP_ID": "test-id",
                "ADZUNA_APP_KEY": "test-key",
            },
            clear=False,
        ):
            providers = build_configured_providers()
            self.assertEqual([p.name for p in providers], ["Jooble", "Adzuna"])

    def test_sanitize_secret_text_redacts_urls_and_keys(self) -> None:
        raw = (
            "ConnectionError for https://in.jooble.org/api/my-secret-token "
            "and https://api.adzuna.com/v1/api/jobs/in/search/1?app_id=id123&app_key=key456"
        )
        cleaned = sanitize_secret_text(raw, secrets=("my-secret-token", "id123", "key456"))
        self.assertNotIn("my-secret-token", cleaned)
        self.assertNotIn("id123", cleaned)
        self.assertNotIn("key456", cleaned)
        self.assertIn("[REDACTED]", cleaned)


class TestNormalizationAndUrls(unittest.TestCase):
    """Test job normalization, missing fields, and URL preservation."""

    def test_validate_job_url_preserves_http_https_and_rejects_unsafe(self) -> None:
        exact = "https://in.jooble.org/desc/12345?utm_source=api"
        self.assertEqual(validate_job_url(exact), exact)
        self.assertEqual(validate_job_url("javascript:alert(1)"), "")
        self.assertEqual(validate_job_url("not-a-url"), "")
        self.assertEqual(validate_job_url(None), "")

    def test_normalize_jooble_missing_optional_fields(self) -> None:
        job = normalize_jooble_job(
            {
                "id": "9988",
                "title": "<b>Python</b> Developer",
                "snippet": "<p>Build &amp; test APIs.</p>",
                "link": "https://in.jooble.org/desc/9988",
            },
            fetched_at="2026-12-07T17:00:00+00:00",
        )
        self.assertEqual(job.job_id, "jooble:9988")
        self.assertEqual(job.title, "Python Developer")
        self.assertEqual(job.company, "")
        self.assertEqual(job.location, "")
        self.assertEqual(job.description, "Build & test APIs.")
        self.assertIsNone(job.salary_min)
        self.assertIsNone(job.salary_max)
        self.assertEqual(job.posted_date, "")
        self.assertEqual(job.source, "Jooble")
        self.assertEqual(job.job_url, "https://in.jooble.org/desc/9988")

    def test_normalize_adzuna_job_and_fallback_id(self) -> None:
        job = normalize_adzuna_job(
            {
                "title": "Backend Engineer",
                "company": {"display_name": "Acme India"},
                "location": {"display_name": "Bengaluru, Karnataka"},
                "description": "Python and SQLite",
                "contract_time": "full_time",
                "salary_min": 600000,
                "salary_max": 900000,
                "created": "2026-12-07T10:00:00Z",
                "redirect_url": "https://www.adzuna.in/land/ad/123",
            },
            fetched_at="2026-12-07T17:00:00+00:00",
        )
        self.assertTrue(job.job_id.startswith("adzuna:hash-"))
        self.assertEqual(job.company, "Acme India")
        self.assertEqual(job.location, "Bengaluru, Karnataka")
        self.assertEqual(job.job_type, "full_time")
        self.assertEqual(job.salary_min, 600000.0)
        self.assertEqual(job.salary_max, 900000.0)
        self.assertEqual(job.job_url, "https://www.adzuna.in/land/ad/123")
        self.assertEqual(job.source, "Adzuna")


class TestJoobleAndAdzunaAdapters(unittest.TestCase):
    """Test mocked HTTP success, empty, timeout, HTTP error, and invalid JSON paths."""

    def test_jooble_success_and_empty_results(self) -> None:
        session = MagicMock()
        session.post.return_value = _mock_response(
            200,
            {
                "totalCount": 1,
                "jobs": [
                    {
                        "id": "101",
                        "title": "Junior Python Developer",
                        "company": "FinTech Labs",
                        "location": "Pune, India",
                        "snippet": "Python FastAPI role",
                        "link": "https://in.jooble.org/desc/101",
                        "updated": "2026-12-07T08:00:00",
                    }
                ],
            },
        )
        provider = JoobleProvider(api_key="secret-k", session=session)
        result = provider.search_jobs("Python Developer", "Pune")
        self.assertEqual(len(result.jobs), 1)
        self.assertEqual(result.jobs[0].job_url, "https://in.jooble.org/desc/101")

        session.post.return_value = _mock_response(200, {"totalCount": 0, "jobs": []})
        empty_result = provider.search_jobs("NonExistentRole", "India")
        self.assertEqual(empty_result.jobs, [])

    def test_jooble_timeout_http_error_and_invalid_json(self) -> None:
        session = MagicMock()
        provider = JoobleProvider(api_key="my-secret-key", timeout_seconds=5, session=session)

        session.post.side_effect = requests.Timeout("timed out")
        with self.assertRaises(ProviderError) as ctx:
            provider.search_jobs("Python", "India")
        self.assertTrue(ctx.exception.is_timeout)

        session.post.side_effect = requests.RequestException(
            "Failed https://in.jooble.org/api/my-secret-key"
        )
        with self.assertRaises(ProviderError) as ctx_net:
            provider.search_jobs("Python", "India")
        self.assertNotIn("my-secret-key", ctx_net.exception.message)

        session.post.side_effect = None
        session.post.return_value = _mock_response(429, {})
        with self.assertRaises(ProviderError) as ctx_429:
            provider.search_jobs("Python", "India")
        self.assertTrue(ctx_429.exception.is_rate_limit)

        session.post.return_value = _mock_response(200, json_error=True)
        with self.assertRaises(ProviderError):
            provider.search_jobs("Python", "India")

        session.post.return_value = _mock_response(200, {"unexpected": "shape"})
        with self.assertRaises(ProviderError):
            provider.search_jobs("Python", "India")

    def test_adzuna_success_and_auth_error(self) -> None:
        session = MagicMock()
        session.get.return_value = _mock_response(
            200,
            {
                "count": 1,
                "results": [
                    {
                        "id": "555",
                        "title": "Data Analyst",
                        "company": {"display_name": "DataCo"},
                        "location": {"display_name": "Mumbai"},
                        "description": "SQL and Python",
                        "redirect_url": "https://www.adzuna.in/details/555",
                    }
                ],
            },
        )
        provider = AdzunaProvider(app_id="aid", app_key="akey", session=session)
        result = provider.search_jobs("Data Analyst", "Mumbai")
        self.assertEqual(len(result.jobs), 1)
        self.assertEqual(result.jobs[0].source, "Adzuna")

        session.get.return_value = _mock_response(401, {})
        with self.assertRaises(ProviderError) as ctx:
            provider.search_jobs("Data Analyst", "Mumbai")
        self.assertTrue(ctx.exception.is_auth_error)


class TestJobSearchServiceFallback(unittest.TestCase):
    """Test primary -> secondary fallback and unconfigured states."""

    def test_unconfigured_providers_return_honest_error(self) -> None:
        resp = search_jobs("Python Developer", "India", providers=[])
        self.assertFalse(resp.ok)
        self.assertEqual(resp.data_status, "unavailable")
        self.assertIn("No job provider credentials", resp.error_message or "")

    def test_primary_failure_falls_back_to_secondary_with_provenance(self) -> None:
        jooble_session = MagicMock()
        jooble_session.post.return_value = _mock_response(503, {})
        jooble = JoobleProvider(api_key="jk", session=jooble_session)

        adzuna_session = MagicMock()
        adzuna_session.get.return_value = _mock_response(
            200,
            {
                "count": 1,
                "results": [
                    {
                        "id": "77",
                        "title": "Python Intern",
                        "company": {"display_name": "Startup IN"},
                        "location": {"display_name": "Bengaluru"},
                        "description": "Internship",
                        "redirect_url": "https://www.adzuna.in/details/77",
                    }
                ],
            },
        )
        adzuna = AdzunaProvider(app_id="aid", app_key="akey", session=adzuna_session)

        resp = search_jobs("Python Intern", "Bengaluru", providers=[jooble, adzuna])
        self.assertTrue(resp.ok)
        self.assertTrue(resp.fallback_used)
        self.assertEqual(resp.active_provider, "Adzuna")
        self.assertEqual(resp.attempted_providers, ["Jooble", "Adzuna"])
        self.assertEqual(resp.data_status, "live")
        self.assertEqual(len(resp.jobs), 1)
        self.assertEqual(resp.jobs[0].job_url, "https://www.adzuna.in/details/77")

    def test_all_providers_fail_returns_error(self) -> None:
        s1 = MagicMock()
        s1.post.side_effect = requests.Timeout("timeout")
        s2 = MagicMock()
        s2.get.return_value = _mock_response(500, {})
        resp = search_jobs(
            "Python",
            "India",
            providers=[
                JoobleProvider(api_key="jk", session=s1),
                AdzunaProvider(app_id="id", app_key="key", session=s2),
            ],
        )
        self.assertFalse(resp.ok)
        self.assertEqual(resp.attempted_providers, ["Jooble", "Adzuna"])
        self.assertEqual(resp.data_status, "unavailable")

    def test_search_jobs_deduplicates_duplicate_listings(self) -> None:
        session = MagicMock()
        session.post.return_value = _mock_response(
            200,
            {
                "totalCount": 2,
                "jobs": [
                    {
                        "id": "dup-1",
                        "title": "Python Developer",
                        "company": "Alpha",
                        "location": "Bengaluru",
                        "link": "https://in.jooble.org/desc/dup-1",
                    },
                    {
                        "id": "dup-1",
                        "title": "Python Developer",
                        "company": "Alpha",
                        "location": "Bengaluru",
                        "link": "https://in.jooble.org/desc/dup-1",
                    },
                ],
            },
        )
        resp = search_jobs(
            "Python",
            "Bengaluru",
            providers=[JoobleProvider(api_key="jk", session=session)],
        )
        self.assertTrue(resp.ok)
        self.assertEqual(len(resp.jobs), 1)


class TestFindJobsPageIntegration(unittest.TestCase):
    """Test Find Jobs UI rendering with mocked search_jobs responses."""

    def test_find_jobs_renders_live_results_and_apply_button(self) -> None:
        mocked_resp = JobSearchResponse(
            ok=True,
            jobs=[
                NormalizedJob(
                    job_id="jooble:1",
                    title="Python Engineer",
                    company="Tech India",
                    location="Bengaluru",
                    description="Build backend services.",
                    job_type="Full-time",
                    salary_min=None,
                    salary_max=None,
                    posted_date="2026-12-07",
                    source="Jooble",
                    job_url="https://in.jooble.org/desc/1",
                    fetched_at="2026-12-07T17:00:00+00:00",
                    data_status="live",
                )
            ],
            active_provider="Jooble",
            attempted_providers=["Jooble"],
            fetched_at="2026-12-07T17:00:00+00:00",
            data_status="live",
        )
        with patch("src.services.search_jobs", return_value=mocked_resp):
            at = AppTest.from_file(
                str(PROJECT_ROOT / "pages" / "job_search.py"), default_timeout=10
            )
            at.run()
            at.text_input[0].input("Python Engineer")
            at.text_input[1].input("Bengaluru")
            at.button[0].click().run()
            self.assertFalse(at.exception)
            rendered = "\n".join(md.value for md in at.markdown)
            self.assertIn("Found 1 Jobs", rendered)
            self.assertIn("Python Engineer", rendered)
            self.assertTrue(len(at.get("link_button")) >= 1)


if __name__ == "__main__":
    unittest.main()
