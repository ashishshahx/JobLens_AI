# Testing Strategy and Test Cases

**Product:** JobLens AI  
**Version:** 1.0  
**Status:** Test plan; results to be filled during implementation

## 1. Objectives

Verify that the application works end-to-end, handles provider and file failures safely, produces understandable recommendations, and does not misrepresent sample or cached data.

## 2. Test Levels

### Unit tests
Test isolated functions:
- Query validation.
- Provider response normalization.
- URL validation.
- Resume text extraction helpers.
- Skill normalization and extraction.
- Recommendation score.
- SQLite repository methods.

### Integration tests
Test components together:
- Provider adapter with mocked HTTP responses.
- Search service with cache and repository.
- Resume parser with fixture files.
- Recommendation service using resume profile and normalized jobs.
- Save/unsave workflow.

### End-to-end / manual tests
Test user workflows in the running Streamlit app:
- Search → results → details → Apply Now.
- Upload → parse → skills → recommendations.
- Save job → Library → update status.
- API unavailable → cached or labelled fallback state.

## 3. Test Environment

- Use a dedicated test database.
- Use mocked provider responses for repeatable tests.
- Keep live API smoke tests opt-in.
- Use synthetic or consented test resumes only.
- Do not include real API keys in test fixtures.
- Record Python and dependency versions.

## 4. Core Test Cases

| ID | Area | Scenario | Expected Result | Priority |
|---|---|---|---|---|
| TC-001 | Search | Submit valid keyword and location | Search request is processed | P0 |
| TC-002 | Search | Submit blank query | Validation message; no provider call | P0 |
| TC-003 | Provider | Valid provider response | Jobs normalized correctly | P0 |
| TC-004 | Provider | Provider omits salary | Salary omitted or marked unavailable | P0 |
| TC-005 | Provider | Provider timeout | Friendly error; app remains usable | P0 |
| TC-006 | Provider | Rate limit response | Rate-limit message; no retry loop | P0 |
| TC-007 | Provider | Malformed JSON | Safe error; no crash | P0 |
| TC-008 | Results | Duplicate provider record | Duplicate handled by stable identity | P1 |
| TC-009 | Details | Open result | Correct job details displayed | P0 |
| TC-010 | Apply | Valid HTTPS apply URL | Exact destination opens | P0 |
| TC-011 | Apply | Missing/invalid URL | Apply action unavailable with explanation | P0 |
| TC-012 | Cache | Fresh cache entry | Cached results served and labelled | P0 |
| TC-013 | Cache | Stale cache after API failure | Stale/cached status and timestamp shown | P0 |
| TC-014 | Demo | Demo dataset enabled | All sample records visibly labelled | P0 |
| TC-015 | Resume | Upload valid text PDF | Text extracted | P0 |
| TC-016 | Resume | Upload valid DOCX | Text extracted | P0 |
| TC-017 | Resume | Unsupported file | Rejected with clear message | P0 |
| TC-018 | Resume | Corrupt or encrypted PDF | Graceful error | P0 |
| TC-019 | Resume | Scanned image-only PDF without OCR | Explain no selectable text was found | P0 |
| TC-020 | Skills | Known skills in resume | Normalized skills extracted | P0 |
| TC-021 | Skills | Skill appears only as substring of another word | False positive avoided where possible | P1 |
| TC-022 | Matching | Resume and job have same skills | High score and matched skills shown | P0 |
| TC-023 | Matching | No shared skills | Low/zero score and explanation shown | P0 |
| TC-024 | Matching | Job description has no extractable skills | Score withheld or marked insufficient | P0 |
| TC-025 | Matching | Duplicate skills in text | Duplicates do not inflate score | P0 |
| TC-026 | Library | Save a job | Record persists in SQLite | P1 |
| TC-027 | Library | Save same job twice | No duplicate saved record | P1 |
| TC-028 | Library | Update user status | Status persists and is user-managed | P1 |
| TC-029 | Privacy | Inspect application logs | No API key or resume content logged | P0 |
| TC-030 | Setup | Follow README on clean environment | App installs and starts | P0 |

## 5. Recommendation Algorithm Tests

For the baseline formula:

`score = matched_unique_job_skills / total_unique_job_skills × 100`

Test:
- Job skills empty → no score; insufficient data.
- Resume skills empty → 0 or “upload/parse resume” state.
- All job skills in resume → 100.
- No overlap → 0.
- Partial overlap → correct ratio.
- Duplicate terms → counted once.
- Case and supported aliases → normalized consistently.

If the algorithm changes, update these cases and the formula in TRD.

## 6. Provider Smoke Tests

Run only when explicitly requested or during integration verification:
- Confirm credentials are valid.
- Confirm a simple query returns expected response structure.
- Confirm regional query behavior.
- Confirm original listing/application link semantics.
- Confirm quota and rate-limit response behavior.

Record date, provider, query used, result summary, and any restrictions. Never record secret values.

## 7. UI Review Checklist

- [x] Navigation works. *(Verified via Streamlit `AppTest` across all 6 pages.)*
- [x] Page titles and section hierarchy are consistent. *(Verified via `AppTest`.)*
- [x] Search form is clear. *(Verified via `AppTest`.)*
- [x] Job cards are readable. *(Verified via `AppTest`.)*
- [x] Filters are usable. *(Verified via `AppTest` and unit tests.)*
- [x] Loading states appear. *(Verified via `AppTest`.)*
- [x] Empty states explain next steps. *(Verified via `AppTest`.)*
- [x] Error states are understandable. *(Verified via `AppTest`.)*
- [x] Buttons have correct behavior. *(Verified via `AppTest`.)*
- [x] Live/cached/demo labels are visible. *(Verified via `AppTest`.)*
- [x] Match score is explained. *(Verified via `AppTest` and unit tests.)*
- [ ] Layout remains usable at common desktop and narrow widths. *(NOT VERIFIED in visual browser — `chrome_devtools` MCP unavailable in session.)*
- [ ] Text contrast and focus states are acceptable. *(NOT VERIFIED in visual browser — `chrome_devtools` MCP unavailable in session.)*

## 8. Test Result Log

| Date | Build/Commit | Tests Run | Passed | Failed | Notes |
|---|---|---|---|---|---|
| 2026-12-08 | `0.6.0-phase6` (working tree) | 50 unit + `AppTest` (`tests/unit`) + 1 live Jooble E2E + clean-venv install probe | 50 | 0 | All automated unit/UI tests, live Jooble India query, and clean-venv startup (`/_stcore/health` `200 ok`) passed. Visual browser width/contrast check and Adzuna live API (`ADZUNA_*` unset) not executed. |

Do not change this row to “passed” until actual tests have been executed.
