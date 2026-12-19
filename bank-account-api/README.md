# Bank Account API

A learning API for managing customer accounts and recording deposits, withdrawals, transfers, and account ledger entries.

## Features

- Create accounts with an optional opening balance
- List and retrieve accounts
- Deposit and withdraw funds
- Transfer funds between accounts
- Check balances and view transaction ledgers
- Prevent overdrafts and transfers between different currencies
- Record paired transfer entries with a shared reference
- Use decimal monetary values and relational constraints
- Interactive API documentation at `/docs`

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

Install and run:

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs.

The local database `banking.db` is created automatically.

## Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /accounts | Create account |
| GET | /accounts | List accounts |
| GET | /accounts/{id} | Retrieve account |
| POST | /accounts/{id}/deposit | Deposit funds |
| POST | /accounts/{id}/withdraw | Withdraw funds |
| POST | /accounts/{id}/transfer | Transfer between accounts |
| GET | /accounts/{id}/ledger | View account ledger |

## Important scope and safety note

This is an educational portfolio project, not a real banking system. It has no authentication, KYC, fraud controls, payment rails, regulatory reporting, or production-grade concurrency/idempotency guarantees. Do not use it to hold or transfer real money.

## Author

Elias Abdu — https://github.com/elias-lgtm


## Run tests

After installing requirements, run:

```bash
pytest -q
```

The API test suite uses an isolated in-memory SQLite database.
