"""Explainable job recommendation matching package."""

from src.matching.explanations import build_match_explanation
from src.matching.scorer import (
    SCORING_METHOD,
    RecommendationPreferences,
    RecommendationResult,
    recommend_jobs,
    score_job,
)

__all__ = [
    "SCORING_METHOD",
    "RecommendationPreferences",
    "RecommendationResult",
    "build_match_explanation",
    "recommend_jobs",
    "score_job",
]
