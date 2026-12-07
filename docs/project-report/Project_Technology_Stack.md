# JobLens AI — Project Technology Stack

**Evidence Status:** Verified from `requirements.txt`, `.venv`, `.streamlit/config.toml`, and source imports  
**Last Verified:** 2026-12-08

---

## 1. Runtime & Core Stack Verification

| Category | Verified Technology | Version | Evidence / Usage Location | Verification Status |
|---|---|---|---|---|
| **Programming Language** | Python (CPython) | `3.12.16` | Project-local `.venv` (`.\.venv\Scripts\python.exe --version`), `type` hints across `src/` and `pages/` | Verified |
| **Frontend UI Framework** | Streamlit | `1.68.0` | `requirements.txt`, `app.py` (`st.set_page_config`, `st.navigation`, `st.Page`), `pages/*.py`, `streamlit.testing.v1.AppTest` | Verified |
| **Styling & Design System** | Custom CSS3 + `Inter` font | CSS3 | `assets/styles/theme.css` injected via `src/ui/styles.py` (`apply_global_styles`), `.streamlit/config.toml`, `src/ui/tokens.py` | Verified |
| **Icons & Illustrations** | Inline Lucide-style SVG | Inline SVG | `src/ui/icons.py` (`lucide_svg`, `hero_laptop_svg`, `about_target_svg`) | Verified |
| **Backend Logic** | Modular Python packages | Python 3.12 | `src/config/`, `src/services/`, `src/providers/`, `src/jobs/`, `src/resume/`, `src/matching/`, `src/database/` (runs inside Streamlit server process; no separate Flask/FastAPI server) | Verified |
| **Database** | SQLite 3 (`sqlite3` stdlib) | Python stdlib `sqlite3` | `data/job_lens.db`, `src/database/schema.sql`, `src/database/connection.py`, `saved_jobs_repo.py`, `resume_repo.py` | Verified |
| **PDF Parsing** | PyMuPDF (`pymupdf`) | `2.2` | `requirements.txt`, `src/resume/parser.py` (`pymupdf.open(stream=raw_bytes, filetype="pdf")`) | Verified |
| **DOCX Parsing** | `python-docx` | `1.2.0` | `requirements.txt`, `src/resume/parser.py` (`docx.Document(io.BytesIO(raw_bytes))`) | Verified |
| **Skills & Section Extraction** | Rule-based Python regex + curated dictionary | Stdlib `re` | `src/resume/skill_extractor.py` (`SKILL_DICTIONARY`, 53 canonical skills with aliases & word-boundary regex) and `_extract_structured_sections()` in `src/resume/parser.py` | Verified |
| **HTTP Client (Job APIs)** | `requests` | `2.34.2` | `requirements.txt`, `src/providers/jooble.py`, `src/providers/adzuna.py` | Verified |
| **Environment Config** | `python-dotenv` + TOML (`tomllib`) | `1.2.4` | `requirements.txt`, `src/config/settings.py` (`load_dotenv`), `.env.example`, `.streamlit/config.toml` | Verified |
| **Recommendation Matching** | Deterministic heuristic scoring | Python stdlib | `src/matching/scorer.py` (`score_job`, `recommend_jobs`) & `src/matching/explanations.py` | Verified |
| **Automated Testing** | Python `unittest`, `unittest.mock`, `AppTest` | Stdlib + Streamlit `1.68.0` | `tests/unit/test_phase1_ui.py` through `test_phase6_library.py` (`54` tests) | Verified |

---

## 2. Direct Dependencies (`requirements.txt`)

```text
streamlit==1.68.0
python-dotenv==1.2.4
requests==2.34.2
pymupdf==2.2
python-docx==1.2.0
```

All five direct dependencies in `requirements.txt` match the installed packages observed in `.venv` via `pip list`.

---

## 3. Notable Transitive Dependencies Installed in `.venv`

Installed automatically alongside the 5 pinned direct packages (not imported directly by application code):
- `uvicorn==0.56.0`, `starlette==1.10.0`, `protobuf==7.36.2`, `pyarrow==26.0.1`, `pandas==3.1.2`, `numpy==2.5.5`, `altair==6.4.0`, `pydeck==0.9.3`, `pillow==13.0.0`, `lxml==6.2.1` (`python-docx` XML parser), `pymupdf_layout==2.2`, `pymupdf4llm==2.2`, `urllib3==2.8.0`, `certifi==2026.11.20`.

---

## 4. Technologies Mentioned in Early Docs but NOT Used in Codebase

For factual accuracy during academic evaluation and viva:
- **Plotly / scikit-learn / spaCy / pytest / JSearch API / OCR (`pytesseract`)**: Mentioned as optional or planned candidates in baseline planning docs (`docs/Requirements/TRD.md`), **not installed** in `requirements.txt` and **not used** in runtime application code. Testing uses Python standard library `unittest` with `unittest.mock` and `streamlit.testing.v1.AppTest`.
- **Separate Backend Framework (Flask / FastAPI / PostgreSQL)**: **Not implemented**. JobLens AI runs as a unified Python + Streamlit multi-page server application with direct modular service calls and local SQLite storage.

---

## 5. Licensing & Configuration Notes

- **`pymupdf==2.2`:** Dual-licensed under AGPL-3.0 / Artifex Commercial License (suitable for academic college project demonstration; commercial proprietary redistribution requires either an Artifex license or switching to a permissive parser such as `pypdf`).
- **`python-docx==1.2.0`, `streamlit==1.68.0`, `requests==2.34.2`, `python-dotenv==1.2.4`:** Permissive licenses (MIT / Apache-2.0 / BSD-3-Clause).
- **Upload Limit Configuration:** Configured to `10 MB` consistently across `.streamlit/config.toml` (`[server] maxUploadSize = 10`), `.env.example` / `.env` (`MAX_RESUME_SIZE_MB=10`), `src/config/settings.py`, and `src/resume/parser.py`.
