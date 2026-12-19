import csv
import json
from pathlib import Path

import pytest

from pipeline import ingest, main


FIELDNAMES = [
    "customer_id",
    "full_name",
    "email",
    "joined_on",
    "lifetime_value",
]


def write_customers_csv(path: Path, rows: list[dict[str, str]]) -> None:
    """Create a customer CSV file for a pipeline test."""
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)


def customer(**overrides: str) -> dict[str, str]:
    """Return a valid customer row, with selected fields overridden."""
    row = {
        "customer_id": "C-01",
        "full_name": "Ada Lovelace",
        "email": "ada@example.com",
        "joined_on": "2024-01-15",
        "lifetime_value": "125.50",
    }
    row.update(overrides)
    return row


def test_pipeline_accepts_valid_row_and_normalizes_values(tmp_path: Path):
    source = tmp_path / "customers.csv"
    output_dir = tmp_path / "out"
    write_customers_csv(
        source,
        [
            customer(
                customer_id=" c-01 ",
                email=" ADA@EXAMPLE.COM ",
            )
        ],
    )

    report = ingest(source, output_dir)

    assert report["input_rows"] == 1
    assert report["accepted_rows"] == 1
    assert report["rejected_rows"] == 0

    with (output_dir / "customers_clean.csv").open(
        newline="", encoding="utf-8"
    ) as handle:
        rows = list(csv.DictReader(handle))

    assert rows[0]["customer_id"] == "C-01"
    assert rows[0]["email"] == "ada@example.com"


def test_pipeline_quarantines_duplicate_customer_id(tmp_path: Path):
    source = tmp_path / "customers.csv"
    write_customers_csv(
        source,
        [
            customer(),
            customer(
                customer_id="c-01",
                full_name="Duplicate ID",
                email="other@example.com",
            ),
        ],
    )

    report = ingest(source, tmp_path / "out")

    assert report["accepted_rows"] == 1
    assert report["rejected_rows"] == 1
    quarantine = json.loads(
        (tmp_path / "out" / "customers_quarantine.json").read_text(
            encoding="utf-8"
        )
    )
    assert "duplicate customer_id" in quarantine[0]["reason"]


def test_pipeline_quarantines_duplicate_email_case_insensitively(tmp_path: Path):
    source = tmp_path / "customers.csv"
    write_customers_csv(
        source,
        [
            customer(),
            customer(
                customer_id="C-02",
                full_name="Duplicate Email",
                email="ADA@EXAMPLE.COM",
            ),
        ],
    )

    report = ingest(source, tmp_path / "out")

    assert report["accepted_rows"] == 1
    assert report["rejected_rows"] == 1
    quarantine = json.loads(
        (tmp_path / "out" / "customers_quarantine.json").read_text(
            encoding="utf-8"
        )
    )
    assert "duplicate email" in quarantine[0]["reason"]


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("email", "not-an-email"),
        ("joined_on", "15-01-2024"),
        ("lifetime_value", "-10.00"),
    ],
)
def test_pipeline_quarantines_invalid_customer_values(
    tmp_path: Path, field: str, value: str
):
    source = tmp_path / "customers.csv"
    write_customers_csv(source, [customer(**{field: value})])

    report = ingest(source, tmp_path / "out")

    assert report["accepted_rows"] == 0
    assert report["rejected_rows"] == 1
    quarantine = json.loads(
        (tmp_path / "out" / "customers_quarantine.json").read_text(
            encoding="utf-8"
        )
    )
    assert len(quarantine) == 1
    assert quarantine[0]["line"] == 2


def test_missing_required_columns_raises(tmp_path: Path):
    source = tmp_path / "bad.csv"
    source.write_text("id,name\n1,Ada\n", encoding="utf-8")

    with pytest.raises(ValueError, match="Missing required CSV columns"):
        ingest(source, tmp_path / "out")


def test_cli_reports_missing_input_file_clearly(tmp_path: Path, capsys):
    missing_source = tmp_path / "does-not-exist.csv"

    with pytest.raises(SystemExit) as error:
        main([str(missing_source), "--output-dir", str(tmp_path / "out")])

    captured = capsys.readouterr()
    assert error.value.code == 2
    assert "error:" in captured.err
    assert "does-not-exist.csv" in captured.err
    assert not (tmp_path / "out").exists()
