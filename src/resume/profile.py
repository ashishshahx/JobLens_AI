"""In-memory resume profile data model for Phase 4."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


@dataclass(slots=True)
class ResumeProfile:
    """Normalized, in-memory representation of an uploaded resume.

    Original files and full extracted text are intentionally not persisted to
    SQLite or written to logs.
    """

    filename: str
    file_type: str
    file_size_bytes: int
    extracted_text: str = ""
    skills: list[str] = field(default_factory=list)
    parse_status: str = "empty"
    error_message: str | None = None
    page_count: int = 0
    char_count: int = 0
    created_at: str = field(default_factory=_utc_now_iso)

    @property
    def is_valid(self) -> bool:
        """Return True when text extraction succeeded."""
        return self.parse_status == "success"

    def safe_summary(self) -> dict[str, object]:
        """Return privacy-safe metadata suitable for logging (excludes resume text)."""
        return {
            "file_type": self.file_type,
            "file_size_bytes": self.file_size_bytes,
            "parse_status": self.parse_status,
            "page_count": self.page_count,
            "char_count": self.char_count,
            "skill_count": len(self.skills),
        }
