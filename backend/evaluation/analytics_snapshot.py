"""Publish one private dashboard snapshot from explicitly selected local traces."""

import argparse
import json
from pathlib import Path
from tempfile import NamedTemporaryFile

from app.api.analytics import AnalyticsSnapshot, COHORTS, MAX_SNAPSHOT_BYTES, SNAPSHOT_DIRECTORY
from app.embeddings.preflight import length_statistics
from app.ingestion.pdf import ExtractionError, read_bounded
from evaluation.trace_summary import MAX_EVENTS, MAX_INPUT_BYTES, summarize_traces


def _measurements(rows, key):
    values = [row[key] for row in rows if row.get(key) is not None]
    if any(type(value) not in (int, float) for value in values):
        raise ValueError("invalid_resource_measurement")
    return length_statistics(values) if values else {"count": 0, "median": None, "p95": None}


def _measurement(row, key):
    value = row.get(key)
    if value is not None and (type(value) not in (int, float) or not 0 <= value < float("inf")):
        raise ValueError("invalid_resource_measurement")
    return value


def phase11_warm_capture(replay):
    """Keep resource numbers and traces in the same recorded warm batch."""
    rows = replay["warm"]
    if (type(replay["live_provider_calls"]) is not int or replay["live_provider_calls"] != 0
            or not isinstance(rows, list) or not 1 <= len(rows) <= MAX_EVENTS // 2):
        raise ValueError("invalid_mock_replay")
    python_rss = _measurement(replay.get("python_after_warm") or {}, "python_rss_kib")
    db_after = replay.get("db_after_warm") or {}
    db_memory = _measurement(db_after, "container_memory_bytes")
    cpu_before = _measurement(replay.get("db_before_warm") or {}, "container_cpu_usec")
    cpu_after = _measurement(db_after, "container_cpu_usec")
    resources = {
        "python_cpu_ms": _measurements(rows, "python_cpu_ms"),
        "encoder_calls": _measurements(rows, "encoder_calls"),
        "python_rss_mib": python_rss / 1024 if python_rss is not None else None,
        "postgres_memory_mib": db_memory / (1024 * 1024) if db_memory is not None else None,
        "postgres_batch_cpu_ms": (cpu_after - cpu_before) / 1000
        if cpu_before is not None and cpu_after is not None else None,
    }
    return [trace for row in rows for trace in (row["http"], row["worker"])], resources


def _read_jsonl(paths):
    records, remaining = [], MAX_INPUT_BYTES
    for path in paths:
        raw = read_bounded(path, remaining)
        remaining -= len(raw)
        for line in raw.splitlines():
            if line.strip():
                if len(records) >= MAX_EVENTS:
                    raise ValueError("too_many_records")
                records.append(json.loads(line))
    return records


def publish_snapshot(records, *, cohort, window=None, replay_resources=None, directory=SNAPSHOT_DIRECTORY):
    """Validate before replacing an older snapshot, with no partially written state."""
    payload = {"summary": summarize_traces(records, cohort=cohort), "window": window,
               "replay_resources": replay_resources}
    snapshot = AnalyticsSnapshot.model_validate_json(json.dumps(payload, allow_nan=False))
    encoded = snapshot.model_dump_json().encode()
    if len(encoded) > MAX_SNAPSHOT_BYTES:
        raise ValueError("snapshot_too_large")
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=directory, delete=False) as handle:
        temporary = Path(handle.name)
        try:
            handle.write(encoded)
            handle.close()
            temporary.replace(directory / f"{cohort}.json")
        finally:
            temporary.unlink(missing_ok=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--traces", type=Path, help="JSON array of event objects")
    source.add_argument("--trace-jsonl", nargs="+", type=Path, help="Files containing JSON event lines")
    source.add_argument("--phase11-replay", type=Path, help="Existing Phase 11 mock replay JSON; warm batch only")
    parser.add_argument("--cohort", required=True, choices=COHORTS)
    parser.add_argument("--window", nargs=2, metavar=("START", "END"),
                        help="Optional observed start/end in ISO 8601 with offsets")
    args = parser.parse_args(argv)
    resources = None
    try:
        if args.phase11_replay:
            if args.cohort != "mock":
                raise ValueError("invalid_replay_cohort")
            records, resources = phase11_warm_capture(json.loads(read_bounded(args.phase11_replay, MAX_INPUT_BYTES)))
        elif args.trace_jsonl:
            records = _read_jsonl(args.trace_jsonl)
        else:
            records = json.loads(read_bounded(args.traces, MAX_INPUT_BYTES))
        window = dict(zip(("start", "end"), args.window)) if args.window else None
        publish_snapshot(records, cohort=args.cohort, window=window, replay_resources=resources)
    except (OSError, ExtractionError, ValueError, RecursionError, KeyError, TypeError, AttributeError):
        print('{"error":"invalid_analytics_capture"}')
        return 1
    print(json.dumps({"status": "published", "cohort": args.cohort}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
