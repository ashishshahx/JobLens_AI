# JobLens AI — Phase 0 Project Audit

**Audit date:** 2026-12-07  
**Auditor:** Lead Developer (Phase 0 Audit)  
**Scope:** Read-only repository, environment, dependency, API documentation, and checklist audit. No application source code was created or modified.

---

## 1. Project Overview

JobLens AI is a planned college-demonstration job discovery and resume-based job recommendation application. According to `docs/Overview.md`, `docs/Requirements/PRD.md`, and `docs/Requirements/TRD.md`, the application will allow users to:

- Search external job APIs manually by keywords, location, and supported filters.
- Inspect normalized job details and follow verified external **Apply Now** links (without claiming automatic application submission).
- Upload text-based PDF or DOCX resumes, extract text and normalized skills, and view explainable skills-overlap recommendations.
- Persist saved jobs and user-managed tracking statuses in a local SQLite database.
- Operate reliably using fresh/stale cache or clearly labelled demo data when external APIs are unavailable.

All required baseline documentation files are present:
- `AGENTS.md`
- `README.md`
- `Development_Checklist.md`
- `docs/Overview.md`
- `docs/Requirements/PRD.md`
- `docs/Requirements/TRD.md`
- `docs/Planning/Implementation_Plan.md`
- `docs/Implementation.md`
- `docs/Testing.md`
- `docs/Deployment.md`
- `docs/Glossary.md`

*(Note: `Overview.md`, `PRD.md`, `TRD.md`, `Implementation_Plan.md`, `Implementation.md`, and `Testing.md` live inside `docs/` and its subdirectories `docs/Requirements/` and `docs/Planning/` rather than the repository root.)*

---

## 2. Existing Architecture

### Planned Baseline Architecture (per `docs/Requirements/TRD.md`)
- **Frontend:** Streamlit (`app.py` and `pages/`)
- **Backend / Business Logic:** Python (`src/providers/`, `src/jobs/`, `src/resume/`, `src/matching/`, `src/database/`, `src/config/`, `src/utils/`)
- **Database:** SQLite (`data/job_lens.db`, tables: `jobs_cache`, `saved_jobs`, `search_history`, optional `app_settings`)
- **Job Providers:** Jooble (Primary), Adzuna (Secondary), JSearch (Optional/Deferred)
- **Resume Parsing:** PDF (`PyMuPDF` or equivalent) and DOCX (`python-docx`)
- **Recommendation Engine:** Deterministic, explainable skills-overlap scoring (`|M| / |J| * 100`)
- **Visualization:** Plotly (where useful)

### Actual Repository Architecture (Observed)
At the time of this audit, **only documentation exists** in `c:\Users\Ashish\Downloads\JobLens_AI`:
- No `app.py`, `pages/`, `src/`, `assets/`, `data/`, or `tests/` directories exist.
- No Python source files, SQL schemas, CSS assets, or JSON sample datasets exist.
- No virtual environment (`.venv/`), `requirements.txt`, `.env.example`, `.env`, or `.gitignore` exist.
- Git is **not initialized** (`git status` returned `fatal: not a git repository (or any of the parent directories): .git`).

---

## 3. Current Implementation Status

- **Current Development Phase:** **Phase 0 — Repository and Environment Audit** (active; initial audit completed, foundation setup remaining).
- **Overall Status:** Documentation baseline is complete (`11` Markdown files), while **application implementation has not started** (`0` code/config/test files).

---

## 4. Existing Working Features

- **Documentation & Governance Baseline (`COMPLETED`):** Scope, PRD (`FR-01`–`FR-14`, `NFR-01`–`NFR-07`), TRD, phase plan (Phases 0–7), coding standards, testing strategy (`TC-001`–`TC-030`), deployment guide, glossary, and agent working rules (`AGENTS.md`) are in place.
- **Runtime features:** None. No runnable application or CLI entry point exists yet.

---

## 5. Incomplete Features

Every functional and non-functional implementation area in `Development_Checklist.md` is currently `NOT STARTED` (with partial desktop verification only for Python detection and public API documentation):

- **Phase 0 Foundation:** Folder structure (`src/`, `pages/`, `tests/`, `data/`, `assets/`), `requirements.txt`, `.gitignore`, `.env.example`, `app.py` health-check entry point, and local startup verification.
- **Phase 1 UI Foundation:** Design system/CSS, navigation, Dashboard, Find Jobs, Job Details, Resume Analyzer, Recommendations, Library, and Settings views.
- **Phase 2 Provider Integration:** Live registration/term verification (`docs/Provider_Notes.md`), `BaseProvider`, Jooble adapter, Adzuna adapter (if suitable), normalizer, error/timeout handling.
- **Phase 3 Details, Filters, Cache & Fallback:** Job detail view, filter pipeline, cache keys/TTL/provenance, rerun-call prevention, labelled Demo mode (`data/demo_jobs.json`).
- **Phase 4 Resume Parsing:** File validation, size limits, PDF/DOCX extraction, encrypted/malformed/image-only PDF handling, skill dictionary and normalization.
- **Phase 5 Recommendation Engine:** Job description skill extraction, overlap scoring formula, matched/missing skill explanations, insufficient-description handling.
- **Phase 6 SQLite Persistence & Library:** Schema initialization/migrations, parameterized repositories, save/unsave deduplication, user status labels, search history, clear/reset controls.
- **Phase 7 Quality & Demo Readiness:** Unit/integration test suite, synthetic test resume, clean-environment setup test, demo walkthrough.

---

## 6. Critical Bugs and Technical Issues

No application runtime bugs exist yet because no code has been written, but the audit identified several **critical technical and environmental issues** that must be addressed before/during Phase 0–2:

1. **No Git Version Control Initialized:** `git status` fails (`not a git repository`), meaning there is no change tracking, diff safety, or `.gitignore` protection yet.
2. **Python Executable Resolution Conflict on Windows:**
   - Default `python`, `pip`, `py`, and `Get-Command python` in the sandboxed shell hit `Access is denied` (`UnauthorizedAccessException`) because `C:\Users\Ashish\anaconda3\python.exe` and `WindowsApps` aliases precede `C:\Users\Ashish\AppData\Local\Python\bin\python.exe` on `PATH`.
   - `C:\Users\Ashish\AppData\Local\Python\bin\python.exe` executes cleanly and reports **`Python 3.15.2`**.
3. **Python 3.15.2 Dependency Compatibility Risk:**
   - Python 3.15.2 is a very recent interpreter version. Binary-wheel availability and compatibility for `streamlit`, `PyMuPDF`, `scikit-learn`, `pyarrow`, and `plotly` must be tested before pinning versions in `requirements.txt` (falling back to a supported Python 3.11–3.13 environment if prebuilt wheels are unavailable).
4. **Missing `.gitignore` Before Code/Env Creation:** Creating `.env`, `.venv/`, or `data/job_lens.db` before adding `.gitignore` risks leaking secrets or personal data if Git is initialized later.
5. **Jooble Country-Domain Key Constraint:** Official Jooble docs indicate API keys are scoped to a single country domain (e.g., `jooble.org` vs regional domains). Because the target persona in `docs/Overview.md` and `docs/Requirements/TRD.md` focuses on India listings, whether Jooble's India domain supports API keys and adequate India coverage must be verified before committing to it as the primary provider.

---

## 7. Missing Dependencies or Configuration

### Python Environment Observed
- Accessible interpreter: `C:\Users\Ashish\AppData\Local\Python\bin\python.exe` (`Python 3.15.2`)
- Installed packages: **only `pip 26.2.2`**.

### Missing Packages (per `docs/Requirements/TRD.md`)
- `streamlit` (UI)
- `requests` or `httpx` (HTTP client)
- `PyMuPDF` (PDF text extraction)
- `python-docx` (DOCX text extraction)
- `python-dotenv` (`.env` loading)
- `plotly` (optional visualizations)
- `scikit-learn` (optional TF-IDF/cosine similarity)
- `pytest` (unit/integration testing)

### Missing Configuration & Project Files
- `requirements.txt`
- `.env.example` (and local `.env`)
- `.gitignore`
- `.streamlit/config.toml` (if custom theme/server config is needed)
- `app.py`

---

## 8. API Integration Status

None of the adapters are implemented. Official public documentation was checked during this audit (`2026-12-07`), with live credentials and full legal/retention terms still requiring direct verification in Phase 2:

| Provider | Role (TRD) | Auth & Endpoint (from public docs) | Documented Free Limits | Implementation Status | Verification Gaps |
|---|---|---|---|---|---|
| **Jooble** | Primary (`ADR-003`) | `POST https://jooble.org/api/{api_key}` (JSON body: `keywords`, `location`, `page`, etc.) | 100 requests/day per key (resets midnight UTC) | `NOT STARTED` | Verify registration, India domain (`in.jooble.org` vs `jooble.org`), attribution, display, and caching/retention terms. |
| **Adzuna** | Secondary (`ADR-003`) | `GET https://api.adzuna.com/v1/api/jobs/{country}/search/{page}` with `app_id` & `app_key` query params; supports India (`in`) | Free evaluation tier (dynamic limits shown in developer dashboard) | `NOT STARTED` | Verify developer registration, exact daily/minute quota, India result quality, and caching/storage restrictions. |
| **JSearch (RapidAPI)** | Optional / Deferred (`ADR-004`) | `GET https://jsearch.p.rapidapi.com/search` with `X-RapidAPI-Host` and `X-RapidAPI-Key` headers | Basic free tier: 200 requests/month (hard limit), 1,000 req/hr | `NOT STARTED` | Evaluate only if Jooble and Adzuna prove insufficient. |

---

## 9. Testing Status

- **Automated Tests:** None (`tests/` directory does not exist; `pytest` is not installed).
- **Manual/UI Tests:** None (`app.py` does not exist).
- **`docs/Testing.md` Test Result Log:** `Not run` (`0` of `30` core test cases `TC-001`–`TC-030` executed).

---

## 10. Security and Privacy Observations

- **Current Repository Cleanliness:** No hardcoded API keys, `.env` files, real resumes, or SQLite databases containing personal data exist in the repository today.
- **Credential-in-URL Logging Hazard (High Importance for Phase 2):**
  - **Jooble** embeds `api_key` directly in the URL path (`/api/{api_key}`).
  - **Adzuna** passes `app_id` and `app_key` in the URL query string.
  - Standard HTTP client error messages or debug logs (e.g., `requests.HTTPError` or exception tracebacks) often include the full request URL. All provider clients and loggers **must strip/redact URL credentials** before logging or displaying error messages.
- **Upload & Resume Privacy Controls (Phase 4):** Must enforce configurable `MAX_RESUME_SIZE_MB`, validate file headers/extensions, avoid writing temp files to public paths, delete temp files after parsing, and never log extracted resume text or PII.
- **Outbound URL Safety (Phase 3):** Validate `apply_url` schemes (`https` / explicitly permitted `http`) before rendering **Apply Now**, without modifying or guessing provider URLs.
- **SQLite Safety (Phase 6):** Use parameterized SQL queries and keep test databases isolated from local development databases.

---

## 11. Current Phase & Recommended Next Task

- **Current Phase:** **Phase 7 — Quality, Security and Demonstration Readiness** (Completed — **READY WITH LIMITATIONS**; `50/50` tests passing).
- **Recommended Next Task:** Run a quick visual walkthrough in Chrome/Edge using `docs/COLLEGE_DEMO_GUIDE.md` and `data/sample_resume_synthetic.pdf` before your college demonstration.

---

## 12. Phase 0 Foundation Setup Results (2026-12-07)

- **Python Environment:** Inspected host interpreters (`Python 3.15.2` at `C:\Users\Ashish\AppData\Local\Python\bin\python.exe` and `Python 3.14.6` at `C:\Users\Ashish\anaconda3\python.exe`). Selected **`Python 3.12.16`** via `uv` for the project-local `.venv` for stable wheel compatibility across Streamlit and planned Phase 4–5 dependencies (`pymupdf`, `python-docx`, `scikit-learn`, `plotly`) without altering global Python installations or `PATH`.
- **Project Structure Created:** `app.py`, `requirements.txt`, `.gitignore`, `.env.example`, `src/`, `pages/`, `assets/`, `data/`, and `tests/` (all existing `docs/`, `AGENTS.md`, `README.md`, and `Development_Checklist.md` preserved).
- **Dependencies Installed in `.venv`:** `streamlit==1.68.0`, `python-dotenv==1.2.4` (plus transitive packages; `pip 26.3`).
- **Git Initialization:** `git init` succeeded; `.gitignore` actively excludes `.venv/`, `__pycache__/`, `.env`, SQLite `.db` files, uploads, cache files, and test artifacts. No commits created.
- **Local Verification Results:**
  - `.venv` Python & pip check: `Python 3.12.16`, `pip 26.3`.
  - Import check: `streamlit 1.68.0` and `dotenv` imported cleanly.
  - Syntax & health check: `python -m py_compile app.py` passed; `app.get_health_status(...)` reported `Healthy`.
  - Server startup check: `streamlit run app.py --server.headless true --server.port 8501` returned `200 ok` at `/_stcore/health` and HTTP `200` (`Length=7863`) at `/`. (Note: Interactive browser rendering was not opened visually; verified via headless HTTP health and root probes.)

---

## 13. Phase 1 UI Foundation Results (2026-12-07)

- **Design System & Configuration:** Added `.streamlit/config.toml` (light SaaS theme), `src/ui/tokens.py` (color, typography, spacing, radius, shadow tokens), `assets/styles/theme.css`, `src/ui/icons.py` (inline Lucide SVG icons, zero extra dependencies), `src/ui/styles.py`, `src/ui/components.py` (headers, cards, stat cards, badges, empty/loading/error/info states), and `src/ui/navigation.py`.
- **Configuration Refactor (Preserving Phase 0):** Extracted `load_configuration()`, `get_health_status()`, and `get_provider_config_status()` into `src/config/settings.py` and re-exported Phase 0 helpers from `app.py`.
- **Modular Pages (`pages/`):** Implemented `dashboard.py`, `find_jobs.py`, `library.py` (with `Mark for Watch`, `Watching`, `Watched` labels), `resume_profile.py` (PDF/DOCX disabled placeholder), and `settings.py` (preferences, UI state previews, provider config check, and Phase 0 health section) routed via `st.navigation` in `app.py`.
- **Verification:**
  - `python -m py_compile` passed across all `15` Python modules/tests.
  - `unittest` + `streamlit.testing.v1.AppTest` (`tests/unit/test_phase1_ui.py`): `7/7` tests passed, covering Phase 0 preservation, switching across all `5` pages, query validation, watchlist labels, uploader placeholder, and `Settings` reusable state previews.
  - Live `streamlit run app.py --server.headless true --server.port 8501` returned `200 ok` on `/_stcore/health` and HTTP `200` (`Length=7863`) on `/`.
  - **Limitation:** Visual browser rendering and DevTools console check via the `browser` subagent could not run because `chrome_devtools` MCP tools are not connected in this session.

---

## 14. Phase 2 Job Provider Integration Results (2026-12-07)

- **Official API Research:** Documented Jooble (`in.jooble.org/api/{api_key}`), Adzuna (`api.adzuna.com/v1/api/jobs/in/search/{page}`), and JSearch (deferred) in `docs/API_PROVIDER_RESEARCH.md`.
- **Provider & Service Modules:** Added `src/providers/` (`base.py`, `normalizer.py`, `jooble.py`, `adzuna.py`, `__init__.py`), `src/services/job_search.py`, and updated `src/config/settings.py`, `.env.example`, `requirements.txt` (`requests==2.34.2`), `src/ui/components.py` (`render_job_card`), and `pages/find_jobs.py`.
- **Verification:** `20/20` unit & `AppTest` tests pass (`tests/unit/test_phase1_ui.py`, `tests/unit/test_phase2_providers.py`) covering auth config, secret URL redaction, timeouts, HTTP errors, invalid JSON, missing fields, URL validation, fallback, and UI rendering.
- **Live Verification Status (`2026-12-07`):**
  - **VERIFIED LIVE (Jooble Primary):** `.env` configured with `JOOBLE_API_KEY`; live India search (`Python Developer` in `Bengaluru`) via `https://in.jooble.org/api` returned `totalCount: 22952` with normalized `NormalizedJob` fields and `in.jooble.org` `Apply Now` links; empty query returned `0` results cleanly; `AppTest` verified `Find Jobs` renders `Live Results from Jooble` and `20` `Apply Now` link buttons.
  - **BLOCKED — MISSING CREDENTIALS (Adzuna Secondary & Live Fallback):** `ADZUNA_APP_ID` / `ADZUNA_APP_KEY` are not configured in `.env`.
  - **NOT VERIFIED:** Interactive browser click-through of `Apply Now` (`chrome_devtools` MCP unavailable).
  - **VERIFIED (Mocked & Security):** `.gitignore` excludes `.env`, no hardcoded secrets in code, URL credential redaction verified, and `20/20` isolated unit/`AppTest` tests pass.

---

## 15. Phase 3 Details, Filters, Cache & Demo Mode Results (2026-12-07)

- **Job Details & Filters:** Added `render_job_details()`, `format_salary_range()`, and data-aware `src/jobs/filters.py` (`keyword`, `location`, `company`, `job_type`, `posted_within`, `min_salary`, `Clear Filters`, and live result count). Filters unavailable in the current dataset are automatically hidden.
- **SQLite Cache & Policy Compliance:** Added `src/database/` (`schema.sql`, `connection.py`) and `src/jobs/cache_service.py` with normalized SHA-256 query keys, configurable TTL, duplicate job prevention, and `PROVIDER_CACHE_POLICY`. Because Jooble public terms do not explicitly authorize persistent local SQLite warehousing of listings, Jooble persistence is disabled by default while live search remains active.
- **Demo Mode:** Added `data/demo_jobs.json` (6 fictional India roles, `job_url=""`) and `src/jobs/demo_service.py` with explicit `DEMO MODE` banners and disabled `Apply Now` controls.
- **Verification:** `30/30` unit & `AppTest` tests pass (`tests/unit/test_phase1_ui.py`, `tests/unit/test_phase2_providers.py`, `tests/unit/test_phase3.py`).

---

## 16. Phase 4 Resume Upload & Parsing Results (2026-12-07)

- **Dependencies & Licensing:** Installed and pinned `pymupdf==2.2` and `python-docx==1.2.0` in `.venv` (`Python 3.12.16`) and `requirements.txt` (all 5 pins verified against `pip show`).
  - `pymupdf==2.2`: **Dual Licensed — GNU AGPL-3.0 or Artifex Commercial License**. Acceptable for local college-project demonstration; public/hosted network deployment under AGPL-3.0 triggers AGPL source-disclosure obligations, and closed-source commercial use requires an Artifex Commercial License (or replacing with a permissive library such as `pypdf`).
  - `python-docx==1.2.0`: **MIT License** (permissive).
- **Resume Processing:** Implemented `src/resume/` (`profile.py`, `parser.py`, `skill_extractor.py`, `__init__.py`) with extension, size, and PDF/DOCX signature validation, in-memory parsing (zero temp files), graceful handling for `scanned_pdf`, `encrypted_pdf`, `corrupt_file`, `empty`, and `invalid_file` states, boundary-aware skill normalization, and privacy-safe logging (neither resume text nor filenames are logged or persisted to SQLite).
- **UI Integration:** Wired `pages/resume_profile.py` and updated `pages/dashboard.py` resume status metric.
- **Verification:** `38/38` unit & `AppTest` tests pass (`tests/unit/test_phase4_resume.py` + all Phase 0–3 tests).

---

## 17. Phase 5 Recommendation Engine Results (2026-12-08)

- **Matching Engine:** Implemented `src/matching/` (`scorer.py`, `explanations.py`, `__init__.py`) using deterministic skill-overlap scoring (`|M| / |J| * 100`) over normalized skills, with optional location/job-type/salary tie-breakers and transparent `Insufficient Description` handling. Zero extra dependencies or external LLM calls added.
- **UI Integration:** Added `pages/recommendations.py` to `app.py` and `src/ui/navigation.py`, plus a `View Job Recommendations` CTA on `pages/resume_profile.py`.
- **Verification:** `46/46` unit & `AppTest` tests pass (`tests/unit/test_phase5_matching.py` + all Phase 0–4 regression tests).

---

## 18. Phase 6 SQLite Persistence & Library Results (2026-12-08)

- **Schema & Repository:** Added `saved_jobs` and `schema_migrations` (`v2`) to `src/database/schema.sql`, updated `initialize_database()`, and implemented `SavedJobsRepository` in `src/database/saved_jobs_repo.py` with parameterized SQL, `UNIQUE(provider, job_id)` deduplication, and `RepositoryResult` error handling.
- **Privacy & Policy Isolation:** `saved_jobs` stores only minimal display/redirect metadata (`title`, `company`, `location`, `job_type`, `posted_date`, `job_url`, `data_status`, `user_status`, timestamps) — no resume text, PII, or Jooble `jobs_cache` rows are persisted. Demo items store `data_status='demo'` and `job_url=''`.
- **UI Integration:** Added Save/Remove actions to `Find Jobs` cards, `Job Details`, and `Recommendations`; implemented `pages/library.py` with watchlist status labels (`Mark for Watch`, `Watching`, `Watched`), filtering, and confirmed `Clear Saved Library` control; updated `Dashboard` saved count.
- **Verification:** `50/50` unit & `AppTest` tests pass (`tests/unit/test_phase6_library.py` + all Phase 0–5 regression tests).

---

## 19. Phase 7 Quality, Security & Demo Readiness Results (2026-12-08)

- **Security & Privacy Audit:** `.env` is ignored by `.gitignore` and untracked; zero hardcoded secrets; all SQL queries use `?` placeholders; `unsafe_allow_html` outputs are HTML-escaped; `ResumeProfile.safe_summary()` logs metadata only; Jooble persistence in `jobs_cache` remains disabled by policy.
- **Clean-Install Verification:** Installed `requirements.txt` into a fresh temporary Python 3.12 venv; verified DB initialization, Demo Mode without credentials, missing-credential error handling, and `streamlit run app.py` `/_stcore/health` (`200 ok`).
- **Demo Assets:** Created `docs/COLLEGE_DEMO_GUIDE.md` and synthetic `data/sample_resume_synthetic.pdf` (`12` skills extracted, zero real PII).
- **Regression Suite:** `50/50` unit & `AppTest` tests pass; live Jooble E2E (`Python Developer` in `Bengaluru`) passed (`3` results, `top_score=100.0`).
- **Remaining Limitations:** Interactive visual browser width/contrast check (`chrome_devtools` MCP unavailable) and live Adzuna API (`ADZUNA_*` unset) remain unverified.
