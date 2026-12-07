"""Human-readable match explanation builders."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from src.matching.scorer import RecommendationResult


def build_match_explanation(result: RecommendationResult) -> str:
    """Generate a transparent, truthful explanation for a recommendation score."""
    if result.insufficient_data:
        return (
            result.insufficient_reason
            or "Insufficient data to calculate a skill-overlap estimate."
        )

    total_job_skills = len(result.job_skills)
    matched_count = len(result.matched_skills)
    score_val = result.score if result.score is not None else 0.0

    parts: list[str] = [
        f"Matched {matched_count} of {total_job_skills} extracted job skill(s) "
        f"({score_val:.1f}% estimated skill overlap)."
    ]

    if result.matched_skills:
        parts.append(f"Matched: {', '.join(result.matched_skills)}.")
    if result.missing_skills:
        parts.append(f"Missing from resume: {', '.join(result.missing_skills)}.")

    signals: list[str] = []
    if result.title_match_ratio is not None and result.title_match_ratio > 0:
        signals.append(f"title alignment {result.title_match_ratio * 100:.0f}%")
    if result.experience_compatibility:
        signals.append(f"experience {result.experience_compatibility}")
    if result.location_match and result.job.location:
        signals.append(f"location matches '{result.job.location}'")
    if result.job_type_match and result.job.job_type:
        signals.append(f"job type matches '{result.job.job_type}'")
    if result.salary_disclosed:
        signals.append("salary details supplied")

    if signals:
        parts.append(f"Additional alignment: {'; '.join(signals)}.")

    return " ".join(parts)
