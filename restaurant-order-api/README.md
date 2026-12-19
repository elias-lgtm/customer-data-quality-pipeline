# Restaurant Ordering & Kitchen API

A backend service for managing a restaurant menu, placing customer orders, tracking stock, and moving orders through a kitchen workflow.

## Features
- Maintain categorized menu items and available quantities
- Place multi-item orders
- Calculate order totals using decimal amounts
- Prevent ordering unavailable or insufficient stock
- Track placed, preparing, ready, completed, and cancelled states
- Restore item stock when an order is cancelled before completion

## Run
Python 3.10+, FastAPI, SQLAlchemy 2.x and SQLite.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000/docs.

## Endpoints
- POST/GET /menu
- POST/GET /orders
- PATCH /orders/{order_id}/status
- GET /health

## Scope
Educational restaurant workflow API. It does not include payment integration, table reservations, delivery dispatch, tax configuration, or a production kitchen display. Stock reservation needs a concurrency-safe deployment database and review before production use.

## Author
Elias Abdu — https://github.com/elias-lgtm
