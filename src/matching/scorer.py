"""Explainable recommendation scoring and ranking engine."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Sequence

from src.matching.explanations import build_match_explanation
from src.providers.normalizer import NormalizedJob, utc_now_iso
from src.resume.skill_extractor import extract_skills, normalize_skill_name

SCORING_METHOD = "skill_overlap_v1"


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
    explanation: str = ""
    scoring_method: str = SCORING_METHOD
    generated_at: str = field(default_factory=utc_now_iso)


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
) -> RecommendationResult:
    """Score a single job against resume skills using deterministic skill overlap."""
    prefs = preferences or RecommendationPreferences()
    timestamp = generated_at or utc_now_iso()

    resume_set = _normalize_skill_set(resume_skills)
    job_text = f"{job.title}\n{job.description}".strip()
    job_skills = extract_skills(job_text)
    job_set = set(job_skills)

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
            generated_at=timestamp,
        )
        result.explanation = build_match_explanation(result)
        return result

    matched = sorted(resume_set & job_set)
    missing = sorted(job_set - resume_set)
    raw_score = (len(matched) / len(job_set)) * 100.0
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
        generated_at=timestamp,
    )
    result.explanation = build_match_explanation(result)
    return result


def recommend_jobs(
    resume_skills: Sequence[str],
    jobs: Sequence[NormalizedJob],
    preferences: RecommendationPreferences | None = None,
) -> list[RecommendationResult]:
    """Score and deterministically rank jobs against the parsed resume skills."""
    timestamp = utc_now_iso()
    scored = [
        score_job(
            resume_skills,
            job,
            preferences=preferences,
            generated_at=timestamp,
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
