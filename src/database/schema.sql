-- JobLens AI — Phase 3 SQLite Job Cache Schema
-- Stores only normalized job metadata for providers with permitted caching.
-- Never store API credentials or personal user data here.

CREATE TABLE IF NOT EXISTS cache_queries (
    search_key TEXT PRIMARY KEY,
    query TEXT NOT NULL,
    location TEXT NOT NULL,
    provider TEXT NOT NULL,
    fetched_at TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    result_count INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS jobs_cache (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id TEXT NOT NULL,
    provider TEXT NOT NULL,
    title TEXT NOT NULL,
    company TEXT NOT NULL DEFAULT '',
    location TEXT NOT NULL DEFAULT '',
    description TEXT NOT NULL DEFAULT '',
    job_type TEXT NOT NULL DEFAULT '',
    salary_min REAL,
    salary_max REAL,
    posted_date TEXT NOT NULL DEFAULT '',
    job_url TEXT NOT NULL DEFAULT '',
    fetched_at TEXT NOT NULL,
    UNIQUE(provider, job_id)
);

CREATE TABLE IF NOT EXISTS cache_query_jobs (
    search_key TEXT NOT NULL,
    provider TEXT NOT NULL,
    job_id TEXT NOT NULL,
    position INTEGER NOT NULL,
    PRIMARY KEY (search_key, provider, job_id),
    FOREIGN KEY (search_key) REFERENCES cache_queries(search_key) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_jobs_cache_provider_job_id
    ON jobs_cache(provider, job_id);

CREATE INDEX IF NOT EXISTS idx_cache_queries_expires_at
    ON cache_queries(expires_at);
