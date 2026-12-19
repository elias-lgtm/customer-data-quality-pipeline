use clap::Parser;
use serde::{Deserialize, Serialize};
use std::{
    collections::BTreeMap,
    fs::File,
    io::{self, BufRead, BufReader},
    path::PathBuf,
};

#[derive(Parser, Debug)]
#[command(
    name = "log-intelligence",
    about = "Analyze JSON Lines application logs and summarize incident signals"
)]
struct Args {
    /// Path to a JSONL log file
    input: PathBuf,

    /// Include only records from this service
    #[arg(long)]
    service: Option<String>,

    /// Write the report to a file instead of stdout
    #[arg(long)]
    output: Option<PathBuf>,
}

#[derive(Debug, Deserialize)]
struct LogRecord {
    timestamp: String,
    level: String,
    service: String,
    message: String,
    #[serde(default)]
    trace_id: Option<String>,
}

#[derive(Debug, Serialize)]
struct Report {
    total_records: usize,
    malformed_records: usize,
    level_counts: BTreeMap<String, usize>,
    service_counts: BTreeMap<String, usize>,
    error_messages: Vec<(String, usize)>,
    first_timestamp: Option<String>,
    last_timestamp: Option<String>,
    trace_ids_on_errors: Vec<String>,
}

fn analyze<R: BufRead>(reader: R, service_filter: Option<&str>) -> Report {
    let mut total_records = 0;
    let mut malformed_records = 0;
    let mut level_counts = BTreeMap::new();
    let mut service_counts = BTreeMap::new();
    let mut error_messages: BTreeMap<String, usize> = BTreeMap::new();
    let mut error_traces = Vec::new();
    let mut timestamps = Vec::new();

    for line in reader.lines() {
        let Ok(line) = line else {
            malformed_records += 1;
            continue;
        };
        if line.trim().is_empty() {
            continue;
        }

        let record: LogRecord = match serde_json::from_str(&line) {
            Ok(record) => record,
            Err(_) => {
                malformed_records += 1;
                continue;
            }
        };

        if let Some(filter) = service_filter {
            if record.service != filter {
                continue;
            }
        }

        total_records += 1;
        *level_counts.entry(record.level.to_uppercase()).or_insert(0) += 1;
        *service_counts.entry(record.service.clone()).or_insert(0) += 1;
        timestamps.push(record.timestamp.clone());

        if matches!(record.level.to_uppercase().as_str(), "ERROR" | "FATAL" | "CRITICAL") {
            *error_messages.entry(record.message.clone()).or_insert(0) += 1;
            if let Some(trace) = record.trace_id {
                error_traces.push(trace);
            }
        }
    }

    timestamps.sort();
    error_traces.sort();
    error_traces.dedup();

    let mut ranked_errors: Vec<(String, usize)> = error_messages.into_iter().collect();
    ranked_errors.sort_by(|a, b| b.1.cmp(&a.1).then_with(|| a.0.cmp(&b.0)));
    ranked_errors.truncate(10);

    Report {
        total_records,
        malformed_records,
        level_counts,
        service_counts,
        error_messages: ranked_errors,
        first_timestamp: timestamps.first().cloned(),
        last_timestamp: timestamps.last().cloned(),
        trace_ids_on_errors: error_traces,
    }
}

fn main() -> io::Result<()> {
    let args = Args::parse();
    let file = File::open(&args.input)?;
    let report = analyze(BufReader::new(file), args.service.as_deref());
    let json = serde_json::to_string_pretty(&report)
        .map_err(|error| io::Error::new(io::ErrorKind::Other, error))?;

    if let Some(output) = args.output {
        std::fs::write(output, json)?;
    } else {
        println!("{json}");
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::io::Cursor;

    #[test]
    fn counts_levels_services_and_errors() {
        let data = concat!(
            "{\"timestamp\":\"2026-01-01T10:00:00Z\",\"level\":\"INFO\",\"service\":\"api\",\"message\":\"started\"}\n",
            "{\"timestamp\":\"2026-01-01T10:01:00Z\",\"level\":\"ERROR\",\"service\":\"api\",\"message\":\"db timeout\",\"trace_id\":\"t-1\"}\n",
            "{\"timestamp\":\"2026-01-01T10:02:00Z\",\"level\":\"ERROR\",\"service\":\"worker\",\"message\":\"job failed\"}\n",
            "not-json\n"
        );
        let report = analyze(Cursor::new(data), None);
        assert_eq!(report.total_records, 3);
        assert_eq!(report.malformed_records, 1);
        assert_eq!(report.level_counts["ERROR"], 2);
        assert_eq!(report.service_counts["api"], 2);
        assert_eq!(report.trace_ids_on_errors, vec!["t-1"]);
    }

    #[test]
    fn filters_by_service() {
        let data = concat!(
            "{\"timestamp\":\"a\",\"level\":\"INFO\",\"service\":\"api\",\"message\":\"one\"}\n",
            "{\"timestamp\":\"b\",\"level\":\"INFO\",\"service\":\"worker\",\"message\":\"two\"}\n"
        );
        let report = analyze(Cursor::new(data), Some("worker"));
        assert_eq!(report.total_records, 1);
        assert_eq!(report.service_counts.len(), 1);
        assert!(report.service_counts.contains_key("worker"));
    }
}
