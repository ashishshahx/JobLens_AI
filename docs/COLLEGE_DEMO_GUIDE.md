# JobLens AI — College Demonstration Guide

**Version:** 1.0  
**Last updated:** 2026-12-08

---

## 1. Installation (Clean Setup)

1. Ensure **Python 3.12** is installed.
2. Open a terminal in the project root (`JobLens_AI/`) and create a virtual environment:
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```
3. Install pinned dependencies:
   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

---

## 2. Configuring Jooble (Live Job Search)

1. Copy `.env.example` to `.env`:
   ```powershell
   Copy-Item .env.example .env
   ```
2. Register for an India Jooble API key at `https://in.jooble.org/api/about` and add it to `.env`:
   ```env
   JOOBLE_API_KEY=your_key_here
   JOOBLE_API_BASE_URL=https://in.jooble.org/api
   ```
   *(Do not commit `.env` or display API keys during your presentation.)*

---

## 3. Running the Application

```powershell
streamlit run app.py
```

Open the local URL printed by Streamlit (typically `http://localhost:8501`).

---

## 4. Using Demo Mode (No API Credentials Required)

If internet access is unavailable or the daily Jooble quota (`100` requests/day) is reached:
1. Open **Find Jobs** from the sidebar.
2. Select **Demo Mode (Sample Data)** at the top.
3. Click **Load Demo Listings** (or filter by keyword/location).
4. All sample listings are clearly labelled **DEMO MODE** with fictional companies and **Apply Now** disabled.

---

## 5. Step-by-Step Feature Demonstration Script

1. **Dashboard:** Show real local status cards (`Saved Library` count from SQLite, `Resume Profile` status, `Active Data Source`) and quick entry points.
2. **Find Jobs (Live Search):** Enter `"Python Developer"` and `"Bengaluru"`, click **Search Jobs**, and point out the `LIVE · Jooble` provenance banner, `fetched_at` timestamp, and policy note explaining why Jooble listings are not warehoused in SQLite.
3. **Filters & Job Details:** Filter results by keyword/location, click **Clear Filters**, then click **View Details** on a card to show full description, `"Not provided"` fallbacks for missing fields, and **Apply Now** redirecting to the original `in.jooble.org` URL.
4. **Save to Library:** Click **Save** on a job card (or inside **Job Details**).
5. **Resume & Profile:** Upload the synthetic sample resume (`data/sample_resume_synthetic.pdf` — contains no real person's PII). Point out the extracted text character count, normalized skill pills, and dictionary disclaimer.
6. **Recommendations:** Click **View Job Recommendations** (or open **Recommendations** in the sidebar). Explain the deterministic `|M| / |J| × 100` skill-overlap score, **Matched Skills**, **Missing Skills**, alignment preferences, and the note that scores are estimates rather than hiring probabilities.
7. **My Library:** Open **My Library**, filter by watchlist status (`Mark for Watch`, `Watching`, `Watched`), update a job's status, and show that saved jobs persist across app restarts.
8. **Settings:** Open **Settings** → **Application Info & Health** to show runtime health, Python `3.12`, Streamlit `1.68.0`, and non-secret provider configuration flags.

---

## 6. Known Limitations

- **Single live provider configured:** Jooble (`in.jooble.org`) is live-verified; Adzuna is implemented and unit-tested but requires `ADZUNA_APP_ID` / `ADZUNA_APP_KEY` in `.env` for live calls.
- **Jooble SQLite caching disabled by policy:** Public Jooble terms do not explicitly authorize persistent local storage of aggregated listings, so Jooble results are kept in session state only.
- **No OCR for scanned PDFs:** Image-only PDFs return an explanatory message instead of text extraction.
- **Dictionary-based skill matching:** Unlisted niche skills are not extracted automatically.
- **PyMuPDF licensing:** `pymupdf==2.2` is dual-licensed (AGPL-3.0 / Artifex Commercial); suitable for academic/open-source demos, requires commercial licensing or replacement (`pypdf`) for proprietary SaaS use.
- **Visual browser check:** Automated checks used Streamlit `AppTest` and HTTP probes; verify layout visually in Chrome/Edge on the presentation machine.
