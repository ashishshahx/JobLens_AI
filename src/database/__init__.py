"""Database utilities and repositories for JobLens AI."""

from src.database.connection import (
    CURRENT_SCHEMA_VERSION,
    get_connection,
    initialize_database,
)
from src.database.saved_jobs_repo import (
    WATCHLIST_STATUSES,
    RepositoryResult,
    SavedJobRecord,
    SavedJobsRepository,
)

__all__ = [
    "CURRENT_SCHEMA_VERSION",
    "RepositoryResult",
    "SavedJobRecord",
    "SavedJobsRepository",
    "WATCHLIST_STATUSES",
    "get_connection",
    "initialize_database",
]
