"""Synthetic, content-free captures shared by Analyst API and Chrome checks."""

import json

import httpx

from evaluation.analytics_snapshot import publish_snapshot
from evaluation.trace_summary import HTTP_EVENT, WORKER_EVENT
from support import completion


def publish_analyst_fixtures(directory):
    for cohort, durations, provider_statuses in (
        ("mock", (18, 42), (200, 429)),
        ("archived_live", (60, 84), (200, 200)),
    ):
        records = []
        historical = cohort == "archived_live"
        for index, (duration, status) in enumerate(zip(durations, provider_statuses, strict=True)):
            identity = f"{index:032x}"
            error = "provider_rate_limited" if status == 429 else "invalid_answer" if historical else None
            records.extend([
                {"event": HTTP_EVENT, "request_id": identity, "http_ms": duration,
                 "http_status": 429 if status == 429 else 502 if historical else 200, "error_code": error},
                {"event": WORKER_EVENT, "request_id": identity, "stages": {
                    "retrieval": {"duration_ms": 8}, "packing": {"duration_ms": 5}},
                 "calls": [{"dispatched": True, "provider_status": status, "duration_ms": duration - 13,
                            "estimated_input_tokens": 70, "requested_completion_tokens": 50}],
                 "usage": {"prompt_tokens": 71, "completion_tokens": 29, "total_tokens": 100} if historical else {},
                 "failure_reason": "invalid_citation" if historical else error,
                 "failure_location": "application_validation" if historical else "model_call" if error else None},
            ])
        window = {"start": "2026-12-10T09:00:00Z", "end": "2026-12-10T09:01:00Z"} if historical else None
        publish_snapshot(records, cohort=cohort, window=window, directory=directory)


def respond_to_analyst(request: httpx.Request) -> httpx.Response:
    wire = json.loads(request.content)
    packet = json.loads(wire["messages"][1]["content"])
    checks = packet["checks"]
    priorities = ("verify_rate_admission", "replay_validation", "isolate_provider", *checks)
    ordered = list(dict.fromkeys(key for key in priorities if key in checks))
    focus = "provider_p95:retrieval_p95" if packet["cohort"] == "mock" else "http_p95:http_p50"
    return completion({"checks": ordered[:2], "comparison": focus if focus in packet["comparisons"] else None})
