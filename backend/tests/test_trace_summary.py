"""The offline projection retains aggregate measurements and bounded failure categories."""

import json

import pytest

from evaluation import trace_summary


def http(index, *, status=200, error=None):
    return {"event": "development_request", "request_id": f"{index:032x}", "http_status": status,
            "http_ms": 30.0, "intake_ms": 1.0, "error_code": error, "unknown": "PRIVATE_HTTP_CANARY"}


def call(*, dispatched=True, status=200):
    return {"dispatched": dispatched, "provider_status": status, "duration_ms": 11.0,
            "estimated_input_tokens": 60, "requested_completion_tokens": 50}


def worker(index, *, calls=None, error=None, location=None, total=None):
    return {"event": "development_inference", "request_id": f"{index:032x}", "worker_ms": 25.0,
            "stages": {"retrieval": {"duration_ms": 3.0, "unknown": "PRIVATE_STAGE_CANARY"}},
            "calls": [call()] if calls is None else calls, "failure_reason": error, "failure_location": location,
            "usage": {"total_tokens": total, "unknown": "PRIVATE_USAGE_CANARY"}}


def test_summary_joins_in_either_order_and_distinguishes_failure_boundaries():
    events = [worker(1, total=100), http(1), http(2, status=422, error="invalid_request"),
              worker(3), http(4, status=502, error="invalid_answer"),
              worker(4, location="application_validation", error="invalid_citation"),
              worker(5, calls=[call(status=429)], error="provider_rate_limited", location="model_call"),
              http(5, status=429, error="provider_rate_limited"),
              worker(6, calls=[], error="provider_rate_limited"), http(6, status=429, error="provider_rate_limited"),
              worker(7, calls=[call(dispatched=False, status=None)], error="provider_rate_limited"),
              http(7, status=429, error="provider_rate_limited"), http(8)]
    summary = trace_summary.summarize_traces(events, cohort="mock")
    assert (summary["http_records"], summary["worker_records"], summary["joined"]) == (7, 6, 5)
    assert summary["http_without_worker"] == 2 and summary["http_success_without_worker"] == 1
    assert summary["worker_without_http"] == 1
    assert summary["dispatches"] == 3 and summary["provider_status"] == {200: 2, 429: 1}
    assert summary["post_response_rejection"] == summary["cooldown_preflight"] == summary["cooldown_admission"] == 1
    assert summary["http_errors"] == {"invalid_request": 1, "invalid_answer": 1, "provider_rate_limited": 3}
    assert summary["latency_ms"]["retrieval_ms"]["count"] == 5
    assert summary["estimated_tokens"]["input_tokens"]["median"] == 60
    assert summary["reported_tokens"]["total_tokens"]["count"] == 1
    assert summary["reported_tokens"]["total_tokens"]["median"] == 100
    assert summary["reported_tokens"]["cached_tokens"] == {"count": 0, "median": None, "p95": None}
    assert "PRIVATE_" not in json.dumps(summary) and "request_id" not in json.dumps(summary)
    assert summary == trace_summary.summarize_traces(list(reversed(events)), cohort="mock")


@pytest.mark.parametrize("drift", ["duplicate", "bad_id", "bad_error", "nan", "second_call", "string_tokens", "bad_stage"])
def test_malformed_trace_fields_do_not_produce_a_snapshot(drift):
    events = [http(1), worker(1)]
    if drift == "duplicate":
        events.append(http(1))
    if drift == "bad_id":
        events[0]["request_id"] = "PRIVATE_SYNTHETIC_PROBE"
    if drift == "bad_error":
        events[0]["error_code"] = "PRIVATE_SYNTHETIC_PROBE"
    if drift == "nan":
        events[0]["http_ms"] = float("nan")
    if drift == "second_call":
        events[1]["calls"].append(call())
    if drift == "string_tokens":
        events[1]["usage"]["total_tokens"] = "12"
    if drift == "bad_stage":
        events[1]["stages"]["PRIVATE_SYNTHETIC_PROBE"] = {"duration_ms": 1}
    with pytest.raises(ValueError):
        trace_summary.summarize_traces(events, cohort="mock")


def test_cli_supports_empty_captures_and_checks_limits(tmp_path, capsys, monkeypatch):
    path = tmp_path / "traces.json"
    args = ["--traces", str(path), "--cohort", "local_operational"]
    path.write_text("[]")
    assert trace_summary.main(args) == 0
    assert json.loads(capsys.readouterr().out)["joined"] == 0
    monkeypatch.setattr(trace_summary, "MAX_INPUT_BYTES", 4)
    path.write_text("[BAD]")
    assert trace_summary.main(args) == 1
    assert json.loads(capsys.readouterr().out) == {"error": "invalid_trace_capture"}
