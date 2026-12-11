"""Summarize captured development traces without exposing individual records."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
from typing import get_args

from app.api.common_schemas import ErrorDetail, Usage
from app.embeddings.preflight import length_statistics
from app.generation import diagnostics
from app.ingestion.pdf import ExtractionError, read_bounded


COHORTS = ("mock", "archived_live", "local_operational")
HTTP_EVENT = "development_request"
WORKER_EVENT = "development_inference"
HTTP_ERRORS = frozenset(get_args(ErrorDetail.model_fields["code"].annotation))
MAX_EVENTS = 10_000
MAX_INPUT_BYTES = 16 * 1024 * 1024
MAX_DURATION_MS = 24 * 60 * 60 * 1_000


def _object(value) -> dict:
    if not isinstance(value, dict):
        raise ValueError("invalid_trace_field")
    return value


def _enum(value, allowed):
    if value is not None and (not isinstance(value, str) or value not in allowed):
        raise ValueError("invalid_trace_category")
    return value


def _status(value):
    if value is not None and (type(value) is not int or not 100 <= value <= 599):
        raise ValueError("invalid_trace_status")
    return value


def _add(samples, metric, value, *, limit=MAX_DURATION_MS):
    if value is None:
        return
    if type(value) not in (int, float) or not 0 <= value <= limit:
        raise ValueError("invalid_trace_measurement")
    samples[metric].append(value)


def trace_identity(event):
    kind = _enum(_object(event).get("event"), (HTTP_EVENT, WORKER_EVENT))
    request_id = event.get("request_id")
    if kind is None or not isinstance(request_id, str) or not re.fullmatch(r"[a-f0-9]{32}", request_id):
        raise ValueError("invalid_or_duplicate_trace_identity")
    return kind, request_id


def _index(events):
    if not isinstance(events, list) or len(events) > MAX_EVENTS:
        raise ValueError("invalid_trace_capture")
    indexed = {HTTP_EVENT: {}, WORKER_EVENT: {}}
    for event in events:
        kind, request_id = trace_identity(event)
        if request_id in indexed[kind]:
            raise ValueError("invalid_or_duplicate_trace_identity")
        indexed[kind][request_id] = event
    return indexed[HTTP_EVENT], indexed[WORKER_EVENT]


def _summarize(samples, keys):
    return {key: length_statistics(samples[key]) if samples[key] else {"count": 0, "median": None, "p95": None}
            for key in keys}


def summarize_traces(events: list[dict], *, cohort: str) -> dict:
    """Use all HTTP records and only joined worker records for metric distributions."""
    if cohort not in COHORTS:
        raise ValueError("invalid_trace_cohort")
    http, workers = _index(events)
    joined = sorted(http.keys() & workers.keys())
    timing, usage, estimates = defaultdict(list), defaultdict(list), defaultdict(list)
    http_errors, worker_errors, provider_status = Counter(), Counter(), Counter()
    counts = Counter()
    for row in http.values():
        status = _status(row.get("http_status"))
        counts["http_success_without_worker"] += status == 200 and row["request_id"] not in workers
        _add(timing, "http_ms", row.get("http_ms"))
        _add(timing, "intake_ms", row.get("intake_ms"))
        if reason := _enum(row.get("error_code"), HTTP_ERRORS):
            http_errors[reason] += 1
    for request_id in joined:
        row = workers[request_id]
        _add(timing, "worker_ms", row.get("worker_ms"))
        for stage, stage_row in _object(row.get("stages")).items():
            _enum(stage, diagnostics._STAGES)
            _add(timing, f"{stage}_ms", _object(stage_row).get("duration_ms"))
        reason = _enum(row.get("failure_reason"), diagnostics._FAILURE_CODES)
        if reason:
            worker_errors[reason] += 1
        calls = row.get("calls")
        if not isinstance(calls, list) or len(calls) > 1:
            raise ValueError("invalid_single_call_trace")
        if not calls:
            counts["cooldown_preflight"] += reason == "provider_rate_limited"
            continue
        call = _object(calls[0])
        status = _status(call.get("provider_status"))
        dispatched = call.get("dispatched")
        if type(dispatched) is not bool or not dispatched and status is not None:
            raise ValueError("invalid_call_status")
        if not dispatched:
            counts["cooldown_admission"] += reason == "provider_rate_limited"
            continue
        counts["dispatches"] += 1
        if status is not None:
            provider_status[status] += 1
        location = _enum(row.get("failure_location"), ("application_validation", "model_call"))
        counts["post_response_rejection"] += status == 200 and location == "application_validation"
        _add(timing, "provider_call_ms", call.get("duration_ms"))
        _add(estimates, "input_tokens", call.get("estimated_input_tokens"), limit=8000)
        _add(estimates, "completion_allowance", call.get("requested_completion_tokens"), limit=2048)
        reported = _object(row.get("usage"))
        reported = Usage.model_validate({key: reported.get(key) for key in Usage.model_fields})
        for key, value in reported.model_dump().items():
            _add(usage, key, value)

    return {"schema_version": 1, "cohort": cohort, "http_records": len(http), "worker_records": len(workers),
            "joined": len(joined), "http_without_worker": len(http) - len(joined),
            "http_success_without_worker": counts["http_success_without_worker"],
            "worker_without_http": len(workers) - len(joined), "dispatches": counts["dispatches"],
            "cooldown_preflight": counts["cooldown_preflight"], "cooldown_admission": counts["cooldown_admission"],
            "post_response_rejection": counts["post_response_rejection"], "provider_status": dict(provider_status),
            "http_errors": dict(http_errors), "worker_errors": dict(worker_errors),
            "latency_ms": _summarize(timing, ("http_ms", "intake_ms", "worker_ms", "provider_call_ms",
                                             *(f"{name}_ms" for name in sorted(diagnostics._STAGES)))),
            "estimated_tokens": _summarize(estimates, ("input_tokens", "completion_allowance")),
            "reported_tokens": _summarize(usage, Usage.model_fields)}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--traces", type=Path, required=True, help="JSON array of existing development trace records")
    parser.add_argument("--cohort", choices=COHORTS, required=True)
    args = parser.parse_args(argv)
    try:
        records = json.loads(read_bounded(args.traces, MAX_INPUT_BYTES))
        report = summarize_traces(records, cohort=args.cohort)
    except (OSError, ExtractionError, ValueError, RecursionError):
        print('{"error":"invalid_trace_capture"}')
        return 1
    print(json.dumps(report, allow_nan=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
