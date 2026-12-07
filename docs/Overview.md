# JobLens AI — Project Overview

**Document status:** Baseline  
**Version:** 1.0  
**Last updated:** 2026-12-07

## 1. Product Summary

JobLens AI is a college-project job search and resume-based job recommendation application. It helps a job seeker discover relevant vacancies through manual search, upload a resume, understand the skills detected in that resume, and receive job recommendations based on the overlap between their profile and job requirements.

The product combines two primary workflows:

1. **Manual job discovery:** A user searches for jobs by role, location, experience level, and other supported filters.
2. **Resume-based discovery:** A user uploads a PDF or DOCX resume. The system extracts relevant text and skills, compares them with available job descriptions, and ranks suitable jobs.

Job listings should come from external job-search providers where available. The user applies through the original application link supplied by the provider; JobLens AI does not submit applications on the user's behalf.

## 2. Problem Statement

Job seekers often search across multiple listings and manually compare each vacancy with their own skills and experience. This can be time-consuming, particularly for students and freshers who may not know which job titles fit their current skills.

JobLens AI aims to bring job discovery and a basic, explainable resume-to-job comparison into one interface.

## 3. Product Vision

Provide a polished, easy-to-demonstrate job discovery experience that makes it straightforward to:
- Search for real job listings.
- Review job requirements and application destinations.
- Upload a resume and inspect extracted skills.
- See ranked job suggestions with understandable match explanations.
- Save interesting vacancies for later.

## 4. Target Users

### Primary users
- College students.
- Fresh graduates and entry-level job seekers.
- Users exploring internships and junior roles.

### Secondary users
- Demonstrators, faculty members, and evaluators reviewing the college project.

## 5. Core User Journey

1. User opens the dashboard.
2. User searches for a role such as “Python Developer” and a location such as “India”.
3. The application requests matching listings from the configured job provider.
4. User reviews result cards and opens a job detail view.
5. User selects **Apply Now** and is redirected to the provider's original application URL.
6. Alternatively, the user uploads a resume.
7. The application extracts resume text and skills.
8. Available jobs are compared against the extracted profile.
9. The user reviews ranked recommendations and match explanations.
10. The user can save jobs to their library.

## 6. Scope

### In scope
- Dashboard and navigation.
- Manual job search with supported filters.
- External job API integration.
- Job result cards and job detail view.
- External application-link redirection.
- PDF and DOCX resume upload and text extraction.
- Basic skill extraction from resume text.
- Explainable, skills-based job matching.
- Match percentage or score, clearly described as an estimate.
- Saved jobs and saved-job status management.
- Search history where practical.
- SQLite persistence for local development and demonstration.
- Cached results and a clearly labelled demo/fallback mode.
- Modern, responsive-feeling visual design within Streamlit's capabilities.

### Out of scope for the initial release
- Applying to jobs automatically.
- Creating or managing employer accounts.
- Employer job posting portal.
- Real-time recruiter messaging.
- Guaranteed job eligibility or hiring predictions.
- Paid subscriptions or payments.
- Background scraping of websites that do not provide permitted access.
- Production-grade multi-tenant account infrastructure.
- Claims that every listing is currently open unless the source confirms it.

## 7. Product Principles

1. **Truthful job data:** Live, cached, and sample data must be distinguishable.
2. **Transparent recommendations:** Explain which skills matched and which were missing.
3. **User-controlled application:** Apply actions open the original destination.
4. **Privacy-conscious resume handling:** Do not expose uploaded resume content in logs or public pages.
5. **Graceful degradation:** If an API is unavailable, show a useful message and eligible cached results.
6. **Demo reliability:** The project should remain demonstrable even if an external service is temporarily unavailable.
7. **No fake functionality:** UI elements must work, be disabled with an explanation, or be explicitly labelled as illustrative.

## 8. Success Criteria

The initial project is considered demonstration-ready when:
- A user can submit a job search and receive provider-sourced listings when the provider is available.
- Search filters are applied correctly or their limitations are communicated.
- A job detail view shows the available source data without inventing missing fields.
- Apply Now opens the job's original application URL.
- A valid PDF or DOCX resume can be uploaded and parsed.
- Extracted skills are displayed for user inspection.
- Recommendations are ranked using a documented matching method.
- The match score can be explained from the underlying comparison.
- Users can save and revisit jobs.
- API failures and empty results are handled without crashing.
- Cached/demo records are visibly identified.
- Core flows pass the tests listed in `Testing.md`.

## 9. Assumptions and Open Decisions

- Streamlit with Python is the baseline UI and application framework for the initial implementation.
- SQLite is the baseline local database.
- Jooble is the proposed primary job provider and Adzuna the proposed secondary provider. JSearch is optional.
- API access, regional coverage, quotas, fields, attribution, storage, and display restrictions must be verified against current provider documentation before implementation.
- Provider response schemas may differ; the application will normalize them into one internal job model.
- Resume matching is an assistive ranking feature, not a guarantee of suitability or employment.

## 10. Related Documents

- `Requirements/PRD.md`
- `Requirements/TRD.md`
- `Planning/Implementation_Plan.md`
- `Implementation.md`
- `Testing.md`
- `Deployment.md`
- `Glossary.md`
- `Development_Checklist.md`
