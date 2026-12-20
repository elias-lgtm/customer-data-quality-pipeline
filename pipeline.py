from __future__ import annotations

import argparse
import csv
import json
import re
from collections import Counter
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator


class CustomerRecord(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    customer_id: str = Field(min_length=1, max_length=40)
    full_name: str = Field(min_length=2, max_length=120)
    email: str = Field(min_length=5, max_length=254)
    joined_on: date
    lifetime_value: Decimal = Field(ge=0, max_digits=14, decimal_places=2)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        normalized = value.lower()
        if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", normalized):
            raise ValueError("email address is not valid")
        return normalized

    @field_validator("customer_id")
    @classmethod
    def normalize_customer_id(cls, value: str) -> str:
        return value.upper()


def _validation_reason(error: ValidationError) -> str:
    """Format validation errors without copying rejected input values."""
    details = error.errors(include_input=False)
    return "; ".join(
        f"{'.'.join(str(part) for part in item['loc'])}: {item['msg']}"
        for item in details
    )


def ingest(input_path: Path, output_dir: Path) -> dict[str, Any]:
    accepted: list[CustomerRecord] = []
    rejected: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    seen_emails: set[str] = set()
    reasons: Counter[str] = Counter()

    with input_path.open("r", encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        try:
            fieldnames = reader.fieldnames or []
        except csv.Error as error:
            raise ValueError(f"Invalid CSV format: {error}") from error
        required = {"customer_id", "full_name", "email", "joined_on", "lifetime_value"}

        if len(fieldnames) != len(set(fieldnames)):
            raise ValueError("CSV contains duplicate column names")

        if not required.issubset(set(fieldnames)):
            missing = sorted(required - set(fieldnames))
            raise ValueError(f"Missing required CSV columns: {', '.join(missing)}")

        try:
            for line_number, raw in enumerate(reader, start=2):
                try:
                    if None in raw:
                        raise ValueError("row contains more values than the header")

                    record = CustomerRecord.model_validate(raw)
                    if record.customer_id in seen_ids:
                        raise ValueError("duplicate customer_id")
                    if record.email in seen_emails:
                        raise ValueError("duplicate email")

                    seen_ids.add(record.customer_id)
                    seen_emails.add(record.email)
                    accepted.append(record)
                except ValidationError as error:
                    reason = _validation_reason(error)
                    reasons[reason] += 1
                    rejected.append({"line": line_number, "reason": reason, "row": raw})
                except ValueError as error:
                    reason = str(error)
                    reasons[reason] += 1
                    rejected.append({"line": line_number, "reason": reason, "row": raw})
        except csv.Error as error:
            raise ValueError(f"Invalid CSV format: {error}") from error

    output_dir.mkdir(parents=True, exist_ok=True)

    clean_path = output_dir / "customers_clean.csv"
    with clean_path.open("w", encoding="utf-8", newline="") as target:
        writer = csv.DictWriter(
            target,
            fieldnames=["customer_id", "full_name", "email", "joined_on", "lifetime_value"],
        )
        writer.writeheader()
        for record in accepted:
            writer.writerow({
                "customer_id": record.customer_id,
                "full_name": record.full_name,
                "email": record.email,
                "joined_on": record.joined_on.isoformat(),
                "lifetime_value": str(record.lifetime_value),
            })

    quarantine_path = output_dir / "customers_quarantine.json"
    quarantine_path.write_text(json.dumps(rejected, indent=2, default=str), encoding="utf-8")

    report = {
        "input_rows": len(accepted) + len(rejected),
        "accepted_rows": len(accepted),
        "rejected_rows": len(rejected),
        "rejection_reasons": dict(reasons),
        "clean_file": str(clean_path),
        "quarantine_file": str(quarantine_path),
    }
    (output_dir / "quality_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Validate and clean a customer CSV file.")
    parser.add_argument("input_csv", type=Path)
    parser.add_argument("--output-dir", type=Path, default=Path("output"))
    args = parser.parse_args(argv)

    try:
        report = ingest(args.input_csv, args.output_dir)
    except (OSError, ValueError) as error:
        parser.error(str(error))

    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
