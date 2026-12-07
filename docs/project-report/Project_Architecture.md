# JobLens AI — Project Architecture

**Evidence Basis:** Inspected source code in `app.py`, `pages/*.py`, `src/**/*.py`, `.streamlit/config.toml`, and `src/database/schema.sql`.  
**Last Verified:** 2026-12-08

---

## 1. Architectural Pattern

JobLens AI is implemented as a **monolithic, modular Python + Streamlit web application** backed by a **local SQLite database** and **REST API provider adapters**. There is no separate REST backend server (no Flask or FastAPI service); Streamlit runs the UI layer (`app.py`, `pages/*.py`) and directly invokes modular Python domain services (`src/*`) within the same Python process.

---

## 2. System Architecture Diagram

```mermaid
flowchart TD
    User["User (Desktop Browser)"] --> UI["Streamlit UI Layer\napp.py + pages/home, job_search, resume_analysis, recommendations\nsrc/ui/ (components, icons, navigation, styles, tokens)"]

    UI --> Config["src/config/settings.py\n(.env + .streamlit/config.toml)"]
    UI --> SearchSvc["src/services/job_search.py\nOrchestration, Deduplication, Fallback"]
    UI --> Filters["src/jobs/filters.py\nClient-side Filtering & Experience Labels"]
    UI --> ResumePkg["src/resume/\nparser.py (PyMuPDF, python-docx) + skill_extractor.py"]
    UI --> Matching["src/matching/\nscorer.py + explanations.py"]
    UI --> DB["src/database/\nSavedJobsRepository, ResumeProfileRepository,\nSearchHistoryRepository, connection.py"]

    SearchSvc --> Cache["src/jobs/cache_service.py\nPolicy-Gated SQLite TTL Cache"]
    SearchSvc --> Jooble["src/providers/jooble.py\nJooble REST API (POST)"]
    SearchSvc --> Adzuna["src/providers/adzuna.py\nAdzuna REST API (GET)"]
    Jooble --> Normalizer["src/providers/normalizer.py\nNormalizedJob & URL Validation"]
    Adzuna --> Normalizer

    Cache --> SQLite[("SQLite DB\ndata/job_lens.db\nSchema v3")]
    DB --> SQLite
```

---

## 3. Data Flow Diagrams

### 3.1 Job Search Data Flow
```mermaid
flowchart LR
    A["User enters Keyword, Location, Page"] --> B["pages/job_search.py\nValidate query (1..120 chars)"]
    B --> C["src/services/job_search.py\nCheck Policy-Permitted Cache"]
    C -- "Cache Miss / Disabled (Jooble)" --> D["JoobleProvider.search_jobs()\nPOST in.jooble.org/api/{key}"]
    D -- "Timeout / HTTP Error" --> E["Fallback: AdzunaProvider (if configured)\nor Stale Cache (if permitted)"]
    D -- "HTTP 200 JSON" --> F["normalize_jooble_job() + validate_job_url()\n+ _deduplicate_jobs()"]
    F --> G["st.session_state.last_search_response\n+ SearchHistoryRepository.record_search()"]
    G --> H["apply_job_filters() + _sort_jobs()\nRender SaaS Job Cards & Job Details"]
```

### 3.2 Resume Analysis Data Flow
```mermaid
flowchart LR
    U["User uploads PDF / DOCX\n(<= 10 MB Streamlit limit)"] --> V["validate_resume_file()\nExt, Empty, <=10MB, %PDF/PK Header"]
    V -- "Invalid" --> Err["ResumeProfile(is_valid=False)\nShow Error Banner (Not Persisted)"]
    V -- "Valid" --> Ex["_parse_pdf_bytes() (PyMuPDF)\nor _parse_docx_bytes() (python-docx)"]
    Ex -- "Encrypted / Scanned / Corrupt" --> Err
    Ex -- "Text Extracted" --> S["extract_skills() + _extract_structured_sections()"]
    S --> P["ResumeProfile\nStored in st.session_state.resume_profile"]
    P --> Repo["ResumeProfileRepository.save_profile()\nSHA-256 content_hash Upsert -> SQLite"]
```

### 3.3 Job Recommendation Data Flow
```mermaid
flowchart LR
    L["Page Load: pages/recommendations.py"] --> Check{"Profile in\nsession_state?"}
    Check -- "No" --> Load["ResumeProfileRepository.get_latest_profile()\nfrom SQLite"]
    Check -- "Yes" --> Jobs{"Jobs in\nlast_search_response?"}
    Load --> Jobs
    Jobs -- "Missing" --> Empty["Empty State + Go to Job Search CTA"]
    Jobs -- "Available" --> Score["recommend_jobs()\nSkill Overlap + Title Relevance + Experience Compatibility"]
    Score --> Rank["Deterministic Sort +\nbuild_match_explanation()"]
    Rank --> Render["Render Ranked Cards with % Match,\nMatched/Missing Pills, Details & Apply"]
```

---

## 4. Verified SQLite Database Schema (`data/job_lens.db`, Schema v3)

Inspected directly from `src/database/schema.sql` and `PRAGMA` output against `data/job_lens.db`:

| Table | Purpose | Primary Key / Unique Constraints | Foreign Keys / Indexes |
|---|---|---|---|
| `schema_migrations` | Tracks applied schema versions (`version = 2, 3`) | `version INTEGER PRIMARY KEY` | None |
| `cache_queries` | Stores normalized cache query metadata (`fetched_at`, `expires_at`, `result_count`) | `search_key TEXT PRIMARY KEY` | Index: `idx_cache_queries_expires_at` |
| `jobs_cache` | Normalized cached job records for policy-permitted providers | `id INTEGER PRIMARY KEY AUTOINCREMENT`, `UNIQUE(provider, job_id)` | Index: `idx_jobs_cache_provider_job_id` |
| `cache_query_jobs` | Ordered join table linking cached queries to cached jobs | `PRIMARY KEY (search_key, provider, job_id)` | FK `search_key` -> `cache_queries(search_key) ON DELETE CASCADE` |
| `saved_jobs` | User-saved job snapshots + watchlist status (`Mark for Watch`, `Watching`, `Watched`) | `id INTEGER PRIMARY KEY AUTOINCREMENT`, `UNIQUE(provider, job_id)`, `CHECK(user_status IN (...))` | Indexes: `idx_saved_jobs_status`, `idx_saved_jobs_provider_job` |
| `resume_profiles` | Analyzed resume metadata, section summaries, JSON lists (never stores raw bytes/full text) | `id INTEGER PRIMARY KEY AUTOINCREMENT`, `content_hash TEXT NOT NULL UNIQUE` | Index: `idx_resume_profiles_updated` |
| `resume_skills` | Normalized canonical skills extracted per analyzed resume profile | `PRIMARY KEY (profile_id, skill_name)` | FK `profile_id` -> `resume_profiles(id) ON DELETE CASCADE` |
| `search_history` | Non-PII history of executed manual job searches (retained up to 25 newest rows) | `id INTEGER PRIMARY KEY AUTOINCREMENT` | Index: `idx_search_history_searched_at` |

### Database Entity-Relationship Diagram

```mermaid
erDiagram
    cache_queries ||--o{ cache_query_jobs : "maps"
    jobs_cache ||--o{ cache_query_jobs : "referenced_by_provider_job"
    resume_profiles ||--o{ resume_skills : "has"

    cache_queries {
        TEXT search_key PK
        TEXT query
        TEXT location
        TEXT provider
        TEXT fetched_at
        TEXT expires_at
        INTEGER result_count
    }
    jobs_cache {
        INTEGER id PK
        TEXT job_id
        TEXT provider
        TEXT title
        TEXT company
        TEXT location
        TEXT description
        TEXT job_type
        REAL salary_min
        REAL salary_max
        TEXT posted_date
        TEXT job_url
        TEXT fetched_at
    }
    cache_query_jobs {
        TEXT search_key PK,FK
        TEXT provider PK
        TEXT job_id PK
        INTEGER position
    }
    saved_jobs {
        INTEGER id PK
        TEXT job_id
        TEXT provider
        TEXT title
        TEXT company
        TEXT location
        TEXT job_type
        TEXT posted_date
        TEXT job_url
        TEXT data_status
        TEXT user_status
        TEXT saved_at
        TEXT updated_at
    }
    resume_profiles {
        INTEGER id PK
        TEXT content_hash UK
        TEXT filename
        TEXT file_type
        INTEGER file_size_bytes
        INTEGER page_count
        INTEGER char_count
        TEXT candidate_name
        TEXT candidate_email
        TEXT target_role
        TEXT experience_summary
        TEXT professional_summary
        TEXT work_experience_json
        TEXT education_json
        TEXT skills_json
        TEXT created_at
        TEXT updated_at
    }
    resume_skills {
        INTEGER profile_id PK,FK
        TEXT skill_name PK
    }
    search_history {
        INTEGER id PK
        TEXT query
        TEXT location
        TEXT provider
        INTEGER result_count
        TEXT data_status
        TEXT searched_at
    }
```
