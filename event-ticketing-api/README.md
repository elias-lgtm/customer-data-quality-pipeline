# Event Ticketing & Reservation API

A backend service for publishing events, reserving seats/tickets, confirming reservations, and returning unconfirmed inventory.

## Features
- Create and list events
- Track ticket capacity and availability
- Reserve up to 20 tickets per booking
- Generate unique booking references
- Confirm reservations
- Cancel unconfirmed reservations and restore capacity
- Reject reservations when capacity is insufficient

## Stack and run
Python 3.10+, FastAPI, SQLAlchemy 2.x, SQLite.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Docs: http://127.0.0.1:8000/docs

## Workflow
1. Create an event with future start time and ticket capacity.
2. Create a ticket reservation.
3. Confirm it, or cancel it while reserved.
4. Review event availability.

## Scope
This is a booking workflow demonstration, not a payment processor. It does not issue QR codes, integrate payment providers, handle refunds, or provide production-grade distributed inventory locking. Use a concurrency-safe database strategy before production deployment.

## Author
Elias Abdu — https://github.com/elias-lgtm
