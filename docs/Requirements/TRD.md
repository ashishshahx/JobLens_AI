# Technical Requirements Document (TRD)

**Product:** JobLens AI  
**Version:** 1.0  
**Status:** Proposed baseline; validate provider terms before implementation

## 1. Technical Overview

The initial implementation uses Streamlit as the user interface and Python modules for application services. SQLite provides local persistence. External job providers supply job data. Resume parsing and matching are implemented as separate services.

### Proposed stack

| Layer | Technology | Responsibility |
|---|---|---|
| UI | Streamlit | Pages, forms, navigation, state |
| Styling | Custom CSS / Streamlit components | Visual design system |
| Application logic | Python | Orchestration and business rules |
| HTTP | Requests or httpx | Provider API calls |
| Persistence | SQLite | Saved jobs, cache, searches |
| Resume PDF | PyMuPDF or equivalent | Text extraction |
| Resume DOCX | python-docx | Text extraction |
| Matching | Python, scikit-learn optional | Skill overlap and text similarity |
| Charts | Plotly | Optional dashboard visualizations |
| Configuration | python-dotenv / Streamlit secrets | Environment configuration |
| Testing | pytest | Unit and integration tests |

Exact dependency versions shall be pinned in the dependency file after compatibility testing.

## 2. High-Level Architecture

```text
                    USER
                     |
               STREAMLIT UI
                     |
             APPLICATION SERVICES
       _____________|________________
      |             |                |
  Job Search    Resume Service   Saved Jobs
      |             |                |
 Provider Layer  Text Extractor    Repository
      |             |                |
 Jooble/Adzuna   Skill Extractor    SQLite
 Optional JSearch    |
      |          Matching Engine
      |             |
 Normalizer <--- Job Pool
      |
 Cache Service
      |
    SQLite
```

## 3. Suggested Project Structure

```text
JobLens-AI/
├── app.py
├── pages/
│   ├── dashboard.py
│   ├── find_jobs.py
│   ├── job_details.py
│   ├── resume_analyzer.py
│   ├── recommendations.py
│   ├── library.py
│   └── settings.py
├── src/
│   ├── config/
│   │   └── settings.py
│   ├── providers/
│   │   ├── base.py
│   │   ├── jooble.py
│   │   ├── adzuna.py
│   │   └── jsearch.py
│   ├── jobs/
│   │   ├── models.py
│   │   ├── normalizer.py
│   │   ├── search_service.py
│   │   └── cache_service.py
│   ├── resume/
│   │   ├── parser.py
│   │   ├── skill_extractor.py
│   │   └── profile.py
│   ├── matching/
│   │   ├── scorer.py
│   │   └── explanations.py
│   ├── database/
│   │   ├── connection.py
│   │   ├── schema.sql
│   │   └── repositories.py
│   └── utils/
│       ├── validation.py
│       └── url_safety.py
├── assets/
│   ├── styles/
│   └── images/
├── data/
│   └── demo_jobs.json
├── tests/
│   ├── unit/
│   ├── integration/
│   └── fixtures/
├── docs/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

This is a proposed structure, not a claim that these files already exist. Keep the implementation smaller if a module does not yet justify its own file.

## 4. Core Internal Data Models

### 4.1 Normalized Job

All provider responses shall be converted into one internal representation.

| Field | Type | Required | Notes |
|---|---|---:|---|
| id | string | Yes | Stable provider + provider job ID where possible |
| provider | string | Yes | Jooble, Adzuna, JSearch, or demo |
| provider_job_id | string | No | Original provider identifier |
| title | string | Yes | Source title |
| company | string | No | Source company |
| location | string | No | Source location |
| description | text | No | Source description/snippet |
| salary_min | number | No | Only if supplied and parsed safely |
| salary_max | number | No | Only if supplied and parsed safely |
| salary_currency | string | No | Preserve source currency |
| employment_type | string | No | Source field or normalized value |
| posted_at | datetime/string | No | Preserve timezone/format where possible |
| source_url | string | No | Original listing/source URL |
| apply_url | string | No | Only if provider supplies a valid destination |
| fetched_at | datetime | Yes | UTC timestamp |
| data_status | string | Yes | live, cached, or demo |
| raw_payload | JSON | No | Store only if provider terms permit and it is useful |

Do not assume every provider supplies every field.

### 4.2 Resume Profile

- `id`
- `filename` (metadata only; avoid unnecessary retention)
- `extracted_text` (prefer in-memory processing; persist only with a clear need and consent)
- `skills` (normalized list)
- `created_at`
- `parse_status`

Prefer not to store full resume text or original files in SQLite for the initial release.

### 4.3 Recommendation Result

- `job_id`
- `score`
- `matched_skills`
- `missing_skills`
- `scoring_method`
- `generated_at`

## 5. Provider Integration Design

### 5.1 Provider Adapter Pattern

Create a common provider interface, for example:
- `search_jobs(query, location, filters) -> provider response`
- `normalize_job(raw_job) -> NormalizedJob`
- `health_check() -> status` where supported

Provider-specific request construction and response parsing must remain inside each adapter. The UI must not depend on provider-specific field names.

### 5.2 Provider Rollout

1. Verify Jooble API registration, key requirements, regional search, request schema, quotas, response fields, attribution, and permitted caching.
2. Implement Jooble adapter and test with a small number of requests.
3. Verify Adzuna access and its current India coverage/terms; implement only after confirmation.
4. Consider JSearch only if it adds useful coverage and its current plan/terms suit the demonstration.
5. Do not assume the previously discussed free quotas are current. Record verified limits and verification date in `docs/Provider_Notes.md` if added.

### 5.3 Rate Limits and Resilience

- Set request timeouts.
- Handle HTTP status codes explicitly.
- Respect provider rate-limit responses and `Retry-After` when supplied.
- Do not retry indefinitely.
- Use bounded exponential backoff only for transient failures.
- Cache successful results where permitted by provider terms.
- Do not send duplicate API requests on Streamlit reruns.
- Use a provider-specific configuration flag to enable/disable adapters.

## 6. Job Search and Cache Flow

1. Validate search query and location.
2. Create a normalized search key from query, location, and relevant filters.
3. Check local cache and its freshness.
4. If cache is fresh and provider terms permit, serve cached results with a “Cached” indicator.
5. Otherwise call enabled provider(s).
6. Normalize results and deduplicate carefully.
7. Persist cache metadata and eligible fields according to provider terms.
8. Return results with provenance: provider, fetched time, and live/cached status.
9. If provider fails, use eligible stale cache only with an explicit stale/cached label.
10. If no eligible records exist, show an error/empty state or optional labelled demo records.

Do not merge records from multiple providers in a way that loses their source attribution.

## 7. Resume Processing Pipeline

```text
Uploaded File
     |
File Validation
     |
PDF / DOCX Parser
     |
Extracted Text
     |
Text Cleanup
     |
Skill Dictionary Matching
     |
Normalized Resume Profile
     |
Job Matching Engine
     |
Ranked Recommendations + Explanation
```

### Validation
- Accept only configured PDF/DOCX extensions and MIME/content checks where practical.
- Apply a maximum upload size.
- Handle malformed and encrypted PDFs.
- Never execute uploaded content.
- Do not write temporary files to a public directory.
- Clean up temporary files after processing.

### Skill extraction
Use a curated, version-controlled skill dictionary. Normalize common variants (for example, “js” to “JavaScript” only when context supports it). Use token/phrase boundaries to reduce false positives. Keep the extracted list visible to the user.

OCR is not part of the initial scope. Scanned PDFs should return an explanatory message unless OCR is separately approved.

## 8. Recommendation Algorithm

The initial recommendation engine should be deterministic and explainable.

### Suggested baseline: skill overlap

Let:
- `R` = set of normalized skills detected in the resume.
- `J` = set of normalized skills detected in the job description.
- `M` = `R ∩ J`.

A simple overlap score can be:

`skill_match = |M| / |J| × 100`

If `J` is empty, do not calculate a misleading score; show “Insufficient job description”.

Potential refinements:
- Weight explicit required skills more than optional skills, only if the source description can be parsed reliably.
- Add TF-IDF/cosine similarity as a secondary text similarity signal.
- Normalize and cap scores to 0–100.
- Keep score components available for explanation.

For the first implementation, use skill overlap as the primary score. Do not claim that the percentage is an employer assessment, hiring probability, or guarantee of eligibility.

### Recommendation output
- Match score.
- Matched skills.
- Missing skills (only when job skills were extracted reliably).
- Short explanation.
- Scoring method/version.

## 9. SQLite Database Design

Suggested tables:

### `jobs_cache`
Stores eligible normalized job data and cache metadata.
- `id` primary key
- `provider`
- `provider_job_id`
- `search_key`
- `title`
- `company`
- `location`
- `description`
- `salary_min`
- `salary_max`
- `salary_currency`
- `employment_type`
- `posted_at`
- `source_url`
- `apply_url`
- `fetched_at`
- `expires_at`
- `data_status`

### `saved_jobs`
- `id` primary key
- `job_id`
- `provider`
- `provider_job_id`
- `title`
- `company`
- `location`
- `apply_url`
- `saved_at`
- `user_status`

A snapshot of minimum job details may be needed so saved items remain understandable after cache expiry. Retain only what provider terms permit.

### `search_history`
- `id`
- `query`
- `location`
- `filters_json`
- `searched_at`

### `app_settings` (optional)
For non-secret user preferences only. Never store API secrets here.

Use parameterized SQL, transactions, indexes for common lookup fields, and schema migrations or versioned initialization.

## 10. Streamlit UI and State

- Keep page rendering separate from service logic.
- Use `st.session_state` only for transient UI state such as selected job, current resume profile, and current results.
- Do not use session state as the only persistent storage for saved jobs.
- Cache provider calls carefully with explicit TTL and cache-key behavior.
- Clear or invalidate UI cache when a user requests a refresh.
- Avoid storing sensitive resume text in long-lived global caches.
- Provide accessible labels and clear status indicators.

## 11. UI Design System

Design direction: modern AI career SaaS.

### Visual principles
- Strong typographic hierarchy.
- Consistent spacing scale.
- Restrained palette with one primary accent and semantic success/warning/error colors.
- High-quality job cards with title, company, location, tags, and match indicator.
- Clear primary and secondary actions.
- Sidebar or compact navigation with active state.
- Consistent buttons, badges, filters, inputs, and empty states.
- Responsive layout within Streamlit's limitations.
- Avoid excessive gradients, decorative clutter, and fake data visualizations.

### Pages
1. Dashboard.
2. Find Jobs.
3. Job Details (page or detail panel).
4. Resume Analyzer.
5. Recommendations.
6. My Library.
7. Settings/About (optional).

### Content integrity
- Real metrics must come from actual application data.
- Demo/sample metrics must be labelled.
- Charts should be omitted or show a useful empty state when there is no data.
- Do not fill dashboard space with fabricated user activity.

## 12. Security and Privacy

- Store secrets in environment variables or Streamlit secrets.
- Include `.env.example` with placeholder values only.
- Add `.env`, local databases containing user data, uploads, and generated secrets to `.gitignore` as appropriate.
- Never commit API keys.
- Avoid logging resume content or personal contact information.
- Validate outbound URLs before rendering Apply Now.
- Permit only safe URL schemes such as HTTPS (and HTTP only if explicitly justified).
- Do not construct application URLs from guessed patterns.
- Keep database access parameterized.
- Explain local storage behavior to the user.
- Provide clear/reset controls for locally stored user data if persisted.

## 13. Configuration

Proposed environment variables (names may be adjusted to provider requirements):

```env
APP_ENV=development
DATABASE_PATH=data/job_lens.db
CACHE_TTL_MINUTES=60
REQUEST_TIMEOUT_SECONDS=15
MAX_RESUME_SIZE_MB=5

JOOBLE_API_KEY=
ADZUNA_APP_ID=
ADZUNA_APP_KEY=
JSEARCH_API_KEY=
```

Only configure credentials for providers actually approved and integrated. Verify the current authentication format from official provider documentation. Never place secrets in source code.

## 14. Observability and Logging

Log:
- Search start/end and duration.
- Provider name and status code category.
- Result count.
- Cache hit/miss.
- Resume parse status, not resume content.
- Recommendation count and algorithm version.

Do not log:
- API keys.
- Full resume text.
- Personal contact details.
- Full raw provider payloads unless necessary, permitted, and safely redacted.

## 15. Technical Risks

| Risk | Mitigation |
|---|---|
| Free API access changes | Verify provider terms and quotas before implementation; keep adapters replaceable |
| Provider unavailable | Cache permitted results and provide labelled fallback |
| Different provider schemas | Normalize through adapter layer |
| Missing apply URL | Disable Apply Now and explain |
| Scanned resume | Explain text extraction limitation; OCR is future scope |
| Poor skill extraction | Show extracted skills and allow correction if implemented |
| Misleading match score | Document formula and show matched/missing skills |
| Streamlit reruns cause excess calls | Cache and control submit actions |
| Provider storage restrictions | Store only permitted fields and retention period |

## 16. Technical Decisions Requiring Verification

- Current Jooble API access and terms for the intended use.
- Current Adzuna API access, India coverage, quotas, attribution and retention rules.
- Whether JSearch is necessary and suitable under its current plan.
- Exact fields and link semantics returned by each provider.
- Provider-specific restrictions on caching and displaying job descriptions.
- Final dependency versions and deployment target.
