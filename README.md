# Customer Data Quality & ELT Pipeline

A Python command-line data pipeline that validates a customer CSV, normalizes identifiers and email addresses, detects duplicate records, quarantines invalid rows, and writes a quality report.

## Features
- Typed record validation with Pydantic
- Email and identifier normalization
- Required-column checks
- Duplicate customer ID and email detection
- Clean CSV output
- Rejected-row quarantine with line numbers and reasons
- JSON quality metrics report
- Automated tests with pytest

## Run
Python 3.10+.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]"
python pipeline.py sample/customers.csv --output-dir output
pytest -q
```

## Input columns
`customer_id,full_name,email,joined_on,lifetime_value`

The date must use ISO format `YYYY-MM-DD`; lifetime value must be a non-negative decimal.

## Outputs
- `customers_clean.csv`
- `customers_quarantine.json`
- `quality_report.json`

## Scope
This is a small batch-ETL portfolio project. It does not connect to a production warehouse, orchestrator, or PII vault. Use synthetic data in demonstrations and define retention/access controls before processing real customer data.

## Author
Elias Abdu — https://github.com/elias-lgtm
