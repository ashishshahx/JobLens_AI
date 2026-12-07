# JobLens AI

AI-powered job search and resume-based job recommendation system built as a college project.

## What it does

- Search for jobs manually using keywords and location.
- Display job listings returned by configured external providers.
- View available job details and open the original application destination.
- Upload a PDF or DOCX resume.
- Extract text and identify skills.
- Rank available jobs using an explainable skills-based matching method.
- Save jobs to a local library.
- Use cached results or clearly labelled demo data when live services are unavailable.

## Important limitations

- Job listings depend on external provider availability, regional coverage, credentials, and current terms.
- Apply Now redirects to the original website; JobLens AI does not submit applications.
- Resume matching is an estimate, not a hiring probability or guarantee.
- Scanned/image-only PDFs are not supported unless OCR is separately implemented.
- Cached and sample/demo listings must be visibly labelled and may not represent current vacancies.

## Documentation

Start with:
1. `docs/Overview.md`
2. `docs/Requirements/PRD.md`
3. `docs/Requirements/TRD.md`
4. `docs/Planning/Implementation_Plan.md`

Then review:
- `docs/Implementation.md`
- `docs/Testing.md`
- `docs/Deployment.md`
- `docs/Glossary.md`
- `Development_Checklist.md`

## Project status

Phase 0 (Project Foundation) is complete: the local Python 3.12 virtual environment, baseline directory structure, configuration templates, Git repository, and minimal Streamlit health-check entry point (`app.py`) are verified. Feature phases (UI pages, job provider integrations, resume parsing, matching, and SQLite library) are not yet implemented.

## Local setup

Recommended runtime: **Python 3.12** inside a project-local `.venv`.

### Windows PowerShell

```powershell
# Create and activate virtual environment (or use: uv venv --python 3.12 --seed .venv)
python -m venv .venv
.venv\Scripts\Activate.ps1

# Install dependencies
python -m pip install --upgrade pip
pip install -r requirements.txt

# Optional: copy local environment template
Copy-Item .env.example .env

# Run the application
streamlit run app.py
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
streamlit run app.py
```

See [docs/Deployment.md](docs/Deployment.md) for troubleshooting and configuration details.

## Security

- Keep API credentials in local environment variables or Streamlit secrets.
- Do not commit `.env`, API keys, real resumes, or databases containing personal data.
- Use synthetic/consented resume files for demonstrations.
