# JobLens AI — Final Project Report

**Document Type:** Academic / College Project Technical Report  
**Application Name:** JobLens AI  
**Version Observed:** `0.6.0-phase6` (`src/config/settings.py`, UI/Integration Complete Baseline)  
**Verification Date:** 2026-12-08  
**Verification Standard:** Evidence-based documentation of implemented code, database schema, API integrations, and executed tests.

---

## Chapter 1 — Cover Page

| Project Attribute | Verified Value |
|---|---|
| **Project Title** | JobLens AI — Job Discovery & Explainable Resume-Based Job Recommendation System |
| **Application Entry Point** | `app.py` (Streamlit multi-page application) |
| **Core Stack** | Python `3.12.16`, Streamlit `1.68.0`, SQLite 3 (`sqlite3`), PyMuPDF `2.2`, `python-docx==1.2.0`, `requests==2.34.2` |
| **Active Job API** | Jooble REST API (`https://in.jooble.org/api`) — Verified Live; Adzuna REST API — Implemented, Unconfigured |
| **Database File** | `data/job_lens.db` (Schema Version `3`) |
| **Supporting Documents** | `Project_Technology_Stack.md`, `Project_Requirements.md`, `Project_Architecture.md`, `Testing_Report.md` |

> **Manual Confirmation Note:** Student names, roll numbers, faculty guide name, department, and institution name should be filled into the Cover Page prior to final college submission.

---

## Chapter 2 — Project Abstract

**JobLens AI** is a Python and Streamlit web application built as a college project to assist students, fresh graduates, and early-career job seekers with job search and resume-to-job compatibility analysis. The application combines two core workflows inside a unified four-page desktop SaaS interface (**Home**, **Job Search**, **Resume Analysis**, and **Recommendations**):

1. **Manual Job Discovery & Bookmarking:** Users search external job listings via the Jooble REST API (with an implemented Adzuna adapter as secondary fallback), apply client-side filters (employment type, inferred experience range, location, and disclosed annual salary), inspect full job descriptions inside the application, redirect safely to the original external application URL, and persist saved vacancies with watchlist tracking statuses (`Mark for Watch`, `Watching`, `Watched`) in SQLite.
2. **Resume Analysis & Explainable Matching:** Users upload text-based `.pdf` or `.docx` resumes (up to `10 MB`). The backend validates file extensions, sizes, and binary signatures before extracting text strictly in memory via PyMuPDF and `python-docx`. A boundary-aware skill dictionary (`53` canonical technical and domain skills with aliases) and section parser extract candidate metadata, skills, experience, and education. A deterministic, transparent scoring engine (`skill_overlap_v1`) ranks loaded job vacancies using skill overlap (`75%` weight when profile role/experience context is available; `100%` otherwise), target role title relevance (`15%`), and experience compatibility (`10%`), displaying matched and missing skills clearly as heuristic estimates.

---

## Chapter 3 — Introduction

Job discovery for students and entry-level engineers typically involves switching between disconnected job boards, manually scanning lengthy descriptions for technical requirements, and tracking interesting listings without consistent organization. **JobLens AI** centralizes job searching, resume inspection, transparent compatibility scoring, and local job bookmarking in a single browser-accessible Streamlit application.

Rather than relying on opaque black-box predictions or unauthorized web scraping, JobLens AI uses:
- Authorized REST API integration (Jooble live; Adzuna adapter ready when credentials are supplied).
- Privacy-conscious in-memory parsing of text-based PDF and DOCX resumes without saving raw resume files to disk or SQLite.
- Rule-based, fully inspectable skill extraction and weighted overlap scoring so users can see the exact matched and missing skills behind every score.

---

## Chapter 4 — Problem Statement

### 4.1 General Domain Challenges
1. **Fragmented Job Search:** Candidates spend excessive time repeating searches across platforms and comparing titles, locations, and employment types manually.
2. **Skill-to-Requirement Mismatch:** Freshers and early-career applicants struggle to gauge how closely their resume skills align with role requirements before applying.
3. **Opaque Scoring & Lost Tracking:** Generic portals rarely explain why a vacancy matches a resume, and candidates lose track of reviewed listings across browser sessions.

### 4.2 Specific Problems Addressed by Implementation
The implemented codebase specifically addresses:
- **Normalized multi-field search & filtering** via `JoobleProvider` + `AdzunaProvider` + `NormalizedJob` (`src/providers/`) and `apply_job_filters()` (`src/jobs/filters.py`).
- **Validated PDF/DOCX text & skill extraction** up to `10 MB` with error handling for encrypted, scanned/image-only, empty, and corrupt uploads (`src/resume/parser.py`, `src/resume/skill_extractor.py`).
- **Explainable matching & missing-skill breakdown** (`src/matching/scorer.py`, `src/matching/explanations.py`).
- **Local persistence across restarts** in SQLite (`src/database/saved_jobs_repo.py`, `src/database/resume_repo.py`).

---

## Chapter 5 — Project Objectives

1. Provide a clean, consistent four-page desktop web interface built on Streamlit (`app.py`, `pages/*.py`, `assets/styles/theme.css`).
2. Integrate external job provider APIs cleanly using a pluggable adapter interface (`BaseJobProvider`) with `15s` timeouts, URL validation, secret redaction, pagination, and listing deduplication.
3. Support validated PDF and DOCX resume upload (capped at `10 MB`) with in-memory text extraction and deterministic extraction of canonical skills and explicit resume sections.
4. Compute deterministic, explainable match percentages combining skill overlap, target role relevance, and experience compatibility without inventing missing fields or hiring guarantees.
5. Persist saved jobs (`Mark for Watch`, `Watching`, `Watched`), analyzed resume profiles/skills, and recent search history reliably in SQLite (`data/job_lens.db`).
6. Validate behavior through automated unit tests, `AppTest` UI integration tests, and live API smoke checks.

---

## Chapter 6 — Project Scope

| Scope Category | Implemented (`VERIFIED`) | Not Implemented / Out of Scope (`NOT IMPLEMENTED`) |
|---|---|---|
| **UI & Navigation** | 4-page desktop SaaS shell (`Home`, `Job Search`, `Resume Analysis`, `Recommendations`) | Separate mobile-responsive layout (desktop/laptop presentation scope); legacy `Settings`/`Dashboard`/`Demo Mode` views removed |
| **Job Search** | Live Jooble API (`in.jooble.org`), pagination, deduplication, Adzuna adapter (`UNCONFIGURED`), client filters & sorting | JSearch (`ADR-004` deferred), automated HTML scraping (LinkedIn/Naukri), auto-apply bots |
| **Resume Processing** | `.pdf` (`PyMuPDF`) & `.docx` (`python-docx`) <= `10 MB`, `53`-skill dictionary, regex/section parser | OCR for image-only/scanned PDFs, `spaCy` NER models, raw binary resume archiving |
| **Recommendations** | Deterministic weighted heuristic (`skill_overlap_v1`: skill overlap + title relevance + experience compatibility) | Supervised ML/LLM classifiers, salary prediction, hiring probability claims |
| **Persistence** | Local SQLite v3 (`saved_jobs`, `resume_profiles`, `resume_skills`, `search_history`, policy cache tables) | Multi-user accounts, authentication/login, cloud database (PostgreSQL) |

---

## Chapter 7 — Existing System

Traditional job portals (general job boards and manual spreadsheet tracking) suffer from the following observed limitations addressed by JobLens AI:
- Users must read full job postings manually to identify whether required technologies overlap with their resume.
- Saved jobs and resume skill breakdowns remain siloed across separate tools rather than connected to a transparent match calculation.
- Unvalidated or aggressive aggregator scraping violates platform terms and breaks frequently, whereas un-redacted API integrations risk leaking keys in logs or exceptions.

---

## Chapter 8 — Proposed System

JobLens AI implements an integrated local web workspace built around clear separation of concerns:
- **Truthful Provenance:** External job listings carry explicit `LIVE`, `CACHED`, or `STALE` status indicators, fetched timestamps, and original `http`/`https` source URLs. Unavailable fields (e.g., undisclosed salary bounds or company names) show honest fallbacks (`"Not provided"`) rather than fabricated values.
- **Privacy-First Resume Persistence:** Original uploaded PDF/DOCX bytes are parsed in RAM and never written to disk or SQLite; only structured analysis summaries, non-binary metadata, and normalized skill names persist in SQLite (`resume_profiles` & `resume_skills`, deduplicated by `content_hash`), and error/runtime logs only emit `ResumeProfile.safe_summary()`.
- **Explainable Matching:** Users inspect the exact list of **Matched** and **Missing** skills plus alignment notes (title match, experience match, location match) beside every recommended job.

---

## Chapter 9 — Functional Requirements

All requirements below were verified directly against source files in `app.py`, `pages/`, and `src/`.

| ID | Requirement | Implemented Behavior & Source Evidence | Verification Status |
|---|---|---|---|
| **FR-01** | Four-Page Navigation | `st.navigation` mounts Home, Job Search, Resume Analysis, Recommendations (`app.py`, `src/ui/navigation.py`) | `VERIFIED` |
| **FR-02** | Manual Job Search | Validates query (`1–120` chars), queries Jooble (`POST`), deduplicates listings, supports pagination (`pages/job_search.py`, `src/services/job_search.py`) | `VERIFIED` (Jooble Live); `PARTIALLY VERIFIED` (Adzuna mocked) |
| **FR-03** | Job Filtering & Sorting | Multi-select Job Type, Experience, Location, Annual Salary threshold, Clear All, and sorting (`src/jobs/filters.py`) | `VERIFIED` |
| **FR-04** | Job Details Inspection | In-app view showing full description, experience, salary, posted date, source, and missing-field fallbacks (`render_job_details()` in `src/ui/components.py`) | `VERIFIED` |
| **FR-05** | External Application Redirect | Validates `http`/`https` host via `validate_job_url()` and opens original URL via `st.link_button`; disables if unavailable | `VERIFIED` (DOM/AppTest); Interactive click `NOT VERIFIED` |
| **FR-06** | Saved Jobs Watchlist | Save/remove jobs in SQLite (`UNIQUE(provider, job_id)`), update `Mark for Watch`/`Watching`/`Watched` (`src/database/saved_jobs_repo.py`) | `VERIFIED` |
| **FR-07** | Resume Upload (`10 MB` Cap) | Accepts `.pdf`/`.docx`, enforces `maxUploadSize = 10` in `.streamlit/config.toml` and `max_size_mb=10.0` in backend (`src/resume/parser.py`) | `VERIFIED` |
| **FR-08** | PDF & DOCX Text Extraction | Extracts selectable PDF text (`pymupdf`) and DOCX paragraphs/tables (`python-docx`); handles encrypted/scanned/corrupt/empty files cleanly | `VERIFIED` |
| **FR-09** | Skills & Section Extraction | Normalizes 53 canonical skills (`src/resume/skill_extractor.py`) and extracts explicit candidate info, summary, experience, education (`_extract_structured_sections`) | `VERIFIED` |
| **FR-10** | Resume Profile Persistence | Persists analyzed profile & skills in SQLite (`resume_profiles`, `resume_skills`) for reload across restarts, plus `Clear Resume` (`src/database/resume_repo.py`) | `VERIFIED` |
| **FR-11** | Job Recommendation Ranking | Computes deterministic match percentage & explanation (`src/matching/scorer.py`, `pages/recommendations.py`); displays empty/low-overlap states cleanly | `VERIFIED` |
| **FR-12** | Policy-Gated Cache & Search History | Caches results only for policy-permitted providers (`DEFAULT_PROVIDER_CACHE_POLICIES` disables Jooble DB caching); logs recent searches in `search_history` | `VERIFIED` |

---

## Chapter 10 — Non-Functional Requirements

| ID | Category | Implemented Controls & Measured Observations | Status |
|---|---|---|---|
| **NFR-01** | **Security** | `.env` gitignored; `sanitize_secret_text()` redacts Jooble API path tokens and Adzuna query params; parameterized `?` SQL queries used across all repositories | `VERIFIED` |
| **NFR-02** | **Privacy** | Zero raw resume bytes written to disk/DB; `ResumeProfile.safe_summary()` logs only non-PII counts (`file_type`, `file_size_bytes`, `char_count`, `skill_count`) | `VERIFIED` |
| **NFR-03** | **Validation** | Extension whitelist (`pdf`, `docx`), `%PDF` / `PK` signature checks, `10 MB` size gate, `120`-char query cap, `http`/`https` URL filter | `VERIFIED` |
| **NFR-04** | **Reliability & Fault Handling** | `15s` request timeout; structured `ProviderError` & `RepositoryResult` objects ensure API/DB failures render inline error banners rather than tracebacks | `VERIFIED` |
| **NFR-05** | **Usability** | Consistent `#6C3CF0`/`#F8F9FD` design tokens (`Inter`, `40px` buttons/inputs, equal card grids, centered empty states) optimized for desktop/laptop | `VERIFIED` (`AppTest`); Visual browser check `NOT VERIFIED` |
| **NFR-06** | **Performance** | `unittest` suite (`54` tests) completes in `11.389s`; compiled Python skill regexes cached at module import (`_SKILL_PATTERNS`); SQLite indexed | `VERIFIED` (No formal load benchmark performed) |
| **NFR-07** | **Maintainability** | Modular separation across `pages/`, `src/ui/`, `src/providers/`, `src/jobs/`, `src/resume/`, `src/matching/`, `src/database/` | `VERIFIED` |

---

## Chapter 11 — Technology Stack

Summarized from `requirements.txt` and verified `.venv` inspection (full detail in `Project_Technology_Stack.md`):

| Layer | Technology & Version | Role in Codebase | Verification |
|---|---|---|---|
| Language | Python `3.12.16` | Application, services, tests | `VERIFIED` |
| Frontend UI | Streamlit `1.68.0` | `app.py`, `pages/*.py`, `st.navigation`, forms & widgets | `VERIFIED` |
| Design System | Custom CSS3 (`Inter`), inline Lucide SVGs | `assets/styles/theme.css`, `src/ui/tokens.py`, `src/ui/icons.py` | `VERIFIED` |
| HTTP Client | `requests==2.34.2` | REST calls in `JoobleProvider` & `AdzunaProvider` | `VERIFIED` |
| Config | `python-dotenv==1.2.4`, `tomllib` | Loads `.env` (`settings.py`) and `.streamlit/config.toml` | `VERIFIED` |
| PDF Extraction | PyMuPDF (`pymupdf==2.2`) | In-memory PDF parsing (`_parse_pdf_bytes`) | `VERIFIED` |
| DOCX Extraction | `python-docx==1.2.0` | In-memory DOCX paragraph/table parsing (`_parse_docx_bytes`) | `VERIFIED` |
| Database | SQLite 3 (`sqlite3`) | Local DB `data/job_lens.db` (Schema v3) | `VERIFIED` |
| Testing | `unittest`, `unittest.mock`, `AppTest` | `tests/unit/test_phase1_ui.py` – `test_phase6_library.py` | `VERIFIED` |

*Note:* Planned/optional libraries noted in baseline documentation (`plotly`, `scikit-learn`, `spacy`, `pytest`, OCR) are **not installed** and **not implemented** in runtime code.

---

## Chapter 12 — System Requirements

### 12.1 Software Requirements (Verified Local Environment)
- **Operating System:** Windows 10/11 (verified on Windows) or macOS/Linux.
- **Python Runtime:** Python `3.12` (verified on `.venv` Python `3.12.16`; `PyMuPDF`/`streamlit` wheel availability verified on 3.12).
- **Dependencies:** `requirements.txt` (`streamlit==1.68.0`, `python-dotenv==1.2.4`, `requests==2.34.2`, `pymupdf==2.2`, `python-docx==1.2.0`).
- **Browser:** Modern desktop web browser (Chrome / Edge / Firefox) for viewing `http://localhost:8501`.
- **Network & API Key:** Internet connection + Jooble API key (`JOOBLE_API_KEY` in `.env`) for live job searches.

### 12.2 Hardware Requirements
- Standard student laptop or desktop capable of running Python 3.12 and a web browser (`~100 MB` disk space for `.venv` + dependencies and SQLite database; standard RAM for browser + lightweight Streamlit server). *(Specific minimum CPU/RAM thresholds were not formally benchmarked — `Not Verified`.)*

---

## Chapter 13 — System Architecture

JobLens AI follows a **layered, single-process Streamlit + Python modular architecture** (detailed in `Project_Architecture.md`). Presentation code (`app.py`, `pages/*.py`, `src/ui/`) delegates domain logic to Python modules under `src/`:
- **Configuration Layer:** `src/config/settings.py`
- **Service Orchestration Layer:** `src/services/job_search.py`
- **Provider & Normalization Layer:** `src/providers/` (`base.py`, `jooble.py`, `adzuna.py`, `normalizer.py`)
- **Job Filtering & Policy Cache Layer:** `src/jobs/` (`filters.py`, `cache_service.py`)
- **Resume & Matching Layer:** `src/resume/` (`parser.py`, `profile.py`, `skill_extractor.py`) and `src/matching/` (`scorer.py`, `explanations.py`)
- **SQLite Persistence Layer:** `src/database/` (`connection.py`, `schema.sql`, `saved_jobs_repo.py`, `resume_repo.py`)

```mermaid
flowchart TB
    Browser["Desktop Web Browser"] --> App["Streamlit Entry Point (app.py)\nst.navigation: Home | Job Search | Resume Analysis | Recommendations"]
    App --> UI["UI Components & Design System\nsrc/ui/* + assets/styles/theme.css"]
    App --> Services["Application Services\nsrc/services/job_search.py\nsrc/jobs/filters.py"]
    App --> Resume["Resume Pipeline\nsrc/resume/parser.py + skill_extractor.py"]
    App --> Match["Matching Engine\nsrc/matching/scorer.py + explanations.py"]
    Services --> Providers["Provider Adapters\nJoobleProvider (Live) | AdzunaProvider (Ready)"]
    Services --> Cache["JobCacheService\n(Policy-Gated TTL Cache)"]
    App --> Repos["SQLite Repositories\nSavedJobsRepository | ResumeProfileRepository | SearchHistoryRepository"]
    Cache --> DB[("data/job_lens.db\nSQLite Schema v3")]
    Repos --> DB
```

---

## Chapter 14 — Data Flow Diagrams

### 14.1 Level-0 Context DFD
```mermaid
flowchart LR
    User(["Job Seeker"]) -- "Search Query, Filters, Pagination, PDF/DOCX Resume, Save/Status Actions" --> System["JobLens AI\n(Streamlit + Python System)"]
    System -- "Job Cards, Full Details, Parsed Skills/Sections, Ranked Recommendations, Errors" --> User
    System -- "POST Search JSON (Keywords, Location, Page)" --> Jooble["Jooble REST API"]
    Jooble -- "JSON Listings + URLs" --> System
    System <--> LocalDB[("SQLite DB\nSaved Jobs, Profiles, History, Cache")]
```

### 14.2 Core Workflow Data Flows
- **Job Search:** `pages/job_search.py` validates input (`1–120` chars) -> `search_jobs()` checks policy-permitted cache (`Jooble` cache disabled by policy) -> `JoobleProvider.search_jobs()` posts JSON -> `normalize_jooble_job()` + `validate_job_url()` + `_deduplicate_jobs()` -> stored in `st.session_state["last_search_response"]` and logged in `search_history` -> filtered by `apply_job_filters()` and rendered via `render_saas_job_card()`.
- **Resume Analysis:** `st.file_uploader` (`maxUploadSize = 10` MB) -> `parse_resume()` validates extension, size (`<= 10 MB`), empty bytes, binary header -> PyMuPDF / `python-docx` extracts text in memory -> `extract_skills()` + `_extract_structured_sections()` builds `ResumeProfile` -> `ResumeProfileRepository.save_profile()` persists non-binary profile + normalized `resume_skills` keyed by `content_hash`.
- **Recommendations:** `pages/recommendations.py` loads `st.session_state["resume_profile"]` (falling back to `ResumeProfileRepository.get_latest_profile()` after restart) + `st.session_state["last_search_response"].jobs` -> `recommend_jobs()` evaluates skill overlap, target role title overlap, and experience compatibility -> `build_match_explanation()` formats reasons -> sorted cards rendered with `% Match` chips.

---

## Chapter 15 — Database Design

Database implementation lives in `src/database/schema.sql`, `src/database/connection.py`, `src/database/saved_jobs_repo.py`, and `src/database/resume_repo.py` targeting `data/job_lens.db` (Schema Version `3`, verified via `PRAGMA table_info` / `foreign_key_list` / `index_list`).

### Tables Summary
1. **`schema_migrations` (`version` PK, `description`, `applied_at`):** Tracks applied schema versions (`2`, `3`).
2. **`saved_jobs` (`id` PK, `job_id`, `provider`, `title`, `company`, `location`, `job_type`, `posted_date`, `job_url`, `data_status`, `user_status`, `saved_at`, `updated_at`):** Enforces `UNIQUE(provider, job_id)` and `CHECK(user_status IN ('Mark for Watch', 'Watching', 'Watched'))`. Indexed by `(user_status, saved_at DESC)` and `(provider, job_id)`.
3. **`resume_profiles` (`id` PK, `content_hash` UNIQUE, `filename`, `file_type`, `file_size_bytes`, `page_count`, `char_count`, `candidate_name`, `candidate_email`, `target_role`, `experience_summary`, `professional_summary`, `work_experience_json`, `education_json`, `skills_json`, `created_at`, `updated_at`):** Stores structured parsed fields without raw binary file content or full raw resume text. Indexed by `(updated_at DESC, id DESC)`.
4. **`resume_skills` (`profile_id` PK/FK, `skill_name` PK):** Normalized canonical skills linked via `FOREIGN KEY (profile_id) REFERENCES resume_profiles(id) ON DELETE CASCADE`.
5. **`search_history` (`id` PK, `query`, `location`, `provider`, `result_count`, `data_status`, `searched_at`):** Keeps the 25 most recent search executions. Indexed by `(searched_at DESC, id DESC)`.
6. **`cache_queries`, `jobs_cache`, `cache_query_jobs`:** Policy-gated cache schema (present and verified via unit tests with permitted overrides; empty during Jooble live runs because `DEFAULT_PROVIDER_CACHE_POLICIES["Jooble"].permitted == False`).

*(ER Diagram is included in `docs/project-report/Project_Architecture.md`.)*

---

## Chapter 16 — Module Description

| Module Path | Key Symbols | Responsibility |
|---|---|---|
| `app.py` | `main()`, `load_configuration()`, `get_health_status()` | Configures page metadata (`wide`, expanded sidebar) and runs 4-page `st.navigation`. |
| `pages/home.py` | `render()` | Renders welcome hero banner, equal-height CTA action cards (`Explore Jobs →`, `Upload Resume →`), 4-card Key Features grid, and About card. |
| `pages/job_search.py` | `render()`, `_render_saved_jobs_view()`, `_clear_all_filters()`, `_sort_jobs()` | Handles manual search form, live/cached/stale search state, filters, sorting, pagination, `Saved Jobs` toggle, job details view, and watchlist updates. |
| `pages/resume_analysis.py` | `render()`, `_render_analysis_results()` | Renders `10 MB` PDF/DOCX uploader, validates & parses resumes, saves/clears `ResumeProfileRepository`, and shows structured sections + info cards. |
| `pages/recommendations.py` | `render()` | Loads profile (session or SQLite), handles empty/no-job/low-overlap states, invokes `recommend_jobs()`, renders ranked match cards and details. |
| `src/ui/` | `tokens.py`, `styles.py`, `icons.py`, `navigation.py`, `components.py` | Centralized lavender SaaS CSS system, inline Lucide SVGs, session state init, reusable cards (`render_saas_job_card`, `render_job_details`, `render_empty_state`, `render_feature_cards_grid`). |
| `src/config/settings.py` | `load_configuration()`, `load_provider_credentials()`, `get_provider_config_status()` | Reads non-secret settings (`MAX_RESUME_SIZE_MB=10`) and server-side API credentials from `.env`. |
| `src/providers/` | `BaseJobProvider`, `JoobleProvider`, `AdzunaProvider`, `NormalizedJob`, `sanitize_secret_text()` | Adapter interface, HTTP execution, error classification (`ProviderError`), HTML stripping, URL scheme validation. |
| `src/jobs/` | `apply_job_filters()`, `get_available_filter_options()`, `extract_experience_label()`, `JobCacheService` | Client-side filtering, experience regex inference, and policy-aware SQLite TTL cache. |
| `src/services/job_search.py` | `search_jobs()`, `_deduplicate_jobs()`, `build_configured_providers()`, `JobSearchResponse` | Coordinates cache check, provider priority/fallback, result deduplication, and sanitized error reporting. |
| `src/resume/` | `parse_resume()`, `validate_resume_file()`, `extract_skills()`, `normalize_skill_name()`, `ResumeProfile` | In-memory PDF/DOCX validation, extraction, privacy summary (`safe_summary()`), and skill canonicalization. |
| `src/matching/` | `score_job()`, `recommend_jobs()`, `build_match_explanation()`, `RecommendationResult` | Multi-criteria deterministic scoring and transparent matched/missing explanation generation. |
| `src/database/` | `get_connection()`, `initialize_database()`, `SavedJobsRepository`, `ResumeProfileRepository`, `SearchHistoryRepository` | Parameterized SQLite connection management, schema migrations, and crash-safe repository results. |

---

## Chapter 17 — Implementation Details

Key implementation engineering decisions observed in code:
1. **Rerun-Safe Search & Upload Execution:** API calls on `pages/job_search.py` execute strictly inside `if submitted:` or explicit pagination button handlers (`search_next_page_btn` / `search_prev_page_btn`), preventing duplicate Jooble quota consumption when users toggle filters, sort order, or `View Details →`. Similarly, `pages/resume_analysis.py` compares `(uploaded.name, len(raw_bytes))` against `existing` `ResumeProfile` so Streamlit reruns do not re-parse or duplicate database writes.
2. **HTML/Markdown Safety:** User-sourced fields and extracted text are sanitized via `html.escape()` before inclusion in custom HTML card templates; `_compact_html()` collapses multi-line indentation so CommonMark never leaks literal closing `</div>` tags.
3. **Database Error Containment:** Every repository method initializes missing schemas safely (`initialize_database`), executes parameterized `?` SQL inside transactional `with get_connection(...)` blocks, catches `sqlite3.Error`, and returns structured `RepositoryResult` objects (`ok`, `data`, `error_message`).

---

## Chapter 18 — API Integrations

| Property | Jooble (`src/providers/jooble.py`) | Adzuna (`src/providers/adzuna.py`) | JSearch |
|---|---|---|---|
| **Role** | Primary Job Provider | Secondary / Fallback Provider | Deferred (`ADR-004`) |
| **Endpoint** | `POST {JOOBLE_API_BASE_URL}/{JOOBLE_API_KEY}` (default `https://in.jooble.org/api`) | `GET https://api.adzuna.com/v1/api/jobs/{country}/search/{page}` (default `in`) | Not Implemented |
| **Auth Method** | API key embedded in URL path (`JOOBLE_API_KEY`) | Query parameters (`ADZUNA_APP_ID`, `ADZUNA_APP_KEY`) | — |
| **Parameters** | JSON body: `keywords`, `location`, `page`, `ResultOnPage` (`1..50`) | Query params: `app_id`, `app_key`, `what`, `where`, `results_per_page` (`1..50`) | — |
| **Normalized Fields** | `title`, `company`, `location`, `snippet`->`description`, `type`, `updated`->`posted_date`, `link`->`job_url`, `id` (`salary_min`/`max` left `None`) | `title`, `company.display_name`, `location.display_name`, `description`, `contract_time`/`type`, `salary_min`/`max`, `created`, `redirect_url`, `id` | — |
| **Error & Quota Handling** | `15s` timeout, HTTP `401`/`403` auth error, `429` rate limit, `5xx`, invalid JSON, `sanitize_secret_text()` redaction | Same structured `ProviderError` & `sanitize_secret_text()` redaction | — |
| **SQLite Caching Policy** | Disabled (`DEFAULT_PROVIDER_CACHE_POLICIES["Jooble"].permitted = False`) per provider terms | Disabled by default until live account terms verified | — |
| **Verification Status** | **`VERIFIED` (Live + Mocked)** — Live smoke test returned `20` India results | **`PARTIALLY VERIFIED`** — Code & mocked unit/fallback tests pass; live API call `Not Verified` (no credentials) | **`NOT IMPLEMENTED`** |

---

## Chapter 19 — Resume Processing Methodology

Implemented in `src/resume/parser.py` and `src/resume/skill_extractor.py`:
1. **Multi-Layer Validation (`validate_resume_file`):**
   - Server upload limit configured in `.streamlit/config.toml` (`[server] maxUploadSize = 10`).
   - Backend checks filename presence, extension in `{".pdf", ".docx"}`, non-empty bytes, size `<= max_size_mb * 1024 * 1024` (default `10.0 MB`), and magic-byte signatures (`%PDF` for PDF; `PK\x03\x04` or `PK\x05\x06` ZIP signature for DOCX).
2. **Text Extraction:**
   - **PDF (`_parse_pdf_bytes`):** Opens byte stream directly in memory via `pymupdf.open(stream=raw_bytes, filetype="pdf")`. Checks `doc.needs_pass` / `doc.is_encrypted` (returns `encrypted_pdf`). Extracts selectable text per page via `page.get_text("text")`. Empty extracted text triggers `scanned_pdf` explaining OCR is not enabled.
   - **DOCX (`_parse_docx_bytes`):** Loads `io.BytesIO(raw_bytes)` via `docx.Document`, extracts non-empty paragraph text and `" | "`-joined table rows, returning `corrupt_file` on malformed archives.
3. **Structured Profile & Skills Extraction:**
   - `_extract_structured_sections()` extracts regex-matched email (`_EMAIL_RE`), explicit target role headers (`Target Role:`, `Role:`, etc.), experience duration (`_YEARS_EXP_RE` or `"Fresher / Entry-level"`), plausible first-line candidate name, and section bullets under recognized headers (`Summary`, `Experience`/`Projects`, `Education`). Absent sections remain empty rather than fabricated.
   - `extract_skills()` scans text against `53` compiled regex patterns in `SKILL_DICTIONARY` using negative lookbehind/lookahead token boundaries (`(?<![A-Za-z0-9_+#])` / `(?![A-Za-z0-9_+#])`) so `"Java"` does not falsely match `"JavaScript"` and `"SQL"` does not falsely match `"NoSQL"`.

---

## Chapter 20 — Job Recommendation Methodology

Implemented in `src/matching/scorer.py` (`SCORING_METHOD = "skill_overlap_v1"`) and `src/matching/explanations.py` (**not an ML model** — deterministic multi-criteria weighted scoring):

1. **Skill Normalization & Extraction:**
   - Candidate skills and job text (`f"{job.title}\n{job.description}"`) are normalized via `extract_skills()` / `normalize_skill_name()` into deduplicated canonical sets $R$ and $J$.
   - Insufficient data guard: if $R = \emptyset$ or $J = \emptyset$, `score` is `None` (`insufficient_data = True`) with an explicit explanation rather than a misleading numeric score.
2. **Scoring Formula (`score_job`):**
   - **Skill Overlap Ratio:** $S_{\text{skill}} = \frac{|R \cap J|}{|J|}$ (base weight $w_{\text{skill}} = 0.75$).
   - **Title Relevance ($S_{\text{title}} \in [0, 1]$, weight $w_{\text{title}} = 0.15$ when `target_role` is present):** Fraction of non-stopword tokens in `target_role` appearing in `job.title`.
   - **Experience Compatibility ($S_{\text{exp}} \in \{1.0, 0.6, 0.2\}$, weight $w_{\text{exp}} = 0.10$ when both `experience_summary` and `extract_experience_label(job)` exist):** `1.0` (`compatible`) if candidate years fall inside the job band, `0.6` (`close`) if within 1 year, `0.2` (`mismatch`) otherwise.
   - **Normalized Weighted Score:**
     $$\text{Score} = \text{round}\!\left(\frac{0.75\,S_{\text{skill}} + w_{\text{title}} S_{\text{title}} + w_{\text{exp}} S_{\text{exp}}}{0.75 + w_{\text{title}} + w_{\text{exp}}} \times 100,\; 1\right)$$
     When neither `target_role` nor `experience_summary` is provided, $w_{\text{title}} = w_{\text{exp}} = 0$ and the score simplifies cleanly to pure skill-overlap percentage $\frac{|R \cap J|}{|J|} \times 100$.
3. **Deterministic Ranking (`recommend_jobs`):**
   Sorts by: (1) valid score before insufficient-data records, (2) descending score, (3) descending matched skill count, (4) location match, (5) job type match, (6) disclosed salary, (7) alphabetical title, and (8) `job_id`.
4. **Explainability (`build_match_explanation`):**
   Produces exact matched count (`"Matched X of Y extracted job skill(s)"`), matched skills list, missing skills list, and active alignment signals. The UI explicitly labels results as heuristic skill-overlap estimates rather than hiring probabilities.

---

## Chapter 21 — User Interface Description

Built in `app.py`, `pages/*.py`, `src/ui/*`, `.streamlit/config.toml`, and `assets/styles/theme.css` for desktop/laptop presentation (`252px` expanded sidebar, `1160px` max content container, `Inter` typography, `#6C3CF0` primary purple, `#F8F9FD` surface, `#FFFFFF` cards, `#E7E5F0` borders, inline Lucide SVGs):

1. **Home (`pages/home.py`):** Gradient welcome hero banner with clean inline SVG illustration, equal-dimension primary CTA cards (**Search Jobs** and **Upload Your Resume**), equal-height 4-column **Key Features** CSS grid, and **About JobLens AI** summary card.
2. **Job Search (`pages/job_search.py`):** Search bar card (role/keywords, location, Search button), `Search Results` / `Saved Jobs (N)` radio toggle, left **Filters** panel (`Job Type`, `Experience`, `Location`, `Salary`, `Clear All`), `Found N Jobs` + `Sort by`, SaaS job cards (`View Details →`, `Apply`, `Save`/`Saved ✓`), full details screen, pagination bar, and empty state (`Start Your Job Search`).
3. **Resume Analysis (`pages/resume_analysis.py`):** Centered `.pdf`/`.docx` upload card displaying `"Supported formats: PDF, DOCX | Maximum file size: 10 MB"`, 3-column bottom info grid, actionable failure banners, and structured 2-column analysis cards (**Personal Information**, **Professional Summary**, **Education**, **Technical Skills**, **Work Experience**) plus in-memory text preview expander.
4. **Recommendations (`pages/recommendations.py`):** Missing-resume empty state (`Your Recommendations Are Waiting` + `Analyze My Resume`), **Your Profile Summary** + **Top Skills** pill banner, **Recommended Jobs (N)** ranked SaaS cards with green (`>= 60%`) or purple `% Match` chips, matched/missing skill chips, and details/apply/save actions.

---

## Chapter 22 — Software Testing

Testing relies on Python's built-in `unittest` suite, `unittest.mock`, and Streamlit's headless `streamlit.testing.v1.AppTest` runner (`tests/unit/`), supplemented by bytecode compilation (`compileall`), live HTTP probing of the Streamlit server, and a deliberate live Jooble + synthetic PDF end-to-end check. Routine UI and failure-path tests mock provider HTTP sessions to avoid consuming Jooble's daily quota (`100` req/day).

---

## Chapter 23 — Test Cases and Results

Full breakdown is maintained in `docs/project-report/Testing_Report.md`. Summary of latest verified execution (`2026-12-08`):

- **Total Automated Unit & `AppTest` Tests Run:** `54`
- **Passed:** `54` (`100.0%`) in `11.389s`
- **Failed / Errors:** `0` (`0.0%`)
- **Modules Covered:**
  - `test_phase1_ui.py` (`6` passed): Config health, 4-page navigation, Home CTAs, clean HTML/CSS grid assertions, search error states.
  - `test_phase2_providers.py` (`14` passed): Jooble/Adzuna adapters, URL safety, secret redaction, fallback priority, listing deduplication, UI search rendering.
  - `test_phase3.py` (`10` passed): Cache policies, expiration/stale fallback, filter combinations, job details, next/previous pagination.
  - `test_phase4_resume.py` (`9` passed): PDF/DOCX extraction, `10 MB` `.streamlit/config.toml` & backend validation (`6 MB` pass, `>10 MB` reject), encrypted/scanned/corrupt/empty/invalid-extension errors, boundary-safe skill extraction, non-PII logging.
  - `test_phase5_matching.py` (`9` passed): `100%`/`50%`/`0%` overlap, alias deduplication, insufficient data, tie-breakers, target role & experience criteria, persisted profile reload & low-overlap banner.
  - `test_phase6_library.py` (`6` passed): Saved jobs watchlist CRUD/restart persistence, `ResumeProfileRepository` save/deduplication/restart retrieval/clear, `SearchHistoryRepository`, privacy schema isolation (no `raw_bytes` or `extracted_text` columns), DB corruption error handling, Saved Jobs UI view.
- **Live Integration Checks Verified:**
  - `compileall` exited `0` across `app.py`, `src/`, `pages/`, and `tests/`.
  - `data/job_lens.db` upgraded cleanly to Schema v3 (`9` tables, migrations `2` & `3`).
  - Live Jooble API query (`"Python Developer"`, `"Bengaluru"`) returned `20` live listings and ranked `20` recommendations against `data/sample_resume_synthetic.pdf` (`12` skills, top score `95.8%`).
  - Live `streamlit run app.py` returned HTTP `200 ok` on `/_stcore/health` and HTTP `200` on `/`.
- **Blocked / Not Verified Items:**
  - Live Adzuna search: `BLOCKED` (no `ADZUNA_APP_ID` / `ADZUNA_APP_KEY` configured).
  - Interactive visual Chrome/Edge desktop pixel inspection & external link click-through: `NOT TESTED` inside headless sandbox (`chrome_devtools` MCP unavailable).

---

## Chapter 24 — Installation and Execution Guide

Verified steps for Windows PowerShell (documented across `README.md`, `docs/Deployment.md`, and `docs/COLLEGE_DEMO_GUIDE.md`):

```powershell
# 1. Create and activate Python 3.12 virtual environment
python -m venv .venv
.venv\Scripts\Activate.ps1

# 2. Install pinned dependencies
python -m pip install --upgrade pip
pip install -r requirements.txt

# 3. Create local .env from template and configure Jooble API key
Copy-Item .env.example .env
# Edit .env to set JOOBLE_API_KEY=<your_india_jooble_key>
# Ensure MAX_RESUME_SIZE_MB=10 (matches .streamlit/config.toml maxUploadSize = 10)

# 4. Run automated verification tests (optional but recommended)
python -m unittest discover -s tests\unit -v

# 5. Launch the application (SQLite tables auto-initialize on use)
streamlit run app.py
```

**Troubleshooting Notes:**
- Use `.\.venv\Scripts\streamlit.exe run app.py` if multiple Python installations exist on Windows `PATH`.
- If `Job Search Unavailable` appears, verify `.env` contains a valid `JOOBLE_API_KEY` scoped to `https://in.jooble.org/api`.
- If a PDF upload fails with a scanned-PDF message, convert or export the resume as a text-based PDF or `.docx`.

---

## Chapter 25 — Security Considerations

1. **API Credential Protection:** API keys live only in `.env` (excluded by `.gitignore`), loaded server-side (`src/config/settings.py`), and never rendered in UI or saved to SQLite. `sanitize_secret_text()` masks `jooble.org/api/{key}` and Adzuna query credentials in error messages and logs.
2. **SQL Injection Prevention:** All database operations across `SavedJobsRepository`, `ResumeProfileRepository`, `SearchHistoryRepository`, and `JobCacheService` use parameterized `?` SQL bindings (`sqlite3`).
3. **XSS & Open Redirect Mitigation:** All dynamic strings interpolated into Streamlit HTML components pass through `html.escape()`, and all job application links pass `validate_job_url()`, permitting only `http`/`https` schemes with a valid `netloc`.
4. **Upload & PII Safeguards:** Uploaded files are validated by extension, binary header, and `10 MB` cap, processed in memory without executing file contents, and never logged (`ResumeProfile.safe_summary()` omits candidate PII and text).

---

## Chapter 26 — Project Limitations

### 26.1 Verified Limitations
1. **Single Live Job Provider Configured:** Only Jooble is live-tested with active credentials; Adzuna is implemented and mocked-tested but lacks local credentials (`NOT TESTED` live).
2. **No SQLite Job Caching for Jooble:** `DEFAULT_PROVIDER_CACHE_POLICIES["Jooble"].permitted` is `False` due to unclear public API retention terms, so live Jooble results persist only in session state unless explicitly saved to `saved_jobs`.
3. **Rule-Based Extraction & Dictionary Scope:** Only the `53` canonical skills (plus aliases) in `SKILL_DICTIONARY` and standard header formats in `_extract_structured_sections()` are recognized; unlisted tools or non-standard CV layouts are missed.
4. **No OCR for Image-Only PDFs:** Scanned PDFs cannot be parsed without an external OCR engine.
5. **Dual License on `pymupdf==2.2`:** AGPL-3.0 / Artifex Commercial license applies if redistributed commercially outside academic demos.
6. **Headless Sandbox Browser Gap:** Interactive visual layout and button click-through in Chrome/Edge were not executed inside the automated sandbox (`chrome_devtools` MCP unavailable).

### 26.2 Potential & Unimplemented Features
- No user accounts/authentication (single shared local SQLite file `data/job_lens.db`).
- Recommendations rank only the currently loaded job search pool (`st.session_state["last_search_response"]`) rather than indexing an autonomous background job database.
- Demo Mode sample data was removed in an earlier revision, so offline searches require an already-saved watchlist or cached permitted provider results.

---

## Chapter 27 — Future Scope

The following items represent realistic extensions **not currently implemented**:
1. **Live Adzuna & Additional Providers:** Enable Adzuna credentials and evaluate JSearch or other authorized regional APIs for multi-provider coverage.
2. **Optional OCR Support:** Integrate Tesseract/OCR fallback for scanned PDF resumes with user consent.
3. **Expanded NLP Skill Extraction:** Expand domain skill dictionaries or introduce optional semantic similarity / entity extraction models while preserving explainability.
4. **Multi-User Authentication & Cloud Persistence:** Add user sign-in and per-user profiles backed by PostgreSQL for multi-user deployment.
5. **Interactive Visual & Accessibility Testing:** Add automated Playwright/Selenium browser tests covering desktop visual regressions and live Apply links.

---

## Chapter 28 — Conclusion

JobLens AI delivers a functional, verifiable college-demonstration job discovery and resume-matching system implemented with Streamlit, modular Python services, SQLite Schema v3 persistence, PyMuPDF, `python-docx`, and the Jooble REST API. Every core workflow—from `10 MB`-validated PDF/DOCX resume parsing and persisted SQLite profiles to deduplicated live Jooble searches, multi-criteria filtering, transparent `Matched`/`Missing` recommendation scoring, and restart-safe saved-job watchlists—is backed by executable code and passes `54/54` automated unit/`AppTest` checks alongside live Jooble and Streamlit server verification.

---

## Chapter 29 — References and Technical Resources

1. Streamlit Documentation (`st.navigation`, `AppTest`, Server Config): https://docs.streamlit.io/
2. Jooble REST API Documentation: https://jooble.org/api/about and https://in.jooble.org/api/about
3. Adzuna Job Search Developer Portal: https://developer.adzuna.com/
4. PyMuPDF Documentation: https://pymupdf.readthedocs.io/
5. `python-docx` Documentation: https://python-docx.readthedocs.io/
6. Python Standard Library (`sqlite3`, `unittest`, `re`, `hashlib`, `urllib.parse`): https://docs.python.org/3.12/
7. Requests HTTP Library Documentation: https://requests.readthedocs.io/

---

## Chapter 30 — Appendix

### A. Complete Evidence Traceability Matrix

| Technical Claim | Source Evidence / Verification |
|---|---|
| `app.py` 4-page navigation | `app.py` (`main()`, `st.Page` for `home.py`, `job_search.py`, `resume_analysis.py`, `recommendations.py`), verified by `test_app_entrypoint_navigation_across_all_four_pages` |
| `10 MB` resume upload limit | `.streamlit/config.toml` (`maxUploadSize = 10`), `.env.example`/`.env` (`MAX_RESUME_SIZE_MB=10`), `src/config/settings.py`, `src/resume/parser.py`, verified by `test_ten_mb_upload_limit_config_and_validation` |
| In-memory PDF & DOCX parsing | `src/resume/parser.py` (`_parse_pdf_bytes`, `_parse_docx_bytes`), verified by `tests/unit/test_phase4_resume.py` & `data/sample_resume_synthetic.pdf` |
| Boundary-safe 53-skill dictionary | `src/resume/skill_extractor.py` (`SKILL_DICTIONARY`, `_SKILL_PATTERNS`, `extract_skills`), verified by `test_boundary_prevents_substring_false_positives` |
| Live Jooble API integration | `src/providers/jooble.py` (`JoobleProvider.search_jobs`), verified by live call returning `20` India results & `tests/unit/test_phase2_providers.py` |
| Deterministic multi-criteria recommendations | `src/matching/scorer.py` (`score_job`, `recommend_jobs`) & `explanations.py`, verified by `tests/unit/test_phase5_matching.py` & live E2E top score `95.8%` |
| SQLite Schema v3 persistence | `src/database/schema.sql`, `connection.py`, `saved_jobs_repo.py`, `resume_repo.py`, verified by `PRAGMA` inspection on `data/job_lens.db` & `tests/unit/test_phase6_library.py` |
| Desktop lavender SaaS UI | `assets/styles/theme.css`, `src/ui/tokens.py`, `src/ui/components.py`, verified structurally by `test_home_markup_clean_and_grid_present` (browser pixel view `Not Verified`) |

### B. Repository File Inventory (Verified 2026-12-08)
- Root & Config: `app.py`, `requirements.txt`, `.streamlit/config.toml`, `.env.example`, `.gitignore`, `README.md`, `AGENTS.md`, `Development_Checklist.md`
- UI Pages & Styles: `pages/home.py`, `pages/job_search.py`, `pages/resume_analysis.py`, `pages/recommendations.py`, `assets/styles/theme.css`
- UI Components: `src/ui/__init__.py`, `components.py`, `icons.py`, `navigation.py`, `styles.py`, `tokens.py`
- Backend Modules: `src/config/settings.py`, `src/services/job_search.py`, `src/providers/` (`base.py`, `jooble.py`, `adzuna.py`, `normalizer.py`), `src/jobs/` (`filters.py`, `cache_service.py`), `src/resume/` (`parser.py`, `profile.py`, `skill_extractor.py`), `src/matching/` (`scorer.py`, `explanations.py`), `src/database/` (`connection.py`, `schema.sql`, `saved_jobs_repo.py`, `resume_repo.py`)
- Data & Tests: `data/job_lens.db`, `data/sample_resume_synthetic.pdf`, `tests/unit/test_phase1_ui.py` – `test_phase6_library.py`
- Documentation Suite: `docs/project-report/` (`Final_Project_Report.md`, `Project_Technology_Stack.md`, `Project_Requirements.md`, `Project_Architecture.md`, `Testing_Report.md`) alongside existing `docs/` design specs.
