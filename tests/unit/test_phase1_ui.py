"""Automated UI navigation, Home, Job Search, Resume Analysis, and Recommendations tests."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

import app as app_module

PROJECT_ROOT = Path(__file__).resolve().parents[2]


class TestPhase0Preservation(unittest.TestCase):
    """Ensure Phase 0 configuration and health helpers remain intact."""

    def test_load_configuration_and_health_status(self) -> None:
        config = app_module.load_configuration()
        health = app_module.get_health_status(config)

        self.assertEqual(health["status"], "Healthy")
        self.assertTrue(health["env_example_present"])
        self.assertTrue(all(health["directories"].values()))


class TestNewFourPageNavigationAndHome(unittest.TestCase):
    """Verify the 4-page SaaS navigation shell and Home layout."""

    def test_app_entrypoint_navigation_across_all_four_pages(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = str(Path(tmp) / "nav_test.db")
            with patch.dict(os.environ, {"DATABASE_PATH": db_path}, clear=False):
                at = AppTest.from_file(str(PROJECT_ROOT / "app.py"), default_timeout=10)
                at.run()
                self.assertFalse(at.exception, f"Unexpected exception: {at.exception}")
                home_html = "\n".join(md.value for md in at.markdown)
                self.assertIn("Welcome to", home_html)
                self.assertIn("Search Jobs", home_html)
                self.assertIn("Upload Your Resume", home_html)
                self.assertIn("Key Features", home_html)
                self.assertIn("About JobLens AI", home_html)

                expected_pages = [
                    ("pages/job_search.py", "Job Search"),
                    ("pages/resume_analysis.py", "Resume Analysis"),
                    ("pages/recommendations.py", "Job Recommendations"),
                    ("pages/home.py", "About JobLens AI"),
                ]
                for page_path, marker in expected_pages:
                    at.switch_page(page_path).run()
                    self.assertFalse(
                        at.exception, f"Exception switching to {page_path}: {at.exception}"
                    )
                    page_html = "\n".join(md.value for md in at.markdown)
                    self.assertIn(marker, page_html)

    def test_job_search_blank_and_unconfigured_validation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = str(Path(tmp) / "search_test.db")
            with patch.dict(os.environ, {"DATABASE_PATH": db_path}, clear=False):
                at = AppTest.from_file(
                    str(PROJECT_ROOT / "pages" / "job_search.py"), default_timeout=10
                )
                at.run()
                self.assertFalse(at.exception)

                # Blank submission triggers validation error
                at.button[0].click().run()
                self.assertFalse(at.exception)
                html_blank = "\n".join(md.value for md in at.markdown)
                self.assertIn("Invalid Search Query", html_blank)

                # Valid query without credentials triggers honest error
                with patch("src.services.job_search.build_configured_providers", return_value=[]):
                    at.text_input[0].input("Software Engineer")
                    at.text_input[1].input("Bengaluru")
                    at.button[0].click().run()
                self.assertFalse(at.exception)
                html_unconfigured = "\n".join(md.value for md in at.markdown)
                self.assertIn("Job Search Unavailable", html_unconfigured)
                self.assertIn("No job provider credentials are configured", html_unconfigured)

    def test_home_cta_buttons_switch_pages(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = str(Path(tmp) / "cta_test.db")
            with patch.dict(os.environ, {"DATABASE_PATH": db_path}, clear=False):
                at = AppTest.from_file(str(PROJECT_ROOT / "app.py"), default_timeout=10)
                at.run()
                self.assertFalse(at.exception)

                explore_btn = next(b for b in at.button if b.key == "home_explore_jobs_btn")
                explore_btn.click().run()
                self.assertFalse(at.exception)
                self.assertIn("Job Search", "\n".join(md.value for md in at.markdown))

                at.switch_page("pages/home.py").run()
                upload_btn = next(b for b in at.button if b.key == "home_upload_resume_btn")
                upload_btn.click().run()
                self.assertFalse(at.exception)
                self.assertIn("Resume Analysis", "\n".join(md.value for md in at.markdown))

    def test_home_markup_clean_and_grid_present(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = str(Path(tmp) / "markup_test.db")
            with patch.dict(os.environ, {"DATABASE_PATH": db_path}, clear=False):
                at = AppTest.from_file(str(PROJECT_ROOT / "pages" / "home.py"), default_timeout=10)
                at.run()
                self.assertFalse(at.exception)

                non_style_md = [
                    md.value for md in at.markdown if not md.value.lstrip().startswith("<style>")
                ]
                for block in non_style_md:
                    self.assertNotIn("\n    </div>", block)
                    self.assertNotIn("\n        </div>", block)

                combined = "\n".join(non_style_md)
                self.assertIn('class="jl-features-grid"', combined)
                for expected_title in (
                    "Smart Job Search",
                    "Resume Analysis",
                    "AI Recommendations",
                    "Save &amp; Track",
                ):
                    self.assertIn(expected_title, combined)


if __name__ == "__main__":
    unittest.main()
