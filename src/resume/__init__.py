"""Resume parsing and skill extraction package."""

from src.resume.parser import SUPPORTED_EXTENSIONS, parse_resume, validate_resume_file
from src.resume.profile import ResumeProfile
from src.resume.skill_extractor import (
    SKILL_DICTIONARY,
    extract_skills,
    normalize_skill_name,
)

__all__ = [
    "SKILL_DICTIONARY",
    "SUPPORTED_EXTENSIONS",
    "ResumeProfile",
    "extract_skills",
    "normalize_skill_name",
    "parse_resume",
    "validate_resume_file",
]
