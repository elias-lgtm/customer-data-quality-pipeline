# Job Application Tracker API

A personal backend service for keeping a structured record of companies, job applications, application stages, follow-up dates, and status history.

## Features
- Register companies and optional websites
- Record role title, location, source URL, and work mode
- Track saved, applied, screening, interview, offer, rejected, and withdrawn stages
- Filter applications by status or work mode
- Set follow-up dates
- Keep a status-change history with notes
- Distinguish remote, hybrid, onsite, and unspecified roles

## Run
Python 3.10+, FastAPI, SQLAlchemy 2.x, SQLite.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000/docs.

## Main endpoints
- POST/GET /companies
- POST/GET /applications
- PATCH /applications/{application_id}/status
- GET /applications/{application_id}/history
- GET /health

## Scope
This is a single-user portfolio API. It does not include authentication, browser extensions, job scraping, email integrations, or automatic application submission. Users should manually verify each job listing and employer.

## Author
Elias Abdu — https://github.com/elias-lgtm
