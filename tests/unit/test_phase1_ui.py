"""Automated Phase 0 & Phase 1 UI Foundation verification tests."""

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


class TestPhase1Pages(unittest.TestCase):
    """Verify all Phase 1 pages, navigation shell, and interactive states."""

    def test_app_entrypoint_navigation_across_all_pages(self) -> None:
        at = AppTest.from_file(str(PROJECT_ROOT / "app.py"), default_timeout=10)
        at.run()
        self.assertFalse(at.exception, f"Unexpected exception: {at.exception}")
        rendered_html = "\n".join(md.value for md in at.markdown)
        self.assertIn("Welcome to JobLens AI", rendered_html)
        self.assertIn("No Jobs Fetched Yet", rendered_html)

        expected_pages = [
            ("pages/find_jobs.py", "Find Jobs"),
            ("pages/library.py", "My Library"),
            ("pages/resume_profile.py", "Resume &amp; Profile"),
            ("pages/recommendations.py", "Recommendations"),
            ("pages/settings.py", "Settings"),
            ("pages/dashboard.py", "Welcome to JobLens AI"),
        ]
        for page_path, marker in expected_pages:
            at.switch_page(page_path).run()
            self.assertFalse(
                at.exception, f"Exception switching to {page_path}: {at.exception}"
            )
            page_html = "\n".join(md.value for md in at.markdown)
            self.assertIn(marker, page_html)

    def test_dashboard_blank_search_shows_error_state(self) -> None:
        at = AppTest.from_file(
            str(PROJECT_ROOT / "pages" / "dashboard.py"), default_timeout=10
        )
        at.run()
        self.assertFalse(at.exception)
        at.button[0].click().run()
        self.assertFalse(at.exception)
        rendered_html = "\n".join(md.value for md in at.markdown)
        self.assertIn("Keyword Required", rendered_html)

    def test_find_jobs_validation_and_pending_api_state(self) -> None:
        at = AppTest.from_file(
            str(PROJECT_ROOT / "pages" / "find_jobs.py"), default_timeout=10
        )
        at.run()
        self.assertFalse(at.exception)

        # Blank submission triggers error state
        at.button[0].click().run()
        self.assertFalse(at.exception)
        html_blank = "\n".join(md.value for md in at.markdown)
        self.assertIn("Invalid Search Query", html_blank)

        # Valid submission without configured credentials shows honest unavailable state
        with patch("src.services.job_search.build_configured_providers", return_value=[]):
            at.text_input[0].input("Python Developer")
            at.text_input[1].input("Bengaluru")
            at.button[0].click().run()
        self.assertFalse(at.exception)
        html_valid = "\n".join(md.value for md in at.markdown)
        self.assertIn("Job Search Unavailable", html_valid)
        self.assertIn("No job provider credentials are configured", html_valid)

    def test_library_shows_watchlist_labels_and_empty_state(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = str(Path(tmp) / "ui_test.db")
            with patch.dict(os.environ, {"DATABASE_PATH": db_path}, clear=False):
                at = AppTest.from_file(
                    str(PROJECT_ROOT / "pages" / "library.py"), default_timeout=10
                )
                at.run()
        self.assertFalse(at.exception)
        rendered_html = "\n".join(md.value for md in at.markdown)
        self.assertIn("Mark for Watch", rendered_html)
        self.assertIn("Watching", rendered_html)
        self.assertIn("Watched", rendered_html)
        self.assertIn("No Saved Jobs Found", rendered_html)

    def test_resume_profile_shows_supported_formats_and_empty_state(self) -> None:
        at = AppTest.from_file(
            str(PROJECT_ROOT / "pages" / "resume_profile.py"), default_timeout=10
        )
        at.run()
        self.assertFalse(at.exception)
        rendered_html = "\n".join(md.value for md in at.markdown)
        self.assertIn("Supported Formats &amp; Privacy", rendered_html)
        self.assertIn("PDF &amp; DOCX", rendered_html)
        self.assertIn("No Resume Profile Available", rendered_html)

    def test_settings_state_previews_and_health(self) -> None:
        at = AppTest.from_file(
            str(PROJECT_ROOT / "pages" / "settings.py"), default_timeout=10
        )
        at.run()
        self.assertFalse(at.exception)
        rendered_html = "\n".join(md.value for md in at.markdown)
        self.assertIn("Jooble (Primary", rendered_html)
        self.assertIn("Healthy", rendered_html)

        for preview in ("Empty State", "Loading State", "Error State"):
            at.selectbox("settings_state_preview_select").select(preview).run()
            self.assertFalse(at.exception)
            html_preview = "\n".join(md.value for md in at.markdown)
            self.assertIn(f"Sample Reusable {preview}", html_preview)


if __name__ == "__main__":
    unittest.main()
