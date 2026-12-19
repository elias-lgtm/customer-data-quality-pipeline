# Inventory & Point of Sale API

A FastAPI service for maintaining a product catalogue, monitoring stock, and recording sales.

## Features
- Create products with unique SKUs and opening stock
- List products and filter low-stock items
- Create checkout transactions with multiple product lines
- Calculate sale totals using decimal currency values
- Decrement stock inside one database transaction
- Reject sales when a product is missing or stock is insufficient
- Browse completed sales and receipt references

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
| Method | Endpoint | Purpose |
|---|---|---|
| POST | /products | Create a product |
| GET | /products | List products; optional low_stock_below filter |
| POST | /sales | Check out a multi-item sale |
| GET | /sales | List receipts |
| GET | /health | Health check |

## Example
Create a product with `POST /products`:
```json
{"sku":"TEA-001","name":"Black Tea","unit_price":"85.00","opening_stock":30}
```
Then check out with `POST /sales`:
```json
{"items":[{"product_id":1,"quantity":2}]}
```

## Scope
This is a portfolio demonstration, not a complete accounting or tax-compliant POS. It does not include authentication, barcode hardware, refunds, cash drawers, fiscal receipts, or multi-terminal concurrency guarantees.

## Author
Elias Abdu — https://github.com/elias-lgtm
