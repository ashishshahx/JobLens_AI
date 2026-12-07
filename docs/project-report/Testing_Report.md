# JobLens AI — Testing & Verification Report

**Test Framework:** Python stdlib `unittest` + `unittest.mock` + `streamlit.testing.v1.AppTest`  
**Runtime Tested:** Python `3.12.16` (`.venv`), Streamlit `1.68.0`  
**Last Full Test Run:** 2026-12-08 (`54` automated tests executed)

---

## 1. Automated Test Execution Summary

| Metric | Observed Result |
|---|---|
| **Bytecode Compile Check (`compileall`)** | Passed (Exit code `0` across `app.py`, `src/`, `pages/`, `tests/`) |
| **Total Automated Tests Executed** | `54` |
| **Passed** | `54` (`100.0%`) |
| **Failed** | `0` (`0.0%`) |
| **Errors** | `0` (`0.0%`) |
| **Execution Time** | `11.389s` |
| **Live Jooble E2E Smoke Check** | Passed (`20` live jobs for `"Python Developer"` in `"Bengaluru"`, matched against `data/sample_resume_synthetic.pdf` with `12` skills -> top score `95.8%`) |
| **Live Streamlit HTTP Server Probe** | Passed (`GET /_stcore/health` -> `200 ok`; `GET /` -> `200`, `7863` bytes on port `8519`) |
| **Live Adzuna API Test** | `NOT TESTED` (Credentials `ADZUNA_APP_ID` / `ADZUNA_APP_KEY` not configured; mocked adapter & fallback tests pass) |
| **Interactive Browser Pixel/Click Audit** | `NOT VERIFIED` (`chrome_devtools` MCP unavailable and nested Chrome headless exits with `2147483651` inside terminal sandbox) |

---

## 2. Test Suite Breakdown by Module

| Test File | Scope Covered | Tests Passed / Total |
|---|---|---|
| `tests/unit/test_phase1_ui.py` | Configuration/health status, 4-page `st.navigation`, Home CTA navigation buttons, clean HTML/grid markup, Job Search blank/unconfigured error states | `6 / 6` |
| `tests/unit/test_phase2_providers.py` | Jooble & Adzuna HTTP adapters, response normalization, `validate_job_url()`, secret redaction, fallback routing, listing deduplication, UI search rendering | `14 / 14` |
| `tests/unit/test_phase3.py` | SQLite cache policies, TTL expiration, stale fallback, filter options & combinations, Clear All, Job Details fallbacks, pagination (`Next Page →` / `← Previous Page`) | `10 / 10` |
| `tests/unit/test_phase4_resume.py` | PDF/DOCX extraction, `10 MB` config & limit enforcement, encrypted/scanned/empty/corrupt/oversized/invalid-type rejection, boundary-aware skills normalization, PII log isolation, UI sections & Clear | `9 / 9` |
| `tests/unit/test_phase5_matching.py` | Deterministic overlap scoring (`100%`, `50%`, `0%`), alias deduplication, insufficient-data handling, tie-breakers, profile title & experience criteria, persisted profile reload & low-overlap banner | `9 / 9` |
| `tests/unit/test_phase6_library.py` | Schema v3 `SavedJobsRepository` CRUD & deduplication, `ResumeProfileRepository` restart persistence/dedup/clear, `SearchHistoryRepository`, privacy column isolation, SQLite error handling, Job Search Saved view | `6 / 6` |

---

## 3. Core Functional Test Cases & Observed Outcomes

| Test ID | Test Scenario | Expected Result | Actual Result | Status |
|---|---|---|---|---|
| **TC-01** | Open Home page & inspect markup | Welcome banner, action cards, 4-card Key Features grid, and About card render without leaked HTML tags | `AppTest` confirmed clean HTML and `.jl-features-grid` presence (`test_home_markup_clean_and_grid_present`) | `PASS` |
| **TC-02** | Navigate across all 4 pages + Home CTAs | Switching between Home, Job Search, Resume Analysis, Recommendations completes cleanly without exceptions | `AppTest` verified navigation across all 4 pages and both Home CTA buttons (`test_app_entrypoint_navigation_across_all_four_pages`, `test_home_cta_buttons_switch_pages`) | `PASS` |
| **TC-03** | Submit live Job Search query (`"Python Developer"`, `"Bengaluru"`) | Returns normalized Jooble job results with source labels and valid `http`/`https` links | Outside sandbox, live `search_jobs()` returned `20` live Jooble jobs; mocked UI returned `Found 1 Jobs` & `Apply` `link_button` | `PASS` |
| **TC-04** | Submit blank query / unconfigured providers | Displays validation error without external API calls; unconfigured state displays honest setup error | Rendered `"Invalid Search Query"` and `"Job Search Unavailable"` cleanly (`test_job_search_blank_and_unconfigured_validation`) | `PASS` |
| **TC-05** | Paginate & deduplicate results | Duplicate listings are removed; clicking `Next Page →` requests `page=2` and `← Previous Page` returns to `page=1` | `test_search_jobs_deduplicates_duplicate_listings` and `test_job_search_pagination_next_prev_pages` passed | `PASS` |
| **TC-06** | Upload valid PDF (`sample_resume_synthetic.pdf` & `6 MB` PDF) under `10 MB` limit | File accepted, parsed via PyMuPDF, `12` skills extracted; `.streamlit/config.toml` specifies `maxUploadSize = 10` | Synthetic PDF extracted `12` skills & role; `6 MB` PDF accepted; `10 MB` config verified (`test_ten_mb_upload_limit_config_and_validation`) | `PASS` |
| **TC-07** | Upload valid DOCX resume | Paragraphs and table rows extracted via `python-docx`; normalized skills detected | `["AWS", "PostgreSQL", "Pytest", "Python"]` extracted (`test_valid_docx_extracts_paragraphs_and_tables`) | `PASS` |
| **TC-08** | Upload > `10 MB`, unsupported, empty, scanned, encrypted, or corrupt files | Rejected cleanly with actionable errors and never persisted to SQLite | Verified rejection for `.txt`, empty, > `10 MB`, bad magic bytes, corrupt PDF/DOCX, encrypted PDF, and image-only PDF | `PASS` |
| **TC-09** | Generate multi-criteria Recommendations | Ranks jobs using skill overlap, target role relevance, and experience compatibility; handles missing resume & zero match | `score = 100.0` / `50.0` / `0.0` and multi-criteria ranking passed; live E2E top score `95.8%`; missing resume shows `"Your Recommendations Are Waiting"` | `PASS` |
| **TC-10** | Save jobs, persist resume profile & survive restart | Saved jobs (`Mark for Watch`/`Watching`/`Watched`), resume profile, and search history persist in SQLite without duplicates | Verified across fresh repository instances and `data/job_lens.db` Schema v3 upgrade (`test_phase6_library.py`) | `PASS` |
| **TC-11** | Live Adzuna job search & fallback | Query Adzuna live API with real credentials | Mocked fallback (`Jooble` HTTP 503 -> `Adzuna`) passed, but live Adzuna call skipped due to missing `ADZUNA_APP_ID` / `ADZUNA_APP_KEY` | `BLOCKED` |
| **TC-12** | Interactive browser visual & click verification | Confirm CSS layout alignment and external link click behavior in Chrome/Edge | Automated HTTP `200` and `AppTest` checks passed; browser visual inspection unavailable in headless sandbox | `NOT TESTED` |
