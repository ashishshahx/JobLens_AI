"""Explainable recommendation scoring and ranking engine."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Sequence

from src.jobs.filters import extract_experience_label
from src.matching.explanations import build_match_explanation
from src.providers.normalizer import NormalizedJob, utc_now_iso
from src.resume.skill_extractor import extract_skills, normalize_skill_name

SCORING_METHOD = "skill_overlap_v1"
_ROLE_STOPWORDS = {"and", "or", "for", "the", "with", "in", "of", "at", "to", "a"}
_CANDIDATE_YEARS_RE = re.compile(r"\b(\d{1,2})\s*\+?\s*(?:years?|yrs?)\b", re.IGNORECASE)


@dataclass(slots=True)
class RecommendationPreferences:
    """Optional user preferences used for alignment explanations and tie-breaking."""

    preferred_location: str = ""
    preferred_job_type: str = "All"
    min_salary: float | None = None


@dataclass(slots=True)
class RecommendationResult:
    """Explainable recommendation output for a single normalized job."""

    job: NormalizedJob
    score: float | None
    matched_skills: list[str] = field(default_factory=list)
    missing_skills: list[str] = field(default_factory=list)
    job_skills: list[str] = field(default_factory=list)
    insufficient_data: bool = False
    insufficient_reason: str | None = None
    location_match: bool = False
    job_type_match: bool = False
    salary_disclosed: bool = False
    title_match_ratio: float | None = None
    experience_compatibility: str = ""
    explanation: str = ""
    scoring_method: str = SCORING_METHOD
    generated_at: str = field(default_factory=utc_now_iso)


def _compute_title_relevance(target_role: str, job_title: str) -> float | None:
    role_tokens = {
        tok
        for tok in re.findall(r"[a-z0-9+#]+", (target_role or "").lower())
        if len(tok) >= 2 and tok not in _ROLE_STOPWORDS
    }
    if not role_tokens:
        return None
    title_tokens = {
        tok
        for tok in re.findall(r"[a-z0-9+#]+", (job_title or "").lower())
        if len(tok) >= 2 and tok not in _ROLE_STOPWORDS
    }
    if not title_tokens:
        return 0.0
    return len(role_tokens & title_tokens) / len(role_tokens)


def _compute_experience_compatibility(
    experience_summary: str,
    job: NormalizedJob,
) -> tuple[float | None, str]:
    summary_lower = (experience_summary or "").strip().lower()
    job_exp = extract_experience_label(job)
    if not summary_lower or not job_exp:
        return None, ""

    if "fresher" in summary_lower or "entry" in summary_lower:
        cand_years = 0
    else:
        m = _CANDIDATE_YEARS_RE.search(summary_lower)
        if not m:
            return None, ""
        cand_years = int(m.group(1))

    bounds = {
        "Fresher": (0, 1),
        "0–1 years": (0, 1),
        "1–3 years": (1, 3),
        "3–5 years": (3, 5),
        "5+ years": (5, 30),
    }.get(job_exp)
    if bounds is None:
        return None, ""
    low, high = bounds
    if low <= cand_years <= high:
        return 1.0, "compatible"
    if abs(cand_years - low) <= 1 or abs(cand_years - high) <= 1:
        return 0.6, "close"
    return 0.2, "mismatch"


def _normalize_skill_set(skills: Sequence[str]) -> set[str]:
    normalized: set[str] = set()
    for skill in skills:
        canon = normalize_skill_name(skill)
        if canon:
            normalized.add(canon)
    return normalized


def score_job(
    resume_skills: Sequence[str],
    job: NormalizedJob,
    preferences: RecommendationPreferences | None = None,
    *,
    generated_at: str | None = None,
    target_role: str = "",
    experience_summary: str = "",
) -> RecommendationResult:
    """Score a single job against resume skills, title relevance, and experience."""
    prefs = preferences or RecommendationPreferences()
    timestamp = generated_at or utc_now_iso()

    resume_set = _normalize_skill_set(resume_skills)
    job_text = f"{job.title}\n{job.description}".strip()
    job_skills = extract_skills(job_text)
    job_set = set(job_skills)

    title_ratio = _compute_title_relevance(target_role, job.title)
    exp_score, exp_label = _compute_experience_compatibility(experience_summary, job)

    pref_loc = prefs.preferred_location.strip().lower()
    location_match = bool(pref_loc and pref_loc in job.location.lower())

    pref_type = prefs.preferred_job_type.strip().lower()
    job_type_match = bool(
        pref_type
        and pref_type != "all"
        and pref_type in job.job_type.lower()
    )
    salary_disclosed = job.salary_min is not None or job.salary_max is not None

    if not resume_set:
        result = RecommendationResult(
            job=job,
            score=None,
            job_skills=job_skills,
            insufficient_data=True,
            insufficient_reason="No skills detected in your resume profile.",
            location_match=location_match,
            job_type_match=job_type_match,
            salary_disclosed=salary_disclosed,
            title_match_ratio=title_ratio,
            experience_compatibility=exp_label,
            generated_at=timestamp,
        )
        result.explanation = build_match_explanation(result)
        return result

    if not job_set:
        result = RecommendationResult(
            job=job,
            score=None,
            job_skills=[],
            insufficient_data=True,
            insufficient_reason=(
                "Insufficient job description: no recognizable skills could be extracted."
            ),
            location_match=location_match,
            job_type_match=job_type_match,
            salary_disclosed=salary_disclosed,
            title_match_ratio=title_ratio,
            experience_compatibility=exp_label,
            generated_at=timestamp,
        )
        result.explanation = build_match_explanation(result)
        return result

    matched = sorted(resume_set & job_set)
    missing = sorted(job_set - resume_set)
    skill_ratio = len(matched) / len(job_set)

    weighted_sum = 0.75 * skill_ratio
    total_weight = 0.75
    if title_ratio is not None:
        weighted_sum += 0.15 * title_ratio
        total_weight += 0.15
    if exp_score is not None:
        weighted_sum += 0.10 * exp_score
        total_weight += 0.10

    raw_score = (weighted_sum / total_weight) * 100.0
    capped_score = round(min(100.0, max(0.0, raw_score)), 1)

    result = RecommendationResult(
        job=job,
        score=capped_score,
        matched_skills=matched,
        missing_skills=missing,
        job_skills=job_skills,
        insufficient_data=False,
        location_match=location_match,
        job_type_match=job_type_match,
        salary_disclosed=salary_disclosed,
        title_match_ratio=title_ratio,
        experience_compatibility=exp_label,
        generated_at=timestamp,
    )
    result.explanation = build_match_explanation(result)
    return result


def recommend_jobs(
    resume_skills: Sequence[str],
    jobs: Sequence[NormalizedJob],
    preferences: RecommendationPreferences | None = None,
    *,
    target_role: str = "",
    experience_summary: str = "",
) -> list[RecommendationResult]:
    """Score and deterministically rank jobs against the parsed resume profile."""
    timestamp = utc_now_iso()
    scored = [
        score_job(
            resume_skills,
            job,
            preferences=preferences,
            generated_at=timestamp,
            target_role=target_role,
            experience_summary=experience_summary,
        )
        for job in jobs
    ]

    def _sort_key(item: RecommendationResult) -> tuple:
        return (
            1 if item.insufficient_data else 0,
            -(item.score if item.score is not None else -1.0),
            -len(item.matched_skills),
            0 if item.location_match else 1,
            0 if item.job_type_match else 1,
            0 if item.salary_disclosed else 1,
            item.job.title.lower(),
            item.job.job_id,
        )

    return sorted(scored, key=_sort_key)
