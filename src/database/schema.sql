-- JobLens AI — SQLite Schema (Cache + User Library)
-- Cache tables (jobs_cache, cache_queries) remain logically separate from
-- user-library tables (saved_jobs). Never store API credentials or resume PII here.

CREATE TABLE IF NOT EXISTS schema_migrations (
    version INTEGER PRIMARY KEY,
    description TEXT NOT NULL,
    applied_at TEXT NOT NULL
);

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

CREATE TABLE IF NOT EXISTS saved_jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id TEXT NOT NULL,
    provider TEXT NOT NULL,
    title TEXT NOT NULL,
    company TEXT NOT NULL DEFAULT '',
    location TEXT NOT NULL DEFAULT '',
    job_type TEXT NOT NULL DEFAULT '',
    posted_date TEXT NOT NULL DEFAULT '',
    job_url TEXT NOT NULL DEFAULT '',
    data_status TEXT NOT NULL DEFAULT 'live',
    user_status TEXT NOT NULL DEFAULT 'Mark for Watch'
        CHECK(user_status IN ('Mark for Watch', 'Watching', 'Watched')),
    saved_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(provider, job_id)
);

CREATE INDEX IF NOT EXISTS idx_jobs_cache_provider_job_id
    ON jobs_cache(provider, job_id);

CREATE INDEX IF NOT EXISTS idx_cache_queries_expires_at
    ON cache_queries(expires_at);

CREATE INDEX IF NOT EXISTS idx_saved_jobs_status
    ON saved_jobs(user_status, saved_at DESC);

CREATE INDEX IF NOT EXISTS idx_saved_jobs_provider_job
    ON saved_jobs(provider, job_id);

CREATE TABLE IF NOT EXISTS resume_profiles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    content_hash TEXT NOT NULL UNIQUE,
    filename TEXT NOT NULL,
    file_type TEXT NOT NULL,
    file_size_bytes INTEGER NOT NULL,
    page_count INTEGER NOT NULL DEFAULT 0,
    char_count INTEGER NOT NULL DEFAULT 0,
    candidate_name TEXT NOT NULL DEFAULT '',
    candidate_email TEXT NOT NULL DEFAULT '',
    target_role TEXT NOT NULL DEFAULT '',
    experience_summary TEXT NOT NULL DEFAULT '',
    professional_summary TEXT NOT NULL DEFAULT '',
    work_experience_json TEXT NOT NULL DEFAULT '[]',
    education_json TEXT NOT NULL DEFAULT '[]',
    skills_json TEXT NOT NULL DEFAULT '[]',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS resume_skills (
    profile_id INTEGER NOT NULL,
    skill_name TEXT NOT NULL,
    PRIMARY KEY (profile_id, skill_name),
    FOREIGN KEY (profile_id) REFERENCES resume_profiles(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS search_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    query TEXT NOT NULL,
    location TEXT NOT NULL DEFAULT '',
    provider TEXT NOT NULL DEFAULT '',
    result_count INTEGER NOT NULL DEFAULT 0,
    data_status TEXT NOT NULL DEFAULT 'live',
    searched_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_resume_profiles_updated
    ON resume_profiles(updated_at DESC, id DESC);

CREATE INDEX IF NOT EXISTS idx_search_history_searched_at
    ON search_history(searched_at DESC, id DESC);
