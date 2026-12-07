# JobLens AI — Development Checklist

**Status:** Phase 1 Complete (Headless/AppTest Verified; Visual Browser Review Pending) — Ready for Phase 2 Approval  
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
- [ ] `NOT STARTED` — Verify Jooble registration and current API access.
- [ ] `PARTIALLY COMPLETED` — Verify Jooble authentication and endpoint from official documentation. *(Public docs reviewed during Phase 0 audit: `POST https://jooble.org/api/{api_key}`, JSON body, country-specific keys; live key and terms still unverified.)*
- [ ] `NOT STARTED` — Verify Jooble India coverage and query behavior.
- [ ] `PARTIALLY COMPLETED` — Verify Jooble quota, rate limits, attribution, display, and retention terms. *(Public docs indicate 100 requests/day per key resetting at midnight UTC; attribution, display, and retention terms still need official verification.)*
- [ ] `NOT STARTED` — Record verification date and evidence.
- [ ] `NOT STARTED` — Implement Jooble adapter.
- [ ] `NOT STARTED` — Normalize Jooble results.
- [ ] `NOT STARTED` — Test provider errors and missing fields.
- [ ] `PARTIALLY COMPLETED` — Verify Adzuna access and current terms. *(Public docs reviewed: `GET https://api.adzuna.com/v1/api/jobs/in/search/{page}` with `app_id`/`app_key`; developer registration, rate limits, and retention terms still unverified.)*
- [ ] `NOT STARTED` — Implement Adzuna adapter only if suitable.
- [ ] `PARTIALLY COMPLETED` — Evaluate JSearch only if needed. *(Public RapidAPI docs reviewed: `GET /search`, Basic free tier 200 requests/month; remains optional/deferred per ADR-004.)*
- [ ] `NOT STARTED` — Confirm source and application URL semantics.

## 4. Job Search and Details
- [ ] `NOT STARTED` — Implement search form and validation.
- [ ] `NOT STARTED` — Implement supported filters.
- [ ] `NOT STARTED` — Display normalized job cards.
- [ ] `NOT STARTED` — Display provider/source labels.
- [ ] `NOT STARTED` — Display live/cached/demo status.
- [ ] `NOT STARTED` — Implement job details view.
- [ ] `NOT STARTED` — Validate application URL.
- [ ] `NOT STARTED` — Implement Apply Now external redirect.
- [ ] `NOT STARTED` — Handle missing application URL.
- [ ] `NOT STARTED` — Add bounded result count/pagination where practical.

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

## 12. Release Gate

Do not mark the project “Demo Ready” until all P0 items are implemented and tested, the clean setup works, and live/cached/demo data are clearly distinguished.
