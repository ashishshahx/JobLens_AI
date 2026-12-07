# Implementation Plan

**Product:** JobLens AI  
**Version:** 1.0  
**Status:** Proposed execution plan

## 1. Delivery Strategy

Build and validate the smallest complete workflow first:

**Search a job → show source listing → open details → redirect to original application link.**

Then add resume processing and recommendations. Polish the UI throughout, but do not allow visual work to hide incomplete core behavior.

Each phase has an exit gate. Do not begin the next phase until the current phase's critical acceptance checks pass.

## 2. Phases

### Phase 0 — Repository and Environment Audit
**Goal:** Establish a clean, reproducible project foundation.

Tasks:
- Inspect the current repository before changing or deleting files.
- Identify existing useful code and dependencies.
- Confirm Python version.
- Create or update the documented folder structure.
- Create virtual environment instructions.
- Add `.gitignore` and `.env.example`.
- Add basic application entry point and health check.
- Confirm app starts locally.

Deliverables:
- Reproducible environment.
- Initial README setup.
- Initial checklist.

Exit criteria:
- App starts from documented commands.
- No secrets are committed.
- Existing files are not deleted without an explicit migration decision.

### Phase 1 — UI Foundation and Design System
**Goal:** Build the visual shell and page navigation.

Tasks:
- Define palette, typography, spacing, buttons, badges, cards, and status styles.
- Implement navigation.
- Build responsive dashboard shell and empty states.
- Add Find Jobs, Resume Analyzer, Recommendations, Library, and Settings page shells.
- Use only clearly labelled placeholder/demo content during UI development.

Exit criteria:
- All navigation works.
- Layout is consistent.
- No decorative control falsely appears functional.
- Demo content is labelled.

### Phase 2 — Job Provider Research and Integration
**Goal:** Fetch real listings from at least one verified provider.

Tasks:
- Verify Jooble API access and current terms.
- Record endpoint, authentication, query parameters, response schema, quotas, attribution and retention rules.
- Implement provider adapter.
- Normalize provider responses.
- Add request timeout and error handling.
- Add search submission and results view.
- Verify source links and apply URL semantics with real responses.
- Verify Adzuna and integrate if access/terms are suitable.
- Evaluate JSearch only if needed.

Exit criteria:
- At least one provider returns real listings in a live test.
- Source/provider is visible.
- Missing data is not fabricated.
- Provider errors are handled.
- Apply URL is preserved exactly and validated.

### Phase 3 — Job Details, Filters, Cache and Fallback
**Goal:** Make job discovery reliable and demonstrable.

Tasks:
- Build job detail view.
- Add supported filters.
- Add cache key, TTL, and provenance.
- Prevent repeated API calls on rerender.
- Add cached/stale result indicators.
- Add explicit demo-data mode with labelled sample records.
- Add Apply Now redirect.

Exit criteria:
- Search, detail and redirect work end-to-end.
- Cached records show their age/status.
- Demo data cannot be confused with live vacancies.
- API outage does not crash the app.

### Phase 4 — Resume Upload and Parsing
**Goal:** Extract text and skills from supported resumes.

Tasks:
- Implement PDF and DOCX upload validation.
- Add configurable file-size limit.
- Extract text.
- Handle encrypted, malformed, scanned, empty, and unsupported files.
- Build skill dictionary and normalization.
- Display extracted skills.
- Add user correction/editing only if time allows.

Exit criteria:
- Valid text-based PDF and DOCX fixtures parse.
- Invalid files fail gracefully.
- Resume content is not logged.
- Extracted skills are visible and reviewable.

### Phase 5 — Recommendation Engine
**Goal:** Rank available jobs against the resume profile.

Tasks:
- Extract/normalize job skills from descriptions.
- Implement documented skill-overlap score.
- Add matched/missing skill explanations.
- Handle insufficient job descriptions.
- Rank jobs and integrate Recommendations page.
- Add unit tests for score boundaries and edge cases.

Exit criteria:
- Same input produces deterministic output.
- Score formula is documented.
- Scores are not described as hiring probability.
- Recommendations show evidence for the match.

### Phase 6 — SQLite Persistence and Library
**Goal:** Persist saved jobs and useful user activity.

Tasks:
- Initialize SQLite schema.
- Implement repositories.
- Save/unsave jobs.
- Prevent duplicates.
- Add user-managed status labels.
- Add search history if time permits.
- Add clear/reset controls as appropriate.

Exit criteria:
- Saved jobs persist after restart.
- Library filters work.
- Status labels do not imply actual application submission.

### Phase 7 — Quality, Security and Demonstration Readiness
**Goal:** Validate the full project.

Tasks:
- Run unit and integration tests.
- Test provider failures and rate limits.
- Test application links.
- Test resume fixtures.
- Test recommendation results.
- Review secrets and logs.
- Test fresh setup using README.
- Prepare demo dataset and demo script.
- Update all documentation and checklist.

Exit criteria:
- All P0 tests pass or known limitations are clearly documented.
- App can be launched from clean setup instructions.
- Live, cached, and demo data are visibly distinct.
- No fake application-success claim is shown.

## 3. Priority Matrix

| Feature | Priority | Phase |
|---|---|---|
| App setup | P0 | 0 |
| Premium-feeling UI shell | P1 | 1 |
| Manual job search | P0 | 2 |
| Live provider data | P0 | 2 |
| Job details | P0 | 3 |
| Apply redirect | P0 | 3 |
| Cache and fallback | P0 | 3 |
| Resume upload | P0 | 4 |
| Resume parsing | P0 | 4 |
| Skill extraction | P0 | 4 |
| Job recommendations | P0 | 5 |
| Match explanation | P0 | 5 |
| Saved jobs | P1 | 6 |
| Search history | P2 | 6 |
| Theme toggle | P2 | 1 |
| Advanced profile settings | P2 | Later |

## 4. Dependencies

- Provider integration depends on verified API access and terms.
- Job details and Apply Now depend on normalized source URLs.
- Recommendations depend on both resume skill extraction and job description/skill extraction.
- Cache behavior depends on provider retention rules.
- Dashboard metrics depend on real persisted data.
- Deployment depends on a successful clean-environment test.

## 5. Vibe-Coding Workflow

For each phase:
1. Read the relevant docs.
2. Ask the coding agent to inspect the repository and report the plan.
3. Approve the plan before destructive or broad changes.
4. Implement one bounded task at a time.
5. Run tests and inspect the actual UI.
6. Fix failures before marking the task complete.
7. Update `Implementation.md`, `Testing.md`, and `Development_Checklist.md`.
8. Commit or checkpoint a working state.

The agent must not claim a feature is complete based only on code generation. It must provide test evidence.

## 6. Change Control

When scope or architecture changes:
- Record the decision and reason.
- Update PRD if user-visible behavior changes.
- Update TRD if architecture/data/security changes.
- Update implementation plan if sequence or dependencies change.
- Update tests and checklist.
- Mark superseded decisions clearly; do not silently retain conflicting instructions.

## 7. Demonstration Plan

Suggested sequence:
1. Open dashboard and explain product purpose.
2. Search for a role and location.
3. Show provider-sourced job cards and source label.
4. Open a job detail.
5. Click Apply Now and show external destination.
6. Upload a sample text-based resume.
7. Show extracted skills.
8. Open recommendations and explain matched skills and score.
9. Save a job and show it in Library.
10. Demonstrate cached/fallback behavior with clear status labels.

Use a prepared, permission-compliant sample resume that contains no real person's sensitive information.
