"""Unit and AppTest verification for Phase 4 resume parsing and skill extraction."""

from __future__ import annotations

import io
import logging
import os
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest.mock import patch

import docx
import pymupdf
from streamlit.testing.v1 import AppTest

from src.config.settings import load_configuration
from src.resume import (
    ResumeProfile,
    extract_skills,
    normalize_skill_name,
    parse_resume,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _build_pdf_bytes(text: str | None = None, encrypt_pw: str | None = None) -> bytes:
    doc = pymupdf.open()
    page = doc.new_page()
    if text:
        page.insert_text((72, 72), text)
    if encrypt_pw:
        return doc.tobytes(
            encryption=pymupdf.PDF_ENCRYPT_AES_256,
            user_pw=encrypt_pw,
            owner_pw=encrypt_pw,
        )
    return doc.tobytes()


def _build_docx_bytes(paragraphs: list[str], table_rows: list[list[str]] | None = None) -> bytes:
    document = docx.Document()
    for p in paragraphs:
        document.add_paragraph(p)
    if table_rows:
        table = document.add_table(rows=len(table_rows), cols=len(table_rows[0]))
        for r_idx, row in enumerate(table_rows):
            for c_idx, val in enumerate(row):
                table.cell(r_idx, c_idx).text = val
    buf = io.BytesIO()
    document.save(buf)
    return buf.getvalue()


class TestSkillExtractionAndNormalization(unittest.TestCase):
    """Verify curated skill dictionary, aliases, and false-positive boundaries."""

    def test_aliases_and_deduplication(self) -> None:
        text = "Experienced with Python, python, js, postgres, k8s, C++, and REST APIs."
        skills = extract_skills(text)
        self.assertEqual(
            skills,
            ["C++", "JavaScript", "Kubernetes", "PostgreSQL", "Python", "REST API"],
        )
        self.assertEqual(normalize_skill_name("js"), "JavaScript")
        self.assertEqual(normalize_skill_name("sklearn"), "Scikit-learn")

    def test_boundary_prevents_substring_false_positives(self) -> None:
        text = "Digital marketing specialist using JavaScript and NoSQL."
        skills = extract_skills(text)
        self.assertIn("JavaScript", skills)
        self.assertNotIn("Java", skills)
        self.assertNotIn("Git", skills)
        self.assertNotIn("SQL", skills)


class TestResumeValidationAndParsing(unittest.TestCase):
    """Verify PDF/DOCX extraction, error handling, and privacy logging."""

    def test_valid_pdf_parses_and_does_not_log_resume_text(self) -> None:
        secret_pii = "john.doe.private@example.com 9876543210"
        pdf_bytes = _build_pdf_bytes(
            f"Candidate: {secret_pii}\nSkills: Python, SQLite, Docker, FastAPI"
        )
        with self.assertLogs("src.resume.parser", level=logging.INFO) as log_ctx:
            profile = parse_resume("sample_resume.pdf", pdf_bytes)

        self.assertTrue(profile.is_valid)
        self.assertEqual(profile.parse_status, "success")
        self.assertEqual(profile.file_type, "pdf")
        self.assertEqual(
            profile.skills,
            ["Docker", "FastAPI", "Python", "SQLite"],
        )
        joined_logs = "\n".join(log_ctx.output)
        self.assertNotIn(secret_pii, joined_logs)
        self.assertNotIn("Candidate:", joined_logs)

    def test_valid_docx_extracts_paragraphs_and_tables(self) -> None:
        docx_bytes = _build_docx_bytes(
            paragraphs=["Backend Developer with Python and Pytest."],
            table_rows=[["Database", "PostgreSQL"], ["Cloud", "AWS"]],
        )
        profile = parse_resume("resume.docx", docx_bytes)
        self.assertTrue(profile.is_valid)
        self.assertEqual(profile.file_type, "docx")
        self.assertEqual(
            profile.skills,
            ["AWS", "PostgreSQL", "Pytest", "Python"],
        )

    def test_scanned_image_only_pdf_returns_actionable_message(self) -> None:
        blank_pdf = _build_pdf_bytes(text=None)
        profile = parse_resume("scanned.pdf", blank_pdf)
        self.assertFalse(profile.is_valid)
        self.assertEqual(profile.parse_status, "scanned_pdf")
        self.assertIn("selectable text", (profile.error_message or "").lower())

    def test_encrypted_pdf_returns_actionable_message(self) -> None:
        encrypted = _build_pdf_bytes("Python SQL", encrypt_pw="secret123")
        profile = parse_resume("locked.pdf", encrypted)
        self.assertFalse(profile.is_valid)
        self.assertEqual(profile.parse_status, "encrypted_pdf")
        self.assertIn("encrypted", (profile.error_message or "").lower())

    def test_invalid_oversized_empty_and_corrupt_files(self) -> None:
        self.assertEqual(parse_resume("notes.txt", b"Python").parse_status, "invalid_file")
        self.assertEqual(parse_resume("empty.pdf", b"").parse_status, "empty")
        self.assertEqual(
            parse_resume("big.pdf", b"%PDF-1.4" + b"0" * (2 * 1024 * 1024), max_size_mb=1.0).parse_status,
            "invalid_file",
        )
        self.assertEqual(parse_resume("fake.pdf", b"not a pdf").parse_status, "invalid_file")
        self.assertEqual(parse_resume("fake.docx", b"not a zip").parse_status, "invalid_file")
        self.assertEqual(
            parse_resume("corrupt.pdf", b"%PDF-1.4 broken-stream").parse_status,
            "corrupt_file",
        )
        self.assertEqual(
            parse_resume("corrupt.docx", b"PK\x03\x04broken-zip").parse_status,
            "corrupt_file",
        )

    def test_ten_mb_upload_limit_config_and_validation(self) -> None:
        cfg_toml = tomllib.loads(
            (PROJECT_ROOT / ".streamlit" / "config.toml").read_text(encoding="utf-8")
        )
        self.assertEqual(cfg_toml.get("server", {}).get("maxUploadSize"), 10)
        self.assertEqual(load_configuration()["max_resume_size_mb"], "10")

        # Valid PDF under 10 MB (> 5 MB legacy limit) succeeds under default 10 MB limit
        six_mb_pdf = _build_pdf_bytes("Python FastAPI") + (b"\n%" + b"0" * (6 * 1024 * 1024))
        ok_profile = parse_resume("large_valid.pdf", six_mb_pdf)
        self.assertTrue(ok_profile.is_valid)

        # File strictly over 10 MB fails backend validation cleanly
        over_ten_mb = b"%PDF-1.4" + (b"0" * (10 * 1024 * 1024 + 100))
        too_big = parse_resume("too_big.pdf", over_ten_mb)
        self.assertFalse(too_big.is_valid)
        self.assertEqual(too_big.parse_status, "invalid_file")
        self.assertIn("10 MB", too_big.error_message or "")


class TestResumeAnalysisUIIntegration(unittest.TestCase):
    """Verify Resume Analysis UI renders structured sections and clear state."""

    def test_resume_analysis_ui_renders_parsed_sections_and_clear(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = str(Path(tmp) / "resume_ui.db")
            with patch.dict(os.environ, {"DATABASE_PATH": db_path}, clear=False):
                at = AppTest.from_file(
                    str(PROJECT_ROOT / "pages" / "resume_analysis.py"), default_timeout=10
                )
                at.session_state["resume_profile"] = ResumeProfile(
                    filename="demo.pdf",
                    file_type="pdf",
                    file_size_bytes=2048,
                    extracted_text="Python FastAPI SQLite",
                    skills=["FastAPI", "Python", "SQLite"],
                    parse_status="success",
                    page_count=1,
                    char_count=21,
                    candidate_name="Aarav Sharma",
                    target_role="Software Engineer",
                    experience_summary="2+ years experience",
                )
                at.run()
                self.assertFalse(at.exception)
                rendered = "\n".join(md.value for md in at.markdown)
                self.assertIn("Supported formats: PDF, DOCX | Maximum file size: 10 MB", rendered)
                self.assertIn("Resume Analyzed", rendered)
                self.assertIn("Personal Information", rendered)
                self.assertIn("Technical Skills", rendered)
                self.assertIn("FastAPI", rendered)
                self.assertIn("Python", rendered)

                at.button("resume_clear_btn").click().run()
                self.assertFalse(at.exception)
                cleared = "\n".join(md.value for md in at.markdown)
                self.assertNotIn("Resume Analyzed", cleared)


if __name__ == "__main__":
    unittest.main()
