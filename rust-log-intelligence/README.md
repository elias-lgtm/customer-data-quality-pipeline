# Log Intelligence — Rust CLI

A command-line tool for analyzing structured JSON Lines logs and producing operational incident summaries.

## Features
- Parse JSONL log records with typed Serde models
- Count levels and records by service
- Track the first and last timestamps
- Rank repeated error messages
- Collect unique trace IDs associated with errors
- Filter by service
- Count malformed records without aborting the full run
- Export a JSON report to stdout or a file

## Input format
Each line should be a JSON object with `timestamp`, `level`, `service`, and `message`. `trace_id` is optional.

## Run
Requires Rust stable.

```bash
cargo test
cargo run -- sample/app.jsonl --output report.json
cargo run -- sample/app.jsonl --service payments
```

## Scope
This is an offline triage utility, not a SIEM or live log collector. It does not ingest network streams, redact secrets, parse every logging convention, or correlate traces across distributed systems. Avoid sharing real secrets or personal data in sample logs.

## Author
Elias Abdu — https://github.com/elias-lgtm
