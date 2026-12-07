# JobLens AI — Official API Provider Research

**Date:** 2026-12-07  
**Phase:** Phase 2 — Job Provider Research & Integration  
**Scope:** Verify official documentation, India availability, authentication, request/response schemas, limits, attribution, and error handling for Jooble, Adzuna, and JSearch before adapter implementation.

---

## 1. Summary & Provider Selection

| Provider | Role | India Support | Auth Mechanism | Free Tier / Quota (Documented) | Status |
|---|---|---|---|---|---|
| **Jooble** | **Primary** (`ADR-003`) | Yes, via regional India key & endpoint (`in.jooble.org/api/{api_key}`) | API key in URL path | 100 requests/day per key (resets midnight UTC) | Selected Primary |
| **Adzuna** | **Secondary** (`ADR-003`) | Yes, via country path `jobs/in/search/{page}` | `app_id` & `app_key` query params | Free evaluation tier (dynamic limits in developer dashboard) | Selected Secondary |
| **JSearch (RapidAPI)** | **Optional / Deferred** (`ADR-004`) | Yes, via `country=in` query param | `X-RapidAPI-Host` & `X-RapidAPI-Key` headers | Basic tier: 200 requests/month (hard limit), 1,000 req/hr | Deferred (`ADR-004`) |

> **Important Verification Note:** Public documentation and schemas were verified on `2026-12-07`. Live API smoke tests have **not** yet been run because local `.env` credentials are not configured.

---

## 2. Jooble (Primary Provider)

- **Official Portal:** `https://jooble.org/api/about` (US/global) and `https://in.jooble.org/api/about` (India).
- **India Availability:** Jooble issues **country-scoped API keys**. A key generated on `jooble.org` queries US listings; querying Indian vacancies requires an API key registered on the India domain (`in.jooble.org`). JobLens AI defaults `JOOBLE_API_BASE_URL` to `https://in.jooble.org/api` while allowing configuration override if a user holds another regional key.
- **Endpoint & Method:**
  - `POST https://in.jooble.org/api/{api_key}`
  - Header: `Content-Type: application/json`
- **Authentication & Security Hazard:**
  - The API key is embedded in the **URL path** (`/{api_key}`), not an HTTP header.
  - **Mandatory safeguard:** Exception handlers and loggers must redact/strip the API key from URLs before logging or displaying error messages.
- **Request Body (JSON):**
  - `keywords` *(string, required)*: Job title or search keywords.
  - `location` *(string, optional/empty string allowed)*: City, state, or country.
  - `page` *(integer, optional)*: 1-based page number.
  - `ResultOnPage` *(integer, optional)*: Bounded page size.
- **Response Structure (`jobs` array):**
  - `id` *(string/int)*: Job identifier.
  - `title` *(string)*: Job title.
  - `company` *(string)*: Employer name (may be omitted).
  - `location` *(string)*: Location string.
  - `snippet` *(string)*: Job summary/excerpt (may contain HTML entities/tags).
  - `type` *(string)*: Employment type (e.g., full-time, contract) if supplied.
  - `salary` *(string)*: Unstructured salary text (not split into numeric min/max).
  - `updated` *(string)*: Updated/indexed timestamp.
  - `source` *(string)*: Original partner/source name.
  - `link` *(string)*: Original job URL (`job_url`).
- **Limits, Attribution & Caching:**
  - Free tier: **100 requests/day per key**, resetting at **midnight UTC**.
  - Attribution: Preserve original `link` and Jooble/source attribution alongside listings.
  - Caching: Recommended in Phase 3 to stay within the 100 req/day quota while respecting freshness.
- **Error Responses:** Standard HTTP error statuses (`400`, `401`/`403` invalid key, `429` quota/rate limit, `5xx` server errors) and request timeouts.

---

## 3. Adzuna (Secondary Provider)

- **Official Portal:** `https://developer.adzuna.com`
- **India Availability:** Explicitly supported using ISO country code `in` in the endpoint path (`ADZUNA_COUNTRY=in`).
- **Endpoint & Method:**
  - `GET https://api.adzuna.com/v1/api/jobs/in/search/{page}`
  - Header: `Accept: application/json`
- **Authentication & Security Hazard:**
  - `app_id` and `app_key` passed as **query parameters**.
  - **Mandatory safeguard:** Redact `app_id` and `app_key` from any logged URL or exception text.
- **Key Query Parameters:**
  - `app_id`, `app_key` *(required)*
  - `what` *(string)*: Search keywords.
  - `where` *(string, optional)*: Location (e.g., `Bengaluru`, `Mumbai`, `India`).
  - `results_per_page` *(integer, optional)*: Bounded result count.
- **Response Structure (`results` array):**
  - `id` *(string/int)*: Adzuna job ID.
  - `title` *(string)*: Job title.
  - `company.display_name` *(string)*: Employer name.
  - `location.display_name` *(string)*: Formatted location.
  - `description` *(string)*: Job description.
  - `contract_type` / `contract_time` *(string)*: Employment type (e.g., `permanent`, `full_time`) when supplied.
  - `salary_min`, `salary_max` *(number)*: Numeric salary bounds when supplied (`salary_is_predicted` indicates estimated vs advertised).
  - `created` *(string)*: ISO 8601 timestamp.
  - `redirect_url` *(string)*: Tracking/landing URL required for Apply Now redirection.
- **Limits, Attribution & Terms:**
  - Free evaluation tier with no payment details required; exact limits are displayed per account in the Adzuna developer dashboard (`429 Too Many Requests` when exceeded).
  - Commercial use beyond initial 14-day evaluation requires a commercial agreement.
  - **Attribution requirement:** Display **"Jobs by Adzuna"** attribution and route user clicks through `redirect_url` unmodified.

---

## 4. JSearch via RapidAPI (Optional / Deferred)

- **Endpoint:** `GET https://jsearch.p.rapidapi.com/search`
- **India Availability:** Supported via `country=in` query parameter (defaults to `us` if omitted).
- **Authentication:** `X-RapidAPI-Host: jsearch.p.rapidapi.com` and `X-RapidAPI-Key` headers.
- **Response Highlights:** `data[]` with `job_id`, `job_title`, `employer_name`, `job_description`, `job_employment_type`, `job_apply_link`, `job_posted_at_datetime_utc`, `job_city`/`job_state`/`job_country`.
- **Limits:** Basic free tier is capped at **200 requests/month** (hard limit) and 1,000 req/hr.
- **Decision:** Remains **Deferred** (`ADR-004`); not implemented in Phase 2 since Jooble (primary) and Adzuna (secondary) cover the college-demo requirements.

---

## 5. Sources

- Jooble REST API Portal & Docs: https://jooble.org/api/about and https://in.jooble.org/api/about
- Adzuna Developer Portal: https://developer.adzuna.com
- JSearch on RapidAPI (OpenWeb Ninja): https://rapidapi.com/letscrape-6bRBa3QguO5/api/jsearch
