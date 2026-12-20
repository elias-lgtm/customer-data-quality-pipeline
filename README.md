# Customer Data Quality & ELT Pipeline

[![Tests](https://github.com/elias-lgtm/customer-data-quality-pipeline/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/elias-lgtm/customer-data-quality-pipeline/actions/workflows/tests.yml)

A Python command-line batch pipeline for validating and cleaning customer CSV data. It normalizes customer identifiers and email addresses, detects duplicate records, separates invalid rows for review, and produces a machine-readable data-quality report.

This project demonstrates practical data validation, defensive input handling, file processing, automated testing, and continuous integration.

## What it does

1. Reads customer records from a CSV file.
2. Checks that required columns are present.
3. Validates field values and data types with Pydantic.
4. Normalizes customer IDs and email addresses.
5. Detects duplicate customer IDs and email addresses.
6. Writes valid records to a clean CSV.
7. Stores rejected records with their original line numbers and rejection reasons.
8. Generates a JSON summary of the results.

## Key features

- **Validation:** required fields, email format, ISO dates, and non-negative decimal lifetime values.
- **Normalization:** trims surrounding whitespace, converts customer IDs to uppercase, and lowercases email addresses.
- **Duplicate detection:** checks customer IDs and email addresses without case sensitivity after normalization.
- **CSV structure checks:** rejects duplicate header names and rows containing more values than the header.
- **Quarantine:** preserves rejected input rows with an explanation for review. Validation reasons avoid repeating rejected field values, but the quarantined original row can still contain personal data and must be protected.
- **Reporting:** records input, accepted, and rejected row counts, plus rejection reasons.
- **Automated checks:** pytest test suite and GitHub Actions workflow on pushes and pull requests to `main`.

## Architecture

The pipeline reads a CSV file, validates and normalizes each record, checks for duplicates, and separates accepted records from rejected ones. It then writes the clean data, quarantine records, and quality summary as separate outputs.

```mermaid
flowchart TD
    A[Customer CSV input] --> B[CSV reader and header checks]
    B --> C[Pydantic field validation]
    C --> D[Normalize IDs and emails]
    D --> E[Duplicate detection]
    E --> F{Record valid and unique?}
    F -- Yes --> G[Accepted records]
    F -- No --> H[Rejected records with line and reason]
    G --> I[customers_clean.csv]
    H --> J[customers_quarantine.json]
    G --> K[Quality summary]
    H --> K
    K --> L[quality_report.json]
```
## Project structure

```text
customer-data-quality-pipeline/
├── sample/
│   └── customers.csv
├── tests/
│   └── test_pipeline.py
├── .github/
│   └── workflows/
│       └── tests.yml
├── pipeline.py
├── pyproject.toml
└── README.md
```

## Requirements

- Python 3.10 or newer
- pip

## Run locally

Clone the repository and enter the project directory:

```bash
git clone https://github.com/elias-lgtm/customer-data-quality-pipeline.git
cd customer-data-quality-pipeline
```

Create and activate a virtual environment:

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

Install the project and development dependencies:

```bash
python -m pip install -e ".[dev]"
```

Run the sample pipeline:

```bash
python pipeline.py sample/customers.csv --output-dir output
```

Run the automated tests:

```bash
python -m pytest -v
```

## Input format

The input CSV must contain these columns:

```csv
customer_id,full_name,email,joined_on,lifetime_value
```

- `customer_id`: non-empty identifier.
- `full_name`: customer name.
- `email`: valid email address.
- `joined_on`: date in `YYYY-MM-DD` format.
- `lifetime_value`: non-negative decimal value.

A small synthetic input file is provided at `sample/customers.csv`.

## Generated outputs

The pipeline creates the output directory if needed and writes:

| File | Purpose |
|---|---|
| `customers_clean.csv` | Validated and normalized customer records |
| `customers_quarantine.json` | Rejected rows, source line numbers, and reasons |
| `quality_report.json` | Input, accepted, and rejected counts with rejection-reason metrics |

If the input file cannot be read or required columns are missing, the command reports a clear error instead of proceeding with output generation.

## Testing and continuous integration

The test suite covers valid-row normalization, duplicate customer IDs, duplicate emails, invalid field values, missing required columns, and a missing input file at the command line.

GitHub Actions runs the tests automatically when code is pushed to `main` or a pull request targets `main`. The status badge at the top links to the workflow runs.

## Scope and limitations

This is a portfolio-scale batch ETL project. It is not a production data platform: it does not connect to a data warehouse, schedule jobs, or provide a PII vault. The sample data is synthetic. Before using a pipeline like this with real customer information, add appropriate access controls, secure storage, logging practices, and data-retention policies.

## Author

**Elias Abdu**  
GitHub: [@elias-lgtm](https://github.com/elias-lgtm)
