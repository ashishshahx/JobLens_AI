# JobLens AI — Project Requirements Specification

**Evidence Basis:** Verified against `docs/Overview.md`, `docs/Requirements/PRD.md`, `Development_Checklist.md`, and live source code in `app.py`, `pages/`, and `src/`.  
**Last Verified:** 2026-12-08

---

## 1. Project Objectives

1. Simplify manual job search across roles and locations through a unified Streamlit web interface.
2. Connect to verified external job APIs (Jooble primary, Adzuna secondary adapter) and normalize heterogeneous schemas into one internal `NormalizedJob` model without fabricating missing fields.
3. Enable PDF and DOCX resume upload (up to `10 MB`), binary signature validation, in-memory text extraction, and dictionary-based skill identification.
4. Generate deterministic, explainable job recommendations comparing extracted skills, target role alignment, and experience compatibility, clearly labeled as assistive estimates rather than hiring predictions.
5. Support saving jobs to a local SQLite library with watchlist status tracking (`Mark for Watch`, `Watching`, `Watched`), plus persistent storage of analyzed resume profiles/skills and recent search history across restarts.
6. Redirect users to the original verified job application URL (`http`/`https`) without attempting automated job submission or unauthorized scraping.

---

## 2. Project Scope

### 2.1 In-Scope (Implemented & Verified)
- Four-page SaaS navigation shell (`Home`, `Job Search`, `Resume Analysis`, `Recommendations`).
- Live job search via Jooble REST API with validation, deduplication, `page` pagination, and `LIVE`/`CACHED`/`STALE` provenance labeling.
- Multi-criteria client-side filtering (keyword, location, employment type, experience level, annual salary threshold, sorting).
- Full in-app job details view and validated external `Apply Now` redirection.
- PDF (`PyMuPDF`) and DOCX (`python-docx`) validation (`<= 10 MB`), parsing, privacy-safe handling (no raw bytes/PII logged or saved), and structured section extraction.
- Multi-criteria deterministic job scoring (`skill_overlap_v1`) with `Matched` / `Missing` skill badges and human-readable explanations.
- SQLite persistence (`data/job_lens.db`, Schema v3) for saved jobs, analyzed resume profiles + skills, search history, and policy-gated job caching.

### 2.2 Out-of-Scope / Not Implemented
- Automated form submission / auto-apply to external job portals.
- Multi-user authentication, user accounts, or employer job posting portals.
- OCR for scanned/image-only PDF resumes (returns an actionable error explaining text-based PDF requirement).
- Machine learning / deep neural embeddings or paid generative AI resume rewriting.
- Automated scraping of restricted job boards (LinkedIn, Naukri, Indeed).
- Demo/sample job fallback data mode (explicitly removed from UI and backend in an earlier project revision).

---

## 3. Functional Requirements Traceability Matrix

| ID | Requirement | Description | Implementation Reference | Status |
|---|---|---|---|---|
| **FR-01** | Home & Navigation | Four-page sidebar navigation (`Home`, `Job Search`, `Resume Analysis`, `Recommendations`) with quick action entry cards. | `app.py`, `pages/home.py`, `src/ui/navigation.py` | Verified |
| **FR-02** | Manual Job Search | Search jobs by keyword/title (`1–120` chars), optional location, with pagination (`Previous`/`Next Page`) and result deduplication. | `pages/job_search.py`, `src/services/job_search.py`, `src/providers/jooble.py` | Verified (Jooble live); Partially Verified (Adzuna mocked only) |
| **FR-03** | Job Filtering & Sorting | Filter fetched listings by Job Type, Experience, Location, and Salary (when disclosed); sort by Relevance, Newest, or Salary. | `src/jobs/filters.py`, `pages/job_search.py` | Verified |
| **FR-04** | Job Details View | Display normalized job title, company, location, job type, experience label, salary (if present), posted date, full description, and source status without inventing missing values. | `src/ui/components.py` (`render_job_details`), `pages/job_search.py`, `pages/recommendations.py` | Verified |
| **FR-05** | External Apply Redirect | Open exact source-supplied URL (`http`/`https` validated); disable control if URL is missing/unsafe. | `src/providers/normalizer.py` (`validate_job_url`), `src/ui/components.py` (`st.link_button`) | Verified (DOM/AppTest; interactive browser click `Not Verified`) |
| **FR-06** | Saved Jobs & Watchlist | Save/remove jobs without duplicates (`UNIQUE(provider, job_id)`), update watchlist status (`Mark for Watch`, `Watching`, `Watched`), and persist across restarts. | `src/database/saved_jobs_repo.py`, `pages/job_search.py` (`_render_saved_jobs_view`) | Verified |
| **FR-07** | Resume Upload & 10 MB Limit | Accept `.pdf` and `.docx` up to `10 MB` enforced by Streamlit server config and independent backend validation. | `.streamlit/config.toml`, `src/config/settings.py`, `src/resume/parser.py`, `pages/resume_analysis.py` | Verified |
| **FR-08** | PDF & DOCX Text Extraction | Extract text in-memory from PDFs and DOCX paragraphs/tables; reject empty, corrupt, encrypted, or image-only files cleanly. | `src/resume/parser.py` (`_parse_pdf_bytes`, `_parse_docx_bytes`) | Verified |
| **FR-09** | Skills & Profile Extraction | Extract normalized skills (`SKILL_DICTIONARY`) plus explicitly present personal info, summary, experience, and education sections without fabricating absent fields. | `src/resume/skill_extractor.py`, `src/resume/parser.py` (`_extract_structured_sections`) | Verified |
| **FR-10** | Resume SQLite Persistence | Persist analyzed structured profile & extracted skills with `content_hash` deduplication so Recommendations and Resume Analysis reload after restart, plus `Clear Resume`. | `src/database/resume_repo.py` (`ResumeProfileRepository`), `src/database/schema.sql` | Verified |
| **FR-11** | Job Recommendations & Explanations | Score and rank available jobs by skill overlap, target role title relevance, and experience compatibility with matched/missing skill badges and explanations. | `src/matching/scorer.py`, `src/matching/explanations.py`, `pages/recommendations.py` | Verified |
| **FR-12** | Search History & Policy Cache | Record search queries in `search_history`; apply TTL SQLite caching strictly for policy-permitted providers (`Jooble` persistence disabled by policy). | `src/database/resume_repo.py` (`SearchHistoryRepository`), `src/jobs/cache_service.py` | Verified |

---

## 4. Non-Functional Requirements

| ID | Attribute | Implemented Safeguard / Reality | Status |
|---|---|---|---|
| **NFR-01** | **Security & Secret Hygiene** | API keys loaded server-side from `.env` via `python-dotenv`; `.gitignore` excludes `.env` and `data/*.db`; `sanitize_secret_text()` redacts Jooble URL-path keys and Adzuna query params from logs/errors. | Verified |
| **NFR-02** | **Resume Privacy** | Raw PDF/DOCX bytes are parsed strictly in memory (`BytesIO` / `stream=`) and never saved to disk or SQLite; logs use `ResumeProfile.safe_summary()` metadata only (no extracted text or PII). | Verified |
| **NFR-03** | **Validation & Input Safety** | Enforces `.pdf`/`.docx` extensions, binary `%PDF`/`PK` headers, `10 MB` cap, URL `http`/`https` validation, max query length (`120`), and parameterized SQL queries (`?`). | Verified |
| **NFR-04** | **Reliability & Fault Tolerance** | Bounded `15s` request timeouts, structured `ProviderError` handling for HTTP `401`/`403`/`429`/`5xx`/timeouts/JSON errors, structured `RepositoryResult` wrapping SQLite errors, fallback to stale cache when permitted. | Verified |
| **NFR-05** | **Usability & Desktop UI Consistency** | Unified `#6C3CF0` / `#F8F9FD` lavender SaaS design (`Inter`, standardized `40px` buttons/inputs, equal-height card grids, centered empty states) optimized for desktop/laptop viewports (`252px` sidebar, `1160px` max content width). | Verified (`AppTest`); Visual Browser `Not Verified` |
| **NFR-06** | **Maintainability** | Clear modular separation across UI (`pages/`, `src/ui/`), providers (`src/providers/`), business logic (`src/jobs/`, `src/resume/`, `src/matching/`, `src/services/`), and SQLite persistence (`src/database/`). | Verified |
| **NFR-07** | **Scalability Limits** | Single-user local SQLite + Streamlit session architecture designed for academic project demonstration, not concurrent multi-tenant production traffic. | Verified (Design Constraint) |
