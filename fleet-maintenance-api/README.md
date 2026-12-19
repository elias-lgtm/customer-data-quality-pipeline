# Fleet & Maintenance Management API

A REST API for registering vehicles and drivers, scheduling trips, tracking odometer readings, and planning vehicle maintenance.

## Features
- Vehicle registry with unique registration numbers and odometer readings
- Driver registry with unique licence numbers
- Trip scheduling with time-overlap checks for vehicles and drivers
- Trip workflow: scheduled, in progress, completed, cancelled
- Odometer validation when completing a trip
- Maintenance scheduling and cost estimates
- Filter trips by status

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

## Endpoints
- POST/GET /vehicles
- POST/GET /drivers
- POST/GET /trips
- PATCH /trips/{trip_id}/status
- POST/GET /maintenance
- GET /health

## Scope
Educational fleet workflow. It does not include GPS tracking, fuel-card integrations, route optimization, regulatory inspections, or production-grade concurrent dispatch locking.

## Author
Elias Abdu — https://github.com/elias-lgtm
