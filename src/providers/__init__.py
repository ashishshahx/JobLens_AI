"""Job search provider adapters and normalized job models."""

from src.providers.adzuna import AdzunaProvider
from src.providers.base import (
    BaseJobProvider,
    ProviderError,
    ProviderSearchResult,
    sanitize_secret_text,
)
from src.providers.jooble import JoobleProvider
from src.providers.normalizer import (
    NormalizedJob,
    normalize_adzuna_job,
    normalize_jooble_job,
    validate_job_url,
)

__all__ = [
    "AdzunaProvider",
    "BaseJobProvider",
    "JoobleProvider",
    "NormalizedJob",
    "ProviderError",
    "ProviderSearchResult",
    "normalize_adzuna_job",
    "normalize_jooble_job",
    "sanitize_secret_text",
    "validate_job_url",
]
