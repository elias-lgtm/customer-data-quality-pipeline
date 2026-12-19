# Clinic Appointment & Queue API

A scheduling backend for registering providers and patients, booking appointments, and tracking check-in and completion.

## Features
- Register providers and patients
- Book appointments with date/time validation
- Detect overlapping bookings for the same provider
- Filter appointments by provider or patient
- Track booked, checked-in, completed, and cancelled states
- REST validation and generated Swagger documentation

## Stack
Python 3.10+, FastAPI, SQLAlchemy 2.x, SQLite.

## Run
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000/docs.

## Main endpoints
- POST/GET /providers
- POST/GET /patients
- POST/GET /appointments
- PATCH /appointments/{appointment_id}/status

Appointment timestamps should include timezone information in production integrations. The demo stores datetimes as supplied and is intended for a single timezone deployment.

## Scope
This software only handles administrative scheduling. It does not provide diagnoses, triage, prescriptions, medical advice, or patient-record management. The overlap check is an educational single-process example; production scheduling needs concurrency-safe booking constraints and authentication.

## Author
Elias Abdu — https://github.com/elias-lgtm
