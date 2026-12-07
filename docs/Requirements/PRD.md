# Product Requirements Document (PRD)

**Product:** JobLens AI  
**Version:** 1.0  
**Status:** Baseline requirements for implementation

## 1. Purpose

This document defines what JobLens AI must do for its first college-demonstration release. It is the product-level source of truth. Technical implementation details belong in `TRD.md`.

## 2. Goals

- Make manual job search simple and usable.
- Present job listings from permitted external sources.
- Let users upload a resume and inspect extracted profile information.
- Recommend jobs using transparent resume-to-job matching.
- Provide a polished, professional SaaS-style interface.
- Preserve a reliable demonstration path when external APIs are unavailable.

## 3. Non-Goals

- Automatic job applications.
- Job guarantees or hiring predictions.
- An employer/recruiter marketplace.
- Scraping sites against their terms.
- Complex generative-AI career coaching in the initial release.
- A production-scale public service with enterprise identity management.

## 4. Personas

### Persona A — Student / Fresher
Needs internship, trainee, and entry-level roles. May have limited work experience and wants skills-based suggestions.

### Persona B — Early-career Job Seeker
Knows a target role and location, wants to filter listings, compare requirements, and save vacancies.

### Persona C — Project Evaluator
Wants to see a coherent end-to-end demonstration: search, actual listing data, resume upload, recommendation explanation, and application redirect.

## 5. Functional Requirements

Priority definitions: **P0** = essential for demonstration; **P1** = valuable; **P2** = optional enhancement.

### FR-01 — Dashboard (P1)
The application shall provide a dashboard with:
- Welcome/intro section.
- Quick access to job search and resume analysis.
- Summary cards based only on real local application data or clearly labelled sample data.
- Recent searches or recently saved jobs when such data exists.
- A useful empty state for a new user.

The dashboard must not invent live vacancy counts, application counts, or user activity.

### FR-02 — Manual Job Search (P0)
The user shall be able to search by:
- Job title or keywords.
- Location.
- Experience level, if supported by the provider or safely applied after retrieval.
- Job type, if supported by the provider or safely applied after retrieval.

The system shall validate empty or excessively long queries, show loading feedback, and display a clear error or empty state.

### FR-03 — Job Listing Results (P0)
Each result card shall show available fields such as:
- Job title.
- Company.
- Location.
- Employment type.
- Salary, only when supplied by the source.
- Short description.
- Source/provider.
- Posted date, only when supplied.
- Job details/application link availability.

Missing values shall be displayed as “Not provided” or omitted; they shall not be fabricated.

### FR-04 — Job Details (P0)
The user shall be able to open a selected listing and review the available:
- Title and company.
- Location and work arrangement.
- Description.
- Responsibilities and requirements when present in source data.
- Skills/keywords extracted from the job description, labelled as extracted.
- Salary and experience details when available.
- Original source and application destination.

The UI shall distinguish source-provided information from fields inferred by the application.

### FR-05 — Apply Now (P0)
The application shall provide an Apply Now action only when a valid external application URL is available.
- Open the original application destination in a new browser tab/window where supported.
- Do not claim that the application has been submitted.
- If no valid link exists, show a clear unavailable state.
- Do not rewrite or guess application URLs.

### FR-06 — Resume Upload (P0)
The user shall be able to upload supported PDF and DOCX files.
- Enforce a configurable file-size limit.
- Validate file extension and content handling.
- Reject unsupported, empty, corrupted, or unreadable files gracefully.
- Do not execute uploaded files.
- Show upload and processing states.
- Provide a clear option to replace the uploaded resume.

Initial file-size limit: **TBD during implementation**, chosen conservatively and documented in configuration.

### FR-07 — Resume Text Extraction (P0)
The system shall extract text from:
- PDF using a PDF text extraction library.
- DOCX using a DOCX parsing library.

If a PDF is image-only/scanned and no OCR is configured, the system shall explain that text could not be extracted and suggest a text-based PDF/DOCX. OCR is not required for the first release.

### FR-08 — Skill Extraction (P0)
The system shall identify skills from extracted resume text using a maintainable skill dictionary and normalization rules.
- Normalize case and common variants.
- Avoid treating arbitrary substring matches as valid skills where possible.
- Display extracted skills to the user.
- Allow the user to review the detected skill list.
- Clearly state that extraction may miss skills or identify false positives.

Education, experience, and contact details may be extracted only if reliable and useful; they are not required for the first recommendation release.

### FR-09 — Resume-Based Job Recommendations (P0)
The system shall compare the resume profile against available job listings.
- Rank jobs by a documented similarity/matching method.
- Show a match score as an estimate, not a hiring probability.
- Show matched skills and important missing skills when available.
- Explain when a score cannot be calculated due to insufficient job description or resume text.
- Avoid recommending jobs solely because of a shared generic word.

The first release may use a deterministic weighted skill-overlap score, optionally enhanced with TF-IDF/cosine similarity. The final algorithm and formula must be documented in TRD.

### FR-10 — Saved Jobs / Library (P1)
The user shall be able to save and unsave a job.
- Persist saved jobs in SQLite.
- Prevent duplicate saved records for the same normalized provider/job identifier where possible.
- Display saved jobs in a Library page.
- Provide status labels such as “Interested”, “Applying”, and “Applied” as user-managed tracking labels only.
- Do not imply that JobLens AI submitted or verified an application.

### FR-11 — Search History (P2)
The system may store recent search terms, locations, and timestamps locally. Provide a clear-history option if implemented.

### FR-12 — Cache and Fallback Demo Mode (P0)
The system shall cache eligible fetched job results to reduce repeated provider calls and support demonstrations.
- Cache freshness duration shall be configurable.
- Cache records must preserve provider, fetched timestamp, and source URL.
- When serving cached results, show “Cached” and the last-fetched time.
- If no live or cached results are available, an optional sample dataset may be used only in an explicitly labelled “Demo data” mode.
- Demo records must never be presented as current live vacancies.

### FR-13 — Provider Integration (P0)
Initial provider plan:
1. Jooble — proposed primary provider.
2. Adzuna — proposed secondary provider.
3. JSearch — optional, only if access and terms make it useful.

Before integration, verify current API access, credentials, supported regions, quotas, fields, attribution, caching, and display/storage terms. Do not hard-code unverified limits.

### FR-14 — Error and Empty States (P0)
The application shall handle:
- Missing API credentials.
- Network timeout.
- Provider rate limit.
- Provider server error.
- Invalid provider response.
- No matching jobs.
- Missing application URL.
- Resume parse failure.
- Empty resume extraction.
- Database errors where recoverable.

Messages shall be understandable and shall not expose secrets, stack traces, or internal credentials.

## 6. Non-Functional Requirements

### NFR-01 — Usability
Primary workflows should be understandable without technical knowledge. Labels, filters, feedback, and empty states must be clear.

### NFR-02 — Visual Quality
The interface should feel like a modern SaaS product, not an unstyled prototype:
- Consistent typography and spacing.
- Clear hierarchy.
- Cohesive color and component system.
- Modern cards, badges, tabs, and filter controls.
- Responsive layout within Streamlit constraints.
- Accessible contrast and visible focus states.
- Loading, empty, success, and error states.

### NFR-03 — Reliability
External API failure must not crash the app. Cached results should be available where valid.

### NFR-04 — Performance
Use timeouts, caching, pagination or bounded result counts where supported. Avoid unnecessary API calls on every rerender.

### NFR-05 — Security and Privacy
- Keep API keys in environment variables or Streamlit secrets.
- Never commit `.env` files or real credentials.
- Do not log resume text, API keys, or sensitive personal data.
- Validate uploads and external URLs.
- Use parameterized database queries.
- Provide a way to clear locally stored resume/profile data if it is persisted.

### NFR-06 — Maintainability
Separate UI, provider clients, normalization, resume parsing, matching, persistence, and configuration logic.

### NFR-07 — Explainability
Recommendation score and matched/missing skill information must be inspectable.

## 7. Main Use Cases

### UC-01 — Search for a Job
**Precondition:** App is running.  
**Flow:** Enter keyword and location → submit → provider search → normalize results → display listings.  
**Alternate:** API unavailable → show valid cached results with cache label, or a clear error/demo-data state.  
**Postcondition:** User can inspect available results.

### UC-02 — View Job Details
Select a result → show detail panel/page → display source fields and original link.  
**Postcondition:** User understands the role and can proceed to the original source.

### UC-03 — Apply Externally
Select Apply Now → validate URL → open original destination.  
**Postcondition:** User is redirected. No application submission is recorded as completed.

### UC-04 — Analyze Resume
Upload PDF/DOCX → validate → extract text → extract skills → display results.  
**Alternate:** Unsupported/scanned/corrupt file → show actionable message.  
**Postcondition:** User can inspect extracted profile skills.

### UC-05 — Get Recommendations
Use extracted skills → load available job pool → calculate match scores → rank → display matched/missing skills.  
**Alternate:** No jobs or insufficient descriptions → explain that recommendations cannot be calculated yet.  
**Postcondition:** User sees ranked, explainable suggestions where data permits.

### UC-06 — Save a Job
Select Save → persist normalized job record → show saved state → view in Library.  
**Postcondition:** Job remains saved across app restarts.

## 8. Acceptance Criteria

The release meets its core acceptance criteria when:
- [ ] Search accepts a keyword and location and returns normalized results from at least one approved provider when service access is available.
- [ ] Provider name and fetch timestamp are retained.
- [ ] No missing salary/date/company fields are fabricated.
- [ ] Job details can be opened from a result.
- [ ] Apply Now opens the exact valid source URL.
- [ ] PDF and DOCX resume extraction work for text-based test files.
- [ ] Invalid and image-only files produce understandable errors.
- [ ] Skill extraction produces a reviewable list.
- [ ] Recommendation score and matched skills are shown with an explanation.
- [ ] Saved jobs persist in SQLite.
- [ ] API failure is handled and cached results are visibly labelled.
- [ ] Sample/demo jobs, if used, are clearly labelled.
- [ ] Core tests pass and setup instructions work on a clean environment.

## 9. Analytics / Success Measures for Demonstration

Track only what is useful and privacy-safe:
- Search requests completed.
- Results returned.
- Resume parse success/failure.
- Recommendations generated.
- Jobs saved.
- Apply-link click event, if implemented locally.

Do not describe a click as a successful application. Do not show fabricated totals.
