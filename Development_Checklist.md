# JobLens AI — Development Checklist

**Status:** Phase 2 Jooble Live-Verified (Adzuna Live Verification Pending Optional Credentials) — Ready for Phase 3 Approval  
**Last reviewed:** 2026-12-07  
**Rule:** Mark an item `COMPLETED` only after implementation and relevant test/audit evidence exist.

Status values:
- `COMPLETED` — Implemented and verified.
- `PARTIALLY COMPLETED` — Some functionality or preliminary work exists.
- `NOT STARTED` — No implementation exists.
- `BLOCKED` — Cannot proceed because of a dependency or issue.
- `NEEDS VERIFICATION` — Implementation exists but has not been tested.

## 1. Project Foundation
- [x] `COMPLETED` — Inspect existing repository and preserve useful work. *(Phase 0 audit completed 2026-12-07; see `docs/PROJECT_AUDIT.md`.)*
- [x] `COMPLETED` — Confirm Python version. *(Selected `Python 3.12.16` in project-local `.venv` via `uv` for wheel and dependency stability over host Python 3.14.6 / 3.15.2.)*
- [x] `COMPLETED` — Create/verify project folder structure. *(`app.py`, `src/`, `pages/`, `assets/`, `data/`, `tests/`, `docs/` verified.)*
- [x] `COMPLETED` — Create virtual environment instructions. *(Documented `.venv` creation, activation, and run steps in `README.md` and `docs/Deployment.md`.)*
- [x] `COMPLETED` — Create `requirements.txt` with tested versions. *(`streamlit==1.68.0`, `python-dotenv==1.2.4` installed and verified in `.venv`.)*
- [x] `COMPLETED` — Create `.gitignore`. *(Excludes `.venv/`, `__pycache__/`, `.env`, SQLite DBs, uploads, caches, and test artifacts.)*
- [x] `COMPLETED` — Create `.env.example`. *(Placeholder-only configuration template; no secrets included.)*
- [x] `COMPLETED` — Verify app starts locally. *(`streamlit run app.py --server.headless true --server.port 8501` returned `200 ok` on `/_stcore/health` and `200` on `/`.)*

## 2. UI Foundation
- [x] `COMPLETED` — Define design tokens: colors, typography, spacing, radius, shadows. *(`src/ui/tokens.py`, `assets/styles/theme.css`, `.streamlit/config.toml`.)*
- [x] `COMPLETED` — Build navigation and shared layout. *(`app.py` via `st.navigation`/`st.Page`, `src/ui/navigation.py`, `src/ui/styles.py`; verified switching all 5 pages via `AppTest`.)*
- [x] `COMPLETED` — Build dashboard. *(`pages/dashboard.py` with real status cards, quick search/resume entry points, and empty state; verified via `AppTest`.)*
- [x] `COMPLETED` — Build Find Jobs page. *(`pages/find_jobs.py` with validated search form, disabled Phase 3 filter placeholders, and empty state; verified via `AppTest`.)*
- [x] `COMPLETED` — Build Resume Analyzer page. *(`pages/resume_profile.py` UI shell with PDF/DOCX format info, disabled Phase 4 uploader placeholder, and empty profile state; verified via `AppTest`.)*
- [ ] `NOT STARTED` — Build Recommendations page. *(Deferred to Phase 5; Phase 1 navigation implements the 5 requested shells: Dashboard, Find Jobs, My Library, Resume & Profile, Settings.)*
- [x] `COMPLETED` — Build Library page. *(`pages/library.py` with `Mark for Watch`, `Watching`, `Watched` status labels, disabled filter, and empty state; verified via `AppTest`.)*
- [x] `COMPLETED` — Build loading, empty, error, and success states. *(`src/ui/components.py` reusable state components; verified via `AppTest` in `Find Jobs` and `Settings`.)*
- [x] `COMPLETED` — Verify all visible controls have real behavior or clear disabled/prototype labels. *(Verified in code and `AppTest`; unbuilt backend controls are disabled and labelled with target phase.)*
- [x] `COMPLETED` — Verify demo content is labelled. *(Zero fake listings or fabricated metrics; all placeholders explicitly labelled.)*

## 3. Provider Verification and Integration
- [x] `COMPLETED` — Verify Jooble registration and current API access. *(VERIFIED LIVE on 2026-12-07 via `JOOBLE_API_KEY` in `.env` against `https://in.jooble.org/api`.)*
- [x] `COMPLETED` — Verify Jooble authentication and endpoint from official documentation. *(Documented in `docs/API_PROVIDER_RESEARCH.md` and verified live: `POST https://in.jooble.org/api/{api_key}`.)*
- [x] `COMPLETED` — Verify Jooble India coverage and query behavior. *(VERIFIED LIVE: `'Python Developer'` in `'Bengaluru'` returned `totalCount: 22952` and normalized listings; empty query returned `0` listings.)*
- [x] `COMPLETED` — Verify Jooble quota, rate limits, attribution, display, and retention terms. *(Documented 100 requests/day per key resetting at midnight UTC, source attribution, and caching guidance in `docs/API_PROVIDER_RESEARCH.md`.)*
- [x] `COMPLETED` — Record verification date and evidence. *(Recorded in `docs/API_PROVIDER_RESEARCH.md`, `docs/PROJECT_AUDIT.md`, and Evidence Log on 2026-12-07.)*
- [x] `COMPLETED` — Implement Jooble adapter. *(`src/providers/jooble.py` with timeouts, HTTP status handling, and URL credential redaction.)*
- [x] `COMPLETED` — Normalize Jooble results. *(`src/providers/normalizer.py` -> `NormalizedJob`; missing fields left empty, never fabricated.)*
- [x] `COMPLETED` — Test provider errors and missing fields. *(Verified via mocked unit tests in `tests/unit/test_phase2_providers.py` and live missing `job_type` handling.)*
- [ ] `BLOCKED` — Verify Adzuna access and current terms. *(Public docs verified; live Adzuna API call `BLOCKED — MISSING CREDENTIALS` because `ADZUNA_APP_ID` / `ADZUNA_APP_KEY` are not set in `.env`.)*
- [x] `COMPLETED` — Implement Adzuna adapter only if suitable. *(`src/providers/adzuna.py` implemented and verified via mocked unit tests.)*
- [x] `COMPLETED` — Evaluate JSearch only if needed. *(Evaluated in `docs/API_PROVIDER_RESEARCH.md`; remains deferred per `ADR-004`.)*
- [ ] `PARTIALLY COMPLETED` — Confirm source and application URL semantics. *(Verified live `in.jooble.org` `link` values and `Apply Now` `st.link_button` rendering in `AppTest`; interactive browser click-through `NOT VERIFIED`.)*

## 4. Job Search and Details
- [x] `COMPLETED` — Implement search form and validation. *(`pages/find_jobs.py` validates non-empty and max-length queries before calling `src/services/job_search.py`.)*
- [ ] `NOT STARTED` — Implement supported filters. *(Phase 3; filter controls remain disabled placeholders.)*
- [x] `COMPLETED` — Display normalized job cards. *(`render_job_card()` in `src/ui/components.py`, verified via `AppTest` with mocked `search_jobs`.)*
- [x] `COMPLETED` — Display provider/source labels. *(Shows `Live · Jooble` / `Live · Adzuna`, fallback notice, and `Jobs by Adzuna` attribution.)*
- [ ] `PARTIALLY COMPLETED` — Display live/cached/demo status. *(Live status badge implemented; cached/demo statuses belong to Phase 3.)*
- [ ] `NOT STARTED` — Implement job details view. *(Phase 3.)*
- [x] `COMPLETED` — Validate application URL. *(`validate_job_url()` in `src/providers/normalizer.py` checks `http`/`https` scheme and netloc without altering URL.)*
- [x] `COMPLETED` — Implement Apply Now external redirect. *(`st.link_button("Apply Now", url=job_url)` rendered when `job_url` is valid.)*
- [x] `COMPLETED` — Handle missing application URL. *(Disabled `Apply Link Unavailable` button rendered when `job_url` is empty.)*
- [ ] `NOT STARTED` — Add bounded result count/pagination where practical. *(Default `limit=20` in service; UI pagination belongs to Phase 3.)*

## 5. Cache and Fallback
- [ ] `NOT STARTED` — Design cache key.
- [ ] `NOT STARTED` — Implement cache TTL.
- [ ] `NOT STARTED` — Prevent API calls on unrelated Streamlit reruns.
- [ ] `NOT STARTED` — Persist provider and fetched timestamp.
- [ ] `NOT STARTED` — Respect provider cache/retention terms.
- [ ] `NOT STARTED` — Display cache age/status.
- [ ] `NOT STARTED` — Implement explicit demo mode.
- [ ] `NOT STARTED` — Ensure demo records are never presented as live jobs.

## 6. Resume Analysis
- [ ] `NOT STARTED` — Implement upload validation.
- [ ] `NOT STARTED` — Set and document file-size limit.
- [ ] `NOT STARTED` — Implement PDF text extraction.
- [ ] `NOT STARTED` — Implement DOCX text extraction.
- [ ] `NOT STARTED` — Handle corrupt/encrypted/empty files.
- [ ] `NOT STARTED` — Handle image-only PDF without OCR gracefully.
- [ ] `NOT STARTED` — Implement skill dictionary.
- [ ] `NOT STARTED` — Implement skill normalization.
- [ ] `NOT STARTED` — Display extracted skills.
- [ ] `NOT STARTED` — Confirm resume text is not logged.
- [ ] `NOT STARTED` — Confirm temporary data cleanup behavior.

## 7. Recommendation Engine
- [ ] `NOT STARTED` — Extract job skills from available descriptions.
- [ ] `NOT STARTED` — Implement documented score formula.
- [ ] `NOT STARTED` — Deduplicate skills before scoring.
- [ ] `NOT STARTED` — Implement matched-skill explanation.
- [ ] `NOT STARTED` — Implement missing-skill explanation where reliable.
- [ ] `NOT STARTED` — Handle insufficient descriptions.
- [ ] `NOT STARTED` — Sort recommendations.
- [ ] `NOT STARTED` — Test perfect, partial, zero, and empty matches.
- [ ] `NOT STARTED` — Label score as an estimate, not hiring probability.

## 8. SQLite and Library
- [ ] `NOT STARTED` — Initialize database schema.
- [ ] `NOT STARTED` — Implement database connection management.
- [ ] `NOT STARTED` — Implement parameterized repository queries.
- [ ] `NOT STARTED` — Implement save/unsave.
- [ ] `NOT STARTED` — Prevent duplicate saved jobs.
- [ ] `NOT STARTED` — Implement Library display.
- [ ] `NOT STARTED` — Implement user-managed status labels.
- [ ] `NOT STARTED` — Verify persistence after restart.
- [ ] `NOT STARTED` — Implement clear/reset controls if user data is persisted.

## 9. Quality and Security
- [ ] `NOT STARTED` — Unit tests pass.
- [ ] `NOT STARTED` — Provider integration tests pass with mocked responses.
- [ ] `NOT STARTED` — Resume parser tests pass.
- [ ] `NOT STARTED` — Recommendation tests pass.
- [ ] `NOT STARTED` — End-to-end search flow passes.
- [ ] `NOT STARTED` — Apply redirect verified.
- [ ] `NOT STARTED` — API failure path verified.
- [ ] `NOT STARTED` — Cache/fallback path verified.
- [ ] `NOT STARTED` — No secrets in repository. *(Verified clean during 2026-12-07 audit, though `.gitignore` and `.env.example` are not created yet.)*
- [ ] `NOT STARTED` — No resume text or API keys in logs.
- [ ] `NOT STARTED` — External URL validation tested.
- [ ] `NEEDS VERIFICATION` — UI reviewed at desktop and narrow widths. *(Automated `AppTest` and headless HTTP `200` checks passed; visual browser inspection could not run because `chrome_devtools` MCP is not connected in this session.)*
- [ ] `NOT STARTED` — README setup verified from a clean environment.

## 10. College Demo Readiness
- [ ] `NOT STARTED` — Prepare a synthetic text-based resume.
- [ ] `NOT STARTED` — Verify one live search before presentation.
- [ ] `NOT STARTED` — Verify listing source and application link.
- [ ] `NOT STARTED` — Verify resume extraction.
- [ ] `NOT STARTED` — Verify recommendations and score explanation.
- [ ] `NOT STARTED` — Save a job and show Library.
- [ ] `NOT STARTED` — Verify fallback mode.
- [ ] `NOT STARTED` — Confirm live, cached, and demo labels are visible.
- [ ] `NOT STARTED` — Prepare a short demo walkthrough.
- [ ] `NOT STARTED` — Document known limitations honestly.

## 11. Evidence Log

| Date | Feature / Test | Status | Evidence (test name, screenshot, command, or note) |
|---|---|---|---|
| 2026-12-07 | Documentation baseline | Prepared | Initial project documentation created; implementation not yet verified |
| 2026-12-07 | Phase 0 initial project audit | Completed | Audited repository files, Python runtime (`Python 3.15.2` at `C:\Users\Ashish\AppData\Local\Python\bin\python.exe`), git status (not initialized), and public API docs; recorded in `docs/PROJECT_AUDIT.md`. |
| 2026-12-07 | Phase 0 project foundation | Completed | Created `.venv` (`Python 3.12.16`), installed `streamlit==1.68.0` and `python-dotenv==1.2.4`, added `.gitignore`, `.env.example`, `requirements.txt`, `app.py`, baseline dirs, initialized Git, and verified `streamlit run app.py` HTTP `200` health/root responses. |
| 2026-12-07 | Phase 1 UI foundation & design system | Completed (headless) | Built design tokens (`src/ui/tokens.py`), CSS (`assets/styles/theme.css`), icons (`src/ui/icons.py`), reusable components (`src/ui/components.py`), 5 modular pages (`pages/*.py`), and `st.navigation` router (`app.py`). `py_compile`, `7/7` `AppTest` unit tests, and `streamlit run app.py` HTTP `200` checks passed; visual browser check skipped (`chrome_devtools` MCP unavailable). |
| 2026-12-07 | Phase 2 job provider research & integration | Implemented (mocked tests) | Documented Jooble/Adzuna/JSearch research in `docs/API_PROVIDER_RESEARCH.md`; built `src/providers/` (`base.py`, `normalizer.py`, `jooble.py`, `adzuna.py`), `src/services/job_search.py`, and `Find Jobs` live search/card integration. `20/20` unit & `AppTest` tests passed; live API smoke test skipped (`.env` credentials not configured). |
| 2026-12-07 | Phase 2 live API verification check | Blocked (missing credentials) | Confirmed `.env` absent and `JOOBLE_API_KEY`/`ADZUNA_APP_ID`/`ADZUNA_APP_KEY` unset; verified `.gitignore` ignores `.env`, `20/20` mocked & `AppTest` tests pass, and no hardcoded secrets exist. Live Jooble/Adzuna/fallback/browser checks remain `BLOCKED — MISSING CREDENTIALS`. |
| 2026-12-07 | Phase 2 live Jooble smoke & UI integration | Completed (Jooble live) | Verified `JOOBLE_API_KEY` live against `in.jooble.org/api`: `'Python Developer'` in `'Bengaluru'` returned `totalCount: 22952` and normalized jobs with `in.jooble.org` `Apply Now` links; empty query returned `0`; `AppTest` rendered `20` `Apply Now` buttons; `20/20` unit tests passed. Adzuna live test `BLOCKED — MISSING CREDENTIALS`. |

## 12. Release Gate

Do not mark the project “Demo Ready” until all P0 items are implemented and tested, the clean setup works, and live/cached/demo data are clearly distinguished.
