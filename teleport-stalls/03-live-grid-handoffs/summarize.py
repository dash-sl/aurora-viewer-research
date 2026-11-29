"""Aggregate the completed handoff study's per-request table."""

import argparse
import csv
import json
from pathlib import Path
from statistics import median


OUTCOMES = {
    "arrived": "confirmed_arrival",
    "circuit timeout": "circuit_timeout",
    "explicit failure": "explicit_refusal",
    "superseded": "superseded",
    "ended by user": "ended_by_resident",
}

TIMINGS = {
    "first_destination_udp": "first_raw_ms",
    "movement_acknowledgement": "movement_ack_ms",
    "region_handshake": "handshake_ms",
    "arrival_confirmation": "arrival_ms",
    "seed_result": "seed_result_ms",
    "first_features_http_503": "first_503_ms",
    "progress_screen_closed": "screen_closed_ms",
}

REQUIRED = {"kind", "outcome", "handoff_ms", "raw_destination", *TIMINGS.values()}


def count_outcomes(requests):
    counts = dict.fromkeys(OUTCOMES.values(), 0)
    for row in requests:
        counts[OUTCOMES[row["outcome"]]] += 1
    return counts


def timing_summary(rows, column):
    values = [int(row[column]) for row in rows if row[column] != ""]
    if not values:
        return {"observations": 0}
    return {
        "observations": len(values),
        "minimum": min(values),
        "median": median(values),
        "maximum": max(values),
    }


def describe_handoffs(rows):
    return {
        "handoffs": len(rows),
        "handoffs_with_features_http_503": sum(row["first_503_ms"] != "" for row in rows),
        "timings_ms": {label: timing_summary(rows, col) for label, col in TIMINGS.items()},
    }


def summarize(source):
    table = csv.DictReader(source)
    if not REQUIRED.issubset(table.fieldnames or ()):
        raise ValueError("missing measurement columns")
    requests = [row for row in table if row["kind"] == "teleport"]
    if not requests or any(row["outcome"] not in OUTCOMES for row in requests):
        raise ValueError("expected completed study outcomes")

    arrived = [row for row in requests if row["outcome"] == "arrived"]
    unconfirmed = [row for row in requests if row["handoff_ms"] != "" and row["outcome"] != "arrived"]
    silent = [row for row in unconfirmed if int(row["raw_destination"]) == 0]
    responsive = [row for row in unconfirmed if int(row["raw_destination"]) > 0]
    if len(silent) + len(responsive) != len(unconfirmed):
        raise ValueError("invalid packet count")

    # A follow-up can end on the previous destination's circuit without
    # receiving a new destination. It still belongs in the request totals.
    return {
        "requests_first_100": count_outcomes(requests[:100]),
        "requests_full_series": count_outcomes(requests),
        "confirmed_handoffs": describe_handoffs(arrived),
        "unconfirmed_handoffs_without_destination_udp": describe_handoffs(silent),
        "unconfirmed_handoffs_with_destination_udp": describe_handoffs(responsive),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path, help="per-trip measurements CSV in observation order")
    args = parser.parse_args()
    try:
        with args.table.open(encoding="utf-8", newline="") as source:
            result = summarize(source)
    except (OSError, csv.Error, ValueError, TypeError):
        parser.exit(1, "Cannot summarize this input. Check the completed table and its measurement columns.\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
