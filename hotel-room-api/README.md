# Hotel Room Management API

A REST API for managing hotel rooms, guests, availability, reservations, check-in, and check-out.

## Features

- Create and list rooms and guests
- Search for rooms available over a date interval
- Check guest capacity and date validity
- Prevent overlapping active reservations for the same room
- Calculate reservation totals from nightly rates and stay duration
- Track reservation status: confirmed, checked in, checked out, cancelled
- Enforce database constraints and foreign keys
- Interactive OpenAPI documentation at `/docs`

## Technology

Python 3.10+, FastAPI, SQLAlchemy 2.x, Pydantic, SQLite.

## Run locally

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Then:

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs.

The local `hotel.db` database is created automatically.

## Workflow

1. Add rooms with room number, type, capacity, and nightly rate.
2. Register a guest.
3. Search `/availability` using check-in, check-out, and guest count.
4. Create a reservation for an available room.
5. Check the guest in, check them out, or cancel a confirmed reservation.

## Important scope note

This is an educational portfolio project. Its availability check is suitable for a single-process SQLite demonstration, but production booking systems need concurrency-safe inventory locking or transaction isolation to prevent simultaneous requests from claiming the same room. It does not include payments, authentication, housekeeping, taxes, or channel-manager integrations.

## Author

Elias Abdu — https://github.com/elias-lgtm


## Run tests

After installing requirements, run:

```bash
pytest -q
```

The API test suite uses an isolated in-memory SQLite database.
