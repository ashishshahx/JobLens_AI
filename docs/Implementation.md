# Implementation Standards and Record

**Product:** JobLens AI  
**Version:** 1.0

## 1. Purpose

This document defines coding and implementation standards for contributors and AI coding agents. It also records implementation decisions as the project evolves.

## 2. General Rules

- Read `Overview.md`, `PRD.md`, `TRD.md`, and the active phase in `Implementation_Plan.md` before coding.
- Inspect the repository before modifying it.
- Do not delete or rewrite existing project files without explaining the impact and obtaining approval when the change is destructive.
- Implement only requirements in scope or explicitly approved changes.
- Do not invent API endpoints, request fields, response fields, quotas, or application links.
- Verify provider behavior against current official documentation and real test responses.
- Keep secrets out of source code and logs.
- Do not mark work complete without running relevant tests.

## 3. Code Organization

- UI code belongs in `app.py` and `pages/`.
- External provider calls belong in `src/providers/`.
- Job normalization and search orchestration belong in `src/jobs/`.
- Resume extraction belongs in `src/resume/`.
- Scoring and explanations belong in `src/matching/`.
- SQLite access belongs in `src/database/`.
- Configuration and shared validation belong in `src/config/` and `src/utils/`.
- Avoid circular imports and duplicated business logic.

## 4. Python Standards

- Use clear, descriptive names.
- Add type hints to public service functions.
- Add docstrings to non-trivial public functions.
- Keep functions focused and reasonably small.
- Catch expected exceptions specifically.
- Do not silently swallow errors.
- Use structured return values for provider/service failures.
- Use parameterized SQL queries.
- Keep dependency versions reproducible.

## 5. Streamlit Standards

- Keep service logic outside page rendering functions.
- Use session state only for transient interaction state.
- Avoid triggering API calls during every rerun.
- Use explicit form submission or controlled buttons for search.
- Provide loading, empty, error, and success states.
- Use stable keys for widgets.
- Ensure navigation and back/return behavior are understandable.
- Keep custom CSS organized and avoid fragile selectors where possible.

## 6. Provider Standards

- One adapter per provider.
- Normalize every response into the shared job model.
- Preserve source attribution and original links.
- Respect rate limits, retention and display terms.
- Use timeouts and bounded retries.
- Do not guess missing fields.
- Deduplicate conservatively; do not merge distinct vacancies just because titles are similar.
- Label live, cached, stale, and demo data distinctly.

## 7. Resume and Privacy Standards

- Validate uploads before parsing.
- Do not execute or render uploaded file content as HTML.
- Avoid persistent storage of original resumes unless explicitly required.
- Never log full resume text or contact details.
- Handle parsing failures gracefully.
- Do not claim extraction is perfect.
- Keep skill extraction rules transparent and maintainable.

## 8. Recommendation Standards

- Use a documented and deterministic scoring method.
- Display matched skills and, when reliable, missing skills.
- Treat the score as a heuristic match indicator, not a hiring probability.
- Avoid a score if source data is insufficient.
- Unit-test empty sets, perfect match, no match, duplicate skills, and normalization.

## 9. UI Content Standards

- Build a polished visual system with consistent components.
- Use meaningful content hierarchy and realistic labels.
- Use actual data for metrics and charts.
- If sample content is necessary for layout or demonstration, label it “Demo data” or “Sample”.
- Never present sample jobs as live vacancies.
- Every visible action must work, be disabled with an explanation, or be labelled as a prototype.
- Do not show fabricated application success, recruiter responses, or user activity.

## 10. Testing Standards

- Add unit tests for parsing, normalization, scoring, validation, and repositories.
- Add provider tests using mocked responses; do not burn API quota in routine unit tests.
- Keep a small number of opt-in live API smoke tests.
- Test error paths as well as happy paths.
- Update `Testing.md` with commands and outcomes.

## 11. Definition of Done

A task is done only when:
- Requirements are implemented.
- Relevant tests pass.
- UI has been manually checked where applicable.
- Errors and empty states are handled.
- Security/privacy implications are reviewed.
- Documentation is updated.
- Checklist status is updated with evidence.
- No unsupported completion claims remain.

## 12. Implementation Decision Log

| ID | Decision | Status | Rationale / Notes |
|---|---|---|---|
| ADR-001 | Use Streamlit + Python for initial college demo | Proposed baseline | Fast Python-first development; validate UI constraints during Phase 1 |
| ADR-002 | Use SQLite for local persistence | Proposed baseline | Lightweight local setup for saved jobs and cache metadata |
| ADR-003 | Jooble primary, Adzuna secondary | Pending provider verification | Finalize only after access, regional coverage, terms and response fields are verified |
| ADR-004 | JSearch optional | Deferred | Add only if it materially improves coverage and is viable under current plan/terms |
| ADR-005 | Use transparent skills-overlap matching first | Proposed baseline | Explainable and testable; can extend later |
| ADR-006 | No automatic job application | Locked scope | User applies on the original provider/company destination |
| ADR-007 | Use `st.navigation` + `pages/` + inline Lucide SVGs with centralized CSS | Implemented (Phase 1) | Keeps navigation native to Streamlit 1.68 while isolating CSS tokens in `assets/styles/theme.css` and `src/ui/tokens.py` without extra icon dependencies |
| ADR-008 | Jooble primary (`in.jooble.org/api`) + Adzuna secondary (`in`) with URL secret redaction | Implemented (Phase 2) | Verified India endpoints in `docs/API_PROVIDER_RESEARCH.md`; credentials redacted in `sanitize_secret_text()` before logging/UI display |
| ADR-009 | Policy-gated SQLite cache (`Jooble` persistence disabled by default) | Implemented (Phase 3) | SQLite cache (`jobs_cache`, `cache_queries`) enforces `DEFAULT_PROVIDER_CACHE_POLICIES` so unpermitted provider listings are never persisted |
| ADR-010 | Deterministic skill-overlap scoring (`skill_overlap_v1`) with attribute tie-breakers | Implemented (Phase 5) | Uses exact `|M| / |J| * 100` formula over normalized skills without external LLMs; attribute alignment (`location`, `job_type`, `salary`) acts as transparent tie-breaker and explanation context |
| ADR-011 | Minimal `saved_jobs` snapshot + `schema_migrations` (`v2`) | Implemented (Phase 6) | Keeps `saved_jobs` logically separate from `jobs_cache`, omits descriptions/resume PII, and enforces `WATCHLIST_STATUSES` via SQLite `CHECK` |

Update this log when decisions are confirmed or changed.

## 13. Phase 1 Handover Note (2026-12-07)

- **Current phase:** Phase 1 — UI Foundation and Design System (Complete; awaiting Phase 2 approval).
- **Last completed task:** Implemented reusable SaaS design system (`src/ui/`), central theme (`assets/styles/theme.css`, `.streamlit/config.toml`), 5 modular pages (`pages/`), and `st.navigation` router (`app.py`) while preserving Phase 0 health helpers in `src/config/settings.py`.
- **Tests run:** `py_compile` (`0`), `python -m unittest discover -s tests\unit -v` (`7/7` passed via `AppTest`), and headless `streamlit run app.py` HTTP `200` probe. Visual browser inspection could not run (`chrome_devtools` MCP unavailable).
- **Next recommended task:** Phase 2 — Verify Jooble/Adzuna API documentation and credentials, record terms in `docs/Provider_Notes.md`, and build `src/jobs/models.py` + `src/providers/`.

## 14. Phase 2 Handover Note (2026-12-07)

- **Current phase:** Phase 2 — Job Provider Research & Integration (Jooble **VERIFIED LIVE**; Adzuna live test `BLOCKED — MISSING CREDENTIALS`; ready for Phase 3 approval).
- **Last completed task:** Verified live Jooble India search (`Python Developer` in `Bengaluru` -> `totalCount: 22952`), live empty-result handling (`0` results), `Find Jobs` `AppTest` live integration (`20` `Apply Now` buttons), `.env` gitignore/secret checks, and fixed `test_phase1_ui.py` env isolation (`20/20` tests pass).
- **Tests run:** `python -m unittest discover -s tests\unit -v` (`20/20` passed); `git check-ignore -v .env` confirmed `.env` is ignored; `3` live Jooble smoke queries passed.
- **Next recommended task:** Proceed to Phase 3 (Job Details, Filters, Cache and Fallback), or optionally configure `ADZUNA_APP_ID` + `ADZUNA_APP_KEY` in `.env` for Adzuna live smoke testing.

## 15. Phase 3 Handover Note (2026-12-07)

- **Current phase:** Phase 3 — Job Details, Filters, Cache & Demo Mode (Complete; ready for Phase 4 approval).
- **Last completed task:** Implemented `render_job_details()`, data-driven `src/jobs/filters.py`, policy-gated SQLite cache (`src/database/`, `src/jobs/cache_service.py`), explicit Demo Mode (`data/demo_jobs.json`, `src/jobs/demo_service.py`), and `LIVE`/`CACHED`/`STALE`/`DEMO` status indicators in `pages/find_jobs.py`.
- **Tests run:** `python -m unittest discover -s tests\unit -v` (`30/30` passed).
- **Next recommended task:** Phase 4 — Resume Upload and Parsing (`PyMuPDF` + `python-docx`, validation, skill dictionary, and normalization).

## 16. Phase 4 Handover Note (2026-12-07)

- **Current phase:** Phase 4 — Resume Upload and Parsing (Complete; ready for Phase 5 approval).
- **Last completed task:** Installed/pinned `pymupdf==2.2` and `python-docx==1.2.0`; implemented in-memory `src/resume/` (`profile.py`, `parser.py`, `skill_extractor.py`) and wired `pages/resume_profile.py` + `pages/dashboard.py`.
- **Tests run:** `python -m unittest discover -s tests\unit -v` (`38/38` passed).
- **Next recommended task:** Phase 5 — Recommendation Engine (`src/matching/scorer.py`, `src/matching/explanations.py`, and Recommendations view).

## 17. Phase 5 Handover Note (2026-12-08)

- **Current phase:** Phase 5 — Recommendation Engine (Complete; ready for Phase 6 approval).
- **Last completed task:** Implemented `src/matching/` (`scorer.py`, `explanations.py`), `pages/recommendations.py`, and `st.navigation` integration with `AppTest` and unit test coverage.
- **Tests run:** `python -m unittest discover -s tests\unit -v` (`46/46` passed).
- **Next recommended task:** Phase 6 — SQLite Persistence and Library (`saved_jobs` table, parameterized repositories, Save/Unsave, watchlist status labels, and clear/reset controls).

## 18. Phase 6 Handover Note (2026-12-08)

- **Current phase:** Phase 6 — SQLite Persistence and Library (Complete; ready for Phase 7 approval).
- **Last completed task:** Added `saved_jobs` & `schema_migrations` (`v2`), `SavedJobsRepository`, Save/Remove across `Find Jobs` and `Recommendations`, `My Library` watchlist (`Mark for Watch`, `Watching`, `Watched`) + clear controls, and `Dashboard` real saved count.
- **Tests run:** `python -m unittest discover -s tests\unit -v` (`50/50` passed).
- **Next recommended task:** Phase 7 — Quality, Security and Demonstration Readiness (`docs/Testing.md` log, secret/log audit, clean setup test, synthetic demo resume, and walkthrough).

## 19. Phase 7 Handover Note (2026-12-08)

- **Current phase:** Phase 7 — Quality, Security and Demonstration Readiness (Complete — READY WITH LIMITATIONS).
- **Last completed task:** Completed security/SQL/HTML/dependency audit, clean-venv install verification, live Jooble E2E check, `docs/COLLEGE_DEMO_GUIDE.md`, `data/sample_resume_synthetic.pdf`, and updated `docs/Testing.md` & `Development_Checklist.md`.
- **Tests run:** `python -m unittest discover -s tests\unit -v` (`50/50` passed), clean-venv startup (`200 ok`), live Jooble E2E (`ok`).
- **Next recommended task:** Perform visual browser walkthrough with `docs/COLLEGE_DEMO_GUIDE.md` before the college presentation.
