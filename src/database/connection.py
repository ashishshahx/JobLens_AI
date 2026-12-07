"""SQLite database connection and schema initialization for JobLens AI."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator

SCHEMA_PATH = Path(__file__).resolve().with_name("schema.sql")
CURRENT_SCHEMA_VERSION = 3


@contextmanager
def get_connection(db_path: str | Path) -> Iterator[sqlite3.Connection]:
    """Yield a SQLite connection and always close it when exiting the context."""
    path = Path(db_path)
    if str(path) != ":memory:":
        path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path), timeout=10.0)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute("PRAGMA foreign_keys = ON;")
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def initialize_database(db_path: str | Path) -> None:
    """Initialize SQLite tables and record schema version if not already applied."""
    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    now_iso = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    with get_connection(db_path) as conn:
        conn.executescript(schema_sql)
        conn.execute(
            """
            INSERT OR IGNORE INTO schema_migrations (version, description, applied_at)
            VALUES (?, ?, ?)
            """,
            (
                CURRENT_SCHEMA_VERSION,
                "Job cache + saved_jobs + resume_profiles + search_history tables",
                now_iso,
            ),
        )
