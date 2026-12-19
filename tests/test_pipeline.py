import csv
from pathlib import Path

from pipeline import ingest


def test_pipeline_accepts_valid_rows_and_quarantines_duplicates(tmp_path: Path):
    source = tmp_path / "customers.csv"
    with source.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["customer_id", "full_name", "email", "joined_on", "lifetime_value"],
        )
        writer.writeheader()
        writer.writerow({
            "customer_id": "c-01",
            "full_name": "Ada Lovelace",
            "email": "ADA@example.com",
            "joined_on": "2024-01-15",
            "lifetime_value": "125.50",
        })
        writer.writerow({
            "customer_id": "C-01",
            "full_name": "Duplicate ID",
            "email": "other@example.com",
            "joined_on": "2024-01-15",
            "lifetime_value": "10.00",
        })
        writer.writerow({
            "customer_id": "c-03",
            "full_name": "Invalid Email",
            "email": "not-an-email",
            "joined_on": "2024-01-15",
            "lifetime_value": "10.00",
        })

    report = ingest(source, tmp_path / "out")
    assert report["input_rows"] == 3
    assert report["accepted_rows"] == 1
    assert report["rejected_rows"] == 2

    clean = (tmp_path / "out" / "customers_clean.csv").read_text()
    assert "ada@example.com" in clean
    assert "ADA@example.com" not in clean
    assert (tmp_path / "out" / "customers_quarantine.json").exists()


def test_missing_required_columns_raises(tmp_path: Path):
    source = tmp_path / "bad.csv"
    source.write_text("id,name\n1,Ada\n", encoding="utf-8")
    try:
        ingest(source, tmp_path / "out")
        assert False, "Expected missing-column error"
    except ValueError as error:
        assert "Missing required CSV columns" in str(error)
