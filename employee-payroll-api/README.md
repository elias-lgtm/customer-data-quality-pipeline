# Employee Payroll API

A backend API for managing departments, employees, and monthly payroll records. Built with FastAPI, SQLAlchemy, Pydantic, and SQLite.

## Features

- Create and list departments
- Register and retrieve employees
- Activate or deactivate employee records
- Generate a payroll snapshot for an employee and month
- Calculate gross pay, configurable withholding, total deductions, and net pay
- Prevent duplicate payroll records for the same employee and period
- Enforce non-negative amounts and withholding-rate bounds
- Approve payroll and mark approved payroll as paid
- Filter payroll records by employee and period
- Interactive OpenAPI documentation
- Automated API tests using pytest and an in-memory SQLite database

## Important payroll calculation note

The withholding rate is a configurable input. This project does **not** implement or claim compliance with any country's statutory income tax, pension, social insurance, or labor rules. Do not use its calculations to pay real employees without review and configuration by a qualified payroll professional against current applicable rules.

## Technology

- Python 3.10+
- FastAPI
- SQLAlchemy 2.x
- Pydantic
- SQLite
- Pytest and HTTPX

## Setup

### Windows PowerShell

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run the API

```bash
uvicorn app.main:app --reload
```

The API starts at http://127.0.0.1:8000. Interactive documentation is available at http://127.0.0.1:8000/docs.

The application creates `payroll.db` in the project directory and initializes missing tables on startup.

## Run tests

```bash
pytest -q
```

Tests use an isolated in-memory SQLite database.

## Main endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /departments | Create department |
| GET | /departments | List departments |
| POST | /employees | Register employee |
| GET | /employees | List employees |
| GET | /employees/{employee_id} | Retrieve employee |
| PATCH | /employees/{employee_id}/status | Activate/deactivate employee |
| POST | /payroll | Generate monthly payroll |
| GET | /payroll | Filter payroll records |
| GET | /payroll/{payroll_id} | Retrieve payroll record |
| POST | /payroll/{payroll_id}/approve | Approve draft payroll |
| POST | /payroll/{payroll_id}/mark-paid | Mark approved payroll paid |

## Calculation model

- Gross pay = base salary + allowances
- Withholding amount = gross pay × configured withholding rate
- Total deductions = withholding amount + other deductions
- Net pay = gross pay − total deductions

Amounts are represented with decimal fields and rounded to two decimal places for calculations. Payroll records store salary and calculation snapshots for the selected period.

## Project structure

```text
employee-payroll-api/
├── app/
│   ├── __init__.py
│   ├── database.py
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   └── services.py
├── tests/
│   └── test_payroll.py
├── requirements.txt
├── schema.sql
└── README.md
```

## Scope

This is a learning and portfolio project. It currently does not implement authentication, multi-company tenancy, payslip PDF generation, bank integrations, or jurisdiction-specific payroll compliance.

## Author

Elias Abdu — https://github.com/elias-lgtm
