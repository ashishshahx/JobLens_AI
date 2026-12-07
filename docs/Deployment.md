# Installation and Deployment Guide

**Product:** JobLens AI  
**Version:** 1.0  
**Status:** Initial local-development guide

## 1. Supported Initial Environment

The first target is local execution on a developer/college demonstration computer. Exact supported Python version will be pinned after dependency compatibility testing.

## 2. Prerequisites

- Windows, macOS, or Linux.
- Python installed.
- Git (recommended).
- Internet connection for live job search.
- API credentials for whichever provider adapters are enabled.

## 3. Clone or Open the Project

If hosted in Git:

```bash
git clone <YOUR_REPOSITORY_URL>
cd JobLens-AI
```

If already present locally, open a terminal in the project root.

## 4. Create a Virtual Environment

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Windows Command Prompt:

```bat
python -m venv .venv
.venv\Scripts\activate.bat
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

## 5. Install Dependencies

After `requirements.txt` is created and tested:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Do not install unpinned or unnecessary packages just because an AI agent suggests them. Update the dependency file after testing.

## 6. Configure Environment Variables

Create a local `.env` file from `.env.example`:

Windows:

```powershell
Copy-Item .env.example .env
```

macOS/Linux:

```bash
cp .env.example .env
```

Example placeholders:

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

Use only the credentials and variable names required by the verified provider documentation and implemented adapter.

**Security:**
- Never commit `.env`.
- Never paste secret values into source files.
- Do not share service credentials in screenshots or college submissions.
- If a key is exposed, rotate it with the provider.

## 7. Initialize the Database

The application should initialize or migrate the SQLite database on first run. If a manual command is implemented, document the exact command here after implementation.

The database file should be stored in the configured local data directory and excluded from Git if it contains user data.

## 8. Run the Application

```bash
streamlit run app.py
```

The terminal will show the local address. Open it in a browser.

## 9. Demo Mode

If demo mode is implemented:
- Enable it using a clearly named configuration option or UI control.
- Use only prepared sample records.
- Display a persistent “Demo data” label.
- Do not mix demo records with live records without clear per-record provenance.
- Do not imply sample application links are real.

## 10. Troubleshooting

| Problem | Checks |
|---|---|
| `streamlit` command not found | Activate virtual environment and install requirements |
| Module not found | Confirm environment is active; reinstall dependencies |
| API authentication error | Check provider key and current authentication requirements |
| No job results | Check query, location, provider coverage, and API response |
| API rate limit | Stop repeated calls; respect provider quota and retry guidance |
| Resume parse error | Check file type, size, encryption, and whether PDF contains selectable text |
| Database locked | Check for multiple app processes and transaction handling |
| Port already in use | Stop the existing process or use Streamlit's supported server port option |

## 11. College Demonstration Preparation

Before the demonstration:
- Run the app once from the same machine/network.
- Verify provider credentials.
- Perform one live search and inspect result links.
- Prepare a synthetic text-based PDF or DOCX resume.
- Verify resume extraction and recommendation results.
- Save at least one job.
- Verify cached/fallback mode.
- Keep demo data visibly labelled.
- Avoid relying on a single live API request at the last minute.
- Keep secrets out of projected terminal output.

## 12. Production Deployment

Production hosting is not part of the initial required scope. Before public deployment, review:
- Provider terms for public display and caching.
- Secret management.
- Resume retention and deletion.
- HTTPS and secure headers.
- Database persistence and backups.
- File upload limits.
- Authentication and user isolation if multiple users are supported.
- Logging and monitoring.
- Privacy notice and applicable legal requirements.
