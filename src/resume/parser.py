"""Resume upload validation and PDF/DOCX text extraction."""

from __future__ import annotations

import io
import logging
import re
import zipfile
from pathlib import Path

import docx
import pymupdf
from docx.opc.exceptions import PackageNotFoundError

from src.resume.profile import ResumeProfile
from src.resume.skill_extractor import extract_skills

logger = logging.getLogger(__name__)

SUPPORTED_EXTENSIONS = {".pdf", ".docx"}
_PDF_SIGNATURE = b"%PDF"
_ZIP_SIGNATURES = (b"PK\x03\x04", b"PK\x05\x06")
_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_YEARS_EXP_RE = re.compile(r"\b(\d{1,2}\+?\s*(?:years?|yrs?)\s*(?:of\s+)?experience)\b", re.IGNORECASE)

_SECTION_HEADERS: dict[str, tuple[str, ...]] = {
    "summary": (
        "summary",
        "professional summary",
        "career summary",
        "profile",
        "objective",
        "career objective",
        "about me",
    ),
    "experience": (
        "experience",
        "work experience",
        "professional experience",
        "employment",
        "employment history",
        "internship",
        "internships",
        "projects",
    ),
    "education": (
        "education",
        "academic",
        "academic background",
        "educational qualifications",
        "qualifications",
        "degree",
    ),
    "skills": ("skills", "technical skills", "core competencies", "technologies"),
}


def _extract_structured_sections(text: str) -> dict[str, object]:
    """Extract only explicitly present resume sections without fabricating fields."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    email_match = _EMAIL_RE.search(text)
    candidate_email = email_match.group(0) if email_match else ""

    candidate_name = ""
    if lines:
        first_line = lines[0]
        if (
            len(first_line.split()) <= 5
            and "@" not in first_line
            and not any(ch.isdigit() for ch in first_line)
            and ":" not in first_line
        ):
            candidate_name = first_line

    target_role = ""
    for line in lines[:10]:
        lower = line.lower()
        if lower.startswith(("target role:", "role:", "title:", "position:", "designation:")):
            target_role = line.split(":", 1)[1].strip()
            break

    exp_match = _YEARS_EXP_RE.search(text)
    if exp_match:
        experience_summary = exp_match.group(1)
    elif re.search(r"\bfresher\b|\bentry[- ]level\b", text, re.IGNORECASE):
        experience_summary = "Fresher / Entry-level"
    else:
        experience_summary = ""

    sections: dict[str, list[str]] = {"summary": [], "experience": [], "education": []}
    current_section: str | None = None

    for line in lines:
        if ":" in line:
            prefix, remainder = line.split(":", 1)
            prefix_norm = prefix.strip().lower()
            remainder_clean = remainder.strip()
        else:
            prefix_norm = line.rstrip(":").strip().lower()
            remainder_clean = ""

        matched_heading = None
        for sec_name, aliases in _SECTION_HEADERS.items():
            if prefix_norm in aliases:
                matched_heading = sec_name
                break
        if matched_heading is not None:
            current_section = matched_heading if matched_heading in sections else None
            if current_section is not None and remainder_clean and len(sections[current_section]) < 8:
                sections[current_section].append(remainder_clean)
            continue
        if current_section is not None and len(sections[current_section]) < 8:
            cleaned_line = line.lstrip("•-* ").strip()
            if cleaned_line:
                sections[current_section].append(cleaned_line)

    return {
        "candidate_name": candidate_name,
        "candidate_email": candidate_email,
        "target_role": target_role,
        "experience_summary": experience_summary,
        "professional_summary": " ".join(sections["summary"]),
        "work_experience": sections["experience"],
        "education": sections["education"],
    }


def _clean_extracted_text(text: str) -> str:
    lines = [line.strip() for line in text.splitlines()]
    non_empty = [line for line in lines if line]
    return "\n".join(non_empty)


def validate_resume_file(
    filename: str,
    raw_bytes: bytes,
    max_size_mb: float = 10.0,
) -> tuple[bool, str | None, str, str | None]:
    """Validate uploaded filename, extension, size, and binary signature.

    Returns ``(is_valid, file_type, parse_status, error_message)``.
    """
    safe_name = Path(filename or "").name
    ext = Path(safe_name).suffix.lower()

    if not safe_name or ext not in SUPPORTED_EXTENSIONS:
        return (
            False,
            None,
            "invalid_file",
            "Unsupported file type. Please upload a .pdf or .docx resume.",
        )

    if not raw_bytes:
        return (
            False,
            ext.lstrip("."),
            "empty",
            "The uploaded file is empty. Please upload a valid resume.",
        )

    max_bytes = int(max(0.1, max_size_mb) * 1024 * 1024)
    if len(raw_bytes) > max_bytes:
        return (
            False,
            ext.lstrip("."),
            "invalid_file",
            f"File size exceeds the {max_size_mb:g} MB limit.",
        )

    header = raw_bytes[:16].lstrip()
    if ext == ".pdf" and not header.startswith(_PDF_SIGNATURE):
        return (
            False,
            "pdf",
            "invalid_file",
            "Invalid PDF header. The file does not appear to be a valid PDF document.",
        )

    if ext == ".docx" and not raw_bytes.startswith(_ZIP_SIGNATURES):
        return (
            False,
            "docx",
            "invalid_file",
            "Invalid DOCX signature. The file does not appear to be a valid Word document.",
        )

    return True, ext.lstrip("."), "ok", None


def _parse_pdf_bytes(
    safe_name: str,
    raw_bytes: bytes,
) -> ResumeProfile:
    try:
        with pymupdf.open(stream=raw_bytes, filetype="pdf") as doc:
            if doc.needs_pass or doc.is_encrypted:
                return ResumeProfile(
                    filename=safe_name,
                    file_type="pdf",
                    file_size_bytes=len(raw_bytes),
                    parse_status="encrypted_pdf",
                    error_message=(
                        "This PDF is password-protected or encrypted. "
                        "Please upload an unlocked text-based PDF or DOCX file."
                    ),
                    page_count=doc.page_count,
                )

            page_texts: list[str] = []
            for page in doc:
                text = page.get_text("text") or ""
                if text.strip():
                    page_texts.append(text)

            combined = _clean_extracted_text("\n".join(page_texts))
            if not combined:
                return ResumeProfile(
                    filename=safe_name,
                    file_type="pdf",
                    file_size_bytes=len(raw_bytes),
                    parse_status="scanned_pdf",
                    error_message=(
                        "No selectable text was found in this PDF. It appears to be a "
                        "scanned or image-only PDF, and OCR is not enabled. Please "
                        "upload a text-based PDF or DOCX resume."
                    ),
                    page_count=doc.page_count,
                )

            skills = extract_skills(combined)
            structured = _extract_structured_sections(combined)
            return ResumeProfile(
                filename=safe_name,
                file_type="pdf",
                file_size_bytes=len(raw_bytes),
                extracted_text=combined,
                skills=skills,
                parse_status="success",
                page_count=doc.page_count,
                char_count=len(combined),
                candidate_name=str(structured["candidate_name"]),
                candidate_email=str(structured["candidate_email"]),
                target_role=str(structured["target_role"]),
                experience_summary=str(structured["experience_summary"]),
                professional_summary=str(structured["professional_summary"]),
                work_experience=list(structured["work_experience"]),
                education=list(structured["education"]),
            )
    except Exception:
        return ResumeProfile(
            filename=safe_name,
            file_type="pdf",
            file_size_bytes=len(raw_bytes),
            parse_status="corrupt_file",
            error_message=(
                "Could not read this PDF file. It may be corrupted or malformed."
            ),
        )


def _parse_docx_bytes(
    safe_name: str,
    raw_bytes: bytes,
) -> ResumeProfile:
    try:
        document = docx.Document(io.BytesIO(raw_bytes))
        chunks: list[str] = []

        for para in document.paragraphs:
            if para.text and para.text.strip():
                chunks.append(para.text.strip())

        for table in document.tables:
            for row in table.rows:
                row_cells = [
                    cell.text.strip()
                    for cell in row.cells
                    if cell.text and cell.text.strip()
                ]
                if row_cells:
                    chunks.append(" | ".join(row_cells))

        combined = _clean_extracted_text("\n".join(chunks))
        if not combined:
            return ResumeProfile(
                filename=safe_name,
                file_type="docx",
                file_size_bytes=len(raw_bytes),
                parse_status="empty",
                error_message="No readable text was found in this DOCX file.",
            )

        skills = extract_skills(combined)
        structured = _extract_structured_sections(combined)
        return ResumeProfile(
            filename=safe_name,
            file_type="docx",
            file_size_bytes=len(raw_bytes),
            extracted_text=combined,
            skills=skills,
            parse_status="success",
            char_count=len(combined),
            candidate_name=str(structured["candidate_name"]),
            candidate_email=str(structured["candidate_email"]),
            target_role=str(structured["target_role"]),
            experience_summary=str(structured["experience_summary"]),
            professional_summary=str(structured["professional_summary"]),
            work_experience=list(structured["work_experience"]),
            education=list(structured["education"]),
        )
    except (PackageNotFoundError, zipfile.BadZipFile, KeyError, ValueError, OSError):
        return ResumeProfile(
            filename=safe_name,
            file_type="docx",
            file_size_bytes=len(raw_bytes),
            parse_status="corrupt_file",
            error_message=(
                "Could not read this DOCX file. It may be corrupted or malformed."
            ),
        )


def parse_resume(
    filename: str,
    raw_bytes: bytes,
    max_size_mb: float = 10.0,
) -> ResumeProfile:
    """Validate and parse an uploaded PDF or DOCX resume in memory.

    Never writes uploaded bytes to disk and never logs resume text.
    """
    safe_name = Path(filename or "").name
    is_valid, file_type, status, error_message = validate_resume_file(
        safe_name, raw_bytes, max_size_mb=max_size_mb
    )
    if not is_valid:
        profile = ResumeProfile(
            filename=safe_name,
            file_type=file_type or "unknown",
            file_size_bytes=len(raw_bytes),
            parse_status=status,
            error_message=error_message,
        )
        logger.info("Resume validation rejected: %s", profile.safe_summary())
        return profile

    if file_type == "pdf":
        profile = _parse_pdf_bytes(safe_name, raw_bytes)
    else:
        profile = _parse_docx_bytes(safe_name, raw_bytes)

    logger.info("Resume parse completed: %s", profile.safe_summary())
    return profile
