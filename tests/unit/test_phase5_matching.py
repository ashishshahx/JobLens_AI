"""Unit and AppTest verification for Phase 5 recommendation engine."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from src.database import ResumeProfileRepository
from src.matching import RecommendationPreferences, recommend_jobs, score_job
from src.providers import NormalizedJob
from src.resume import ResumeProfile
from src.services import JobSearchResponse

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _job(
    job_id: str,
    title: str,
    description: str,
    *,
    location: str = "Bengaluru, India",
    job_type: str = "Full-time",
    salary_min: float | None = None,
    job_url: str = "https://in.jooble.org/desc/1",
    data_status: str = "live",
) -> NormalizedJob:
    return NormalizedJob(
        job_id=job_id,
        title=title,
        company="Sample Org",
        location=location,
        description=description,
        job_type=job_type,
        salary_min=salary_min,
        salary_max=None,
        posted_date="2026-12-07",
        source="Jooble",
        job_url=job_url,
        fetched_at="2026-12-07T18:00:00+00:00",
        data_status=data_status,
    )


class TestMatchingScorer(unittest.TestCase):
    """Test deterministic skill-overlap scoring, edge cases, and ranking."""

    def test_perfect_partial_and_zero_matches(self) -> None:
        resume_skills = ["Python", "FastAPI", "SQLite"]

        perfect = score_job(
            resume_skills,
            _job("1", "Python Developer", "Need Python, FastAPI, and SQLite."),
        )
        self.assertFalse(perfect.insufficient_data)
        self.assertEqual(perfect.score, 100.0)
        self.assertEqual(perfect.matched_skills, ["FastAPI", "Python", "SQLite"])
        self.assertEqual(perfect.missing_skills, [])

        partial = score_job(
            resume_skills,
            _job("2", "Backend Engineer", "Requires Python and Docker."),
        )
        self.assertEqual(partial.score, 50.0)
        self.assertEqual(partial.matched_skills, ["Python"])
        self.assertEqual(partial.missing_skills, ["Docker"])

        zero = score_job(
            resume_skills,
            _job("3", "Frontend Engineer", "Requires React and TypeScript."),
        )
        self.assertEqual(zero.score, 0.0)
        self.assertEqual(zero.matched_skills, [])
        self.assertEqual(zero.missing_skills, ["React", "TypeScript"])

    def test_duplicate_skills_and_aliases_do_not_inflate_score(self) -> None:
        result = score_job(
            ["python", "Python", "js"],
            _job(
                "4",
                "Python Developer",
                "Python Python Python and JavaScript and Docker.",
            ),
        )
        self.assertEqual(result.matched_skills, ["JavaScript", "Python"])
        self.assertEqual(result.missing_skills, ["Docker"])
        self.assertAlmostEqual(result.score or 0.0, 66.7, places=1)

    def test_empty_resume_and_insufficient_job_description(self) -> None:
        no_resume = score_job(
            [],
            _job("5", "Python Developer", "Python and SQL."),
        )
        self.assertTrue(no_resume.insufficient_data)
        self.assertIsNone(no_resume.score)

        no_job_skills = score_job(
            ["Python"],
            _job("6", "Office Coordinator", "Manage schedules and general office tasks."),
        )
        self.assertTrue(no_job_skills.insufficient_data)
        self.assertIsNone(no_job_skills.score)
        self.assertIn("Insufficient job description", no_job_skills.explanation)

    def test_deterministic_ranking_with_tie_breakers(self) -> None:
        jobs = [
            _job("a", "Role A", "Office duties only."),
            _job("b", "Role B", "Python and Docker.", location="Mumbai"),
            _job("c", "Role C", "Python and Docker.", location="Bengaluru", salary_min=500000),
            _job("d", "Role D", "Python and SQLite.", location="Bengaluru"),
        ]
        ranked = recommend_jobs(
            ["Python", "SQLite"],
            jobs,
            preferences=RecommendationPreferences(preferred_location="Bengaluru"),
        )
        self.assertEqual([r.job.job_id for r in ranked], ["d", "c", "b", "a"])
        self.assertEqual(ranked[0].score, 100.0)
        self.assertTrue(ranked[-1].insufficient_data)

    def test_integration_with_parsed_job_pool(self) -> None:
        pool = [
            _job("1", "Python API Dev", "Python, FastAPI, SQLite, and Pytest."),
            _job("2", "Frontend Dev", "React and TypeScript."),
        ]
        ranked = recommend_jobs(["Python", "FastAPI", "SQLite", "Pytest"], pool)
        self.assertEqual(len(ranked), 2)
        self.assertEqual(ranked[0].score, 100.0)
        self.assertEqual(ranked[1].score, 0.0)

    def test_profile_title_and_experience_criteria_integration(self) -> None:
        jobs = [
            _job("1", "Python Backend Engineer", "Python and SQL required. 2+ years experience."),
            _job("2", "Senior Java Architect", "Python, SQL, and 5+ years experience required."),
        ]
        ranked = recommend_jobs(
            ["Python", "SQL"],
            jobs,
            target_role="Python Backend Engineer",
            experience_summary="2+ years experience",
        )
        self.assertEqual(ranked[0].job.job_id, "1")
        self.assertGreater(ranked[0].score or 0.0, ranked[1].score or 0.0)
        self.assertEqual(ranked[0].title_match_ratio, 1.0)
        self.assertEqual(ranked[0].experience_compatibility, "compatible")


class TestRecommendationsPageUI(unittest.TestCase):
    """Test Recommendations page states and interactions via AppTest."""

    def test_requires_resume_when_missing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = str(Path(tmp) / "rec_empty.db")
            with patch.dict(os.environ, {"DATABASE_PATH": db_path}, clear=False):
                at = AppTest.from_file(
                    str(PROJECT_ROOT / "pages" / "recommendations.py"), default_timeout=10
                )
                at.run()
                self.assertFalse(at.exception)
                html = "\n".join(md.value for md in at.markdown)
                self.assertIn("Your Recommendations Are Waiting", html)
                self.assertTrue(
                    any(b.key == "rec_analyze_resume_btn" for b in at.button)
                )

    def test_empty_job_pool_prompts_job_search(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = str(Path(tmp) / "rec_nojobs.db")
            with patch.dict(os.environ, {"DATABASE_PATH": db_path}, clear=False):
                at = AppTest.from_file(
                    str(PROJECT_ROOT / "pages" / "recommendations.py"), default_timeout=10
                )
                at.session_state["resume_profile"] = ResumeProfile(
                    filename="sample.pdf",
                    file_type="pdf",
                    file_size_bytes=1024,
                    extracted_text="Python FastAPI SQLite Pytest",
                    skills=["FastAPI", "Pytest", "Python", "SQLite"],
                    parse_status="success",
                    page_count=1,
                    char_count=28,
                )
                at.run()
                self.assertFalse(at.exception)
                html = "\n".join(md.value for md in at.markdown)
                self.assertIn("No Job Listings Loaded Yet", html)
                self.assertTrue(
                    any(b.key == "rec_go_job_search_btn" for b in at.button)
                )

    def test_live_job_pool_renders_apply_now_link_button(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = str(Path(tmp) / "rec_live.db")
            with patch.dict(os.environ, {"DATABASE_PATH": db_path}, clear=False):
                at = AppTest.from_file(
                    str(PROJECT_ROOT / "pages" / "recommendations.py"), default_timeout=10
                )
                at.session_state["resume_profile"] = ResumeProfile(
                    filename="sample.pdf",
                    file_type="pdf",
                    file_size_bytes=1024,
                    extracted_text="Python FastAPI",
                    skills=["FastAPI", "Python"],
                    parse_status="success",
                    page_count=1,
                    char_count=14,
                )
                at.session_state["last_search_response"] = JobSearchResponse(
                    ok=True,
                    jobs=[_job("live:1", "Python API Dev", "Python and FastAPI.")],
                    active_provider="Jooble",
                    data_status="live",
                )
                at.run()
                self.assertFalse(at.exception)
                self.assertEqual(len(at.get("link_button")), 1)
                self.assertEqual(at.get("link_button")[0].url, "https://in.jooble.org/desc/1")

    def test_recommendations_loads_persisted_profile_and_handles_zero_match(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = str(Path(tmp) / "rec_persisted.db")
            repo = ResumeProfileRepository(db_path)
            save_res = repo.save_profile(
                ResumeProfile(
                    filename="persisted.pdf",
                    file_type="pdf",
                    file_size_bytes=1024,
                    extracted_text="Rust Kubernetes",
                    skills=["Kubernetes", "Rust"],
                    parse_status="success",
                    page_count=1,
                    char_count=15,
                    target_role="Systems Engineer",
                )
            )
            self.assertTrue(save_res.ok)
            with patch.dict(os.environ, {"DATABASE_PATH": db_path}, clear=False):
                at = AppTest.from_file(
                    str(PROJECT_ROOT / "pages" / "recommendations.py"), default_timeout=10
                )
                at.session_state["last_search_response"] = JobSearchResponse(
                    ok=True,
                    jobs=[_job("live:9", "Frontend React Developer", "React and TypeScript.")],
                    active_provider="Jooble",
                    data_status="live",
                )
                at.run()
                self.assertFalse(at.exception)
                html = "\n".join(md.value for md in at.markdown)
                self.assertIn("Systems Engineer", html)
                self.assertIn("Low Skill Overlap", html)


if __name__ == "__main__":
    unittest.main()
