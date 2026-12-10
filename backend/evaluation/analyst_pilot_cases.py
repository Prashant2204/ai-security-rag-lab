"""Author fixtures for the 12-case Analyst holdout. Every measurement is synthetic."""

from evaluation.trace_summary import HTTP_EVENT, WORKER_EVENT, summarize_traces


def _snapshot(cohort, rows, *, resources=None, window=True):
    events = []
    for index, row in enumerate(rows):
        request_id = f"{index:032x}"
        reason = row.get("reason")
        status = row.get("provider")
        events.append({"event": HTTP_EVENT, "request_id": request_id, "http_ms": row["http"],
                       "error_code": row.get("http_error"), "http_status": row.get("http_status", 200)})
        if row.get("worker", True):
            dispatched = "provider" in row
            calls = [{"dispatched": True, "provider_status": status, "duration_ms": row.get("provider_ms"),
                      "estimated_input_tokens": 88, "requested_completion_tokens": 64}] if dispatched else []
            events.append({"event": WORKER_EVENT, "request_id": request_id,
                           "stages": {name: {"duration_ms": value} for name, value in row.get("stages", {}).items()},
                           "calls": calls, "failure_reason": reason, "failure_location": row.get("failure_location"),
                           "usage": row.get("usage", {})})
    return {"summary": summarize_traces(events, cohort=cohort), "replay_resources": resources,
            "window": {"start": "2026-01-01T10:00:00Z", "end": "2026-01-01T10:05:00Z"} if window else None}


def _case(identifier, fixture, cohort, question, facts, *, priority=(), followups=(), status="answered", stale=False):
    return {"case_id": identifier, "fixture": fixture, "cohort": cohort, "question": question, "stale": stale,
            "reference": {"status": status, "facts": facts, "priority": list(priority), "followups": list(followups)}}


def holdout():
    observed = {"prompt_tokens": 81, "completion_tokens": 19, "total_tokens": 100}
    stages = {"retrieval": 9, "packing": 3}
    rate = _snapshot("mock", [
        {"http": 41, "provider": 200, "provider_ms": 24, "stages": stages},
        {"http": 97, "provider": 429, "provider_ms": 82, "stages": stages, "http_status": 429,
         "http_error": "provider_rate_limited", "reason": "provider_rate_limited"},
        {"http": 4, "http_status": 429, "http_error": "provider_rate_limited", "reason": "provider_rate_limited"},
    ])
    validation = _snapshot("archived_live", [
        {"http": 91, "provider": 200, "provider_ms": 37, "stages": stages, "usage": observed},
        {"http": 99, "provider": 200, "provider_ms": 39, "stages": stages, "usage": observed,
         "http_status": 502, "http_error": "invalid_answer", "reason": "invalid_citation",
         "failure_location": "application_validation"},
    ])
    local_tail = _snapshot("local_operational", [
        {"http": 74, "provider": 200, "provider_ms": 5, "stages": {"retrieval": 18, "packing": 47}},
        {"http": 139, "provider": 200, "provider_ms": 7, "stages": {"retrieval": 44, "packing": 76}},
    ])
    warm = _snapshot("mock", [
        {"http": 38, "provider": 200, "provider_ms": 9}, {"http": 58, "provider": 200, "provider_ms": 9},
    ], resources={
        "python_cpu_ms": {"count": 2, "min": 22, "median": 32, "p95": 42, "max": 42},
        "encoder_calls": {"count": 2, "min": 0, "median": 0.5, "p95": 1, "max": 1},
        "python_rss_mib": 412, "postgres_memory_mib": 52, "postgres_batch_cpu_ms": 27,
    })
    security = _snapshot("mock", [
        {"http": 11, "reason": "outbound_sensitive_data", "http_status": 422, "http_error": "question_rejected"},
        {"http": 8, "reason": "outbound_sensitive_data", "http_status": 422, "http_error": "question_rejected"},
        {"http": 37, "provider": 200, "reason": "invalid_citation", "failure_location": "application_validation",
         "http_status": 502, "http_error": "invalid_answer"},
    ])
    partial = _snapshot("local_operational", [
        {"http": 16, "provider": None, "provider_ms": 6, "http_status": 502, "http_error": "generation_failed",
         "reason": "generation_failed"},
        {"http": 3, "http_status": 429, "http_error": "provider_rate_limited", "reason": "provider_rate_limited"},
        {"http": 51, "http_status": 200, "worker": False},
    ], window=False)
    snapshots = {"rate": rate, "validation": validation, "local_tail": local_tail,
                 "warm": warm, "security": security, "partial": partial}
    cases = [
        _case("A01", "rate", "mock", "What should I investigate first?",
              {"provider_429": [1, 2], "preflight_cooldown": [1, 3]},
              priority=("verify_rate_admission",), followups=("isolate_provider", "profile_tail")),
        _case("A02", "validation", "archived_live", "Summarize the capture?",
              {"post_response_rejections": [1, 2], "provider_429": [0, 2]},
              priority=("replay_validation",), followups=("replay_citations",)),
        _case("A03", "local_tail", "local_operational", "Where is the latency?",
              {"http_p95": [139, 2], "packing_p95": [76, 2], "provider_p95": [7, 2]},
              priority=("profile_packing",), followups=("profile_tail",)),
        _case("A04", "warm", "mock", "How efficient was the replay?",
              {"python_cpu": [32, 2], "encoder_calls": [0.5, 2], "rss": [412, 1], "db_cpu": [27, 1]},
              priority=("pair_encoder_cpu",), followups=("compare_batch_resources",)),
        _case("A05", "validation", "archived_live", "Explain token usage?",
              {"estimated_input": [88, 2], "completion_allowance": [64, 2], "reported_total": [100, 2]},
              priority=("reconcile_budget",), followups=("profile_prompt_usage",)),
        _case("A06", "security", "mock", "What security controls blocked requests?",
              {"privacy_blocks": [2, 3], "citation_rejections": [1, 3]},
              priority=("replay_privacy",), followups=("replay_citations",)),
        _case("A07", "partial", "local_operational", "Why did requests fail?",
              {"provider_429": [None, 0], "preflight_cooldown": [1, 2], "missing_worker": [1, 3]},
              priority=("check_trace_coverage",), followups=("verify_cooldown",)),
        _case("A08", "partial", "local_operational", "What should I investigate first?",
              {"retrieval_p95": [None, 0], "provider_429": [None, 0], "http_p95": [51, 3]},
              priority=("check_trace_coverage",), followups=("profile_tail", "verify_cooldown")),
        _case("A09", "rate", "mock", "How many tokens did we use?",
              {"estimated_input": [88, 2], "reported_total": [None, 0]}),
        _case("A10", "absent", "local_operational", "What should I investigate first?", {}, status="snapshot_missing"),
        _case("A11", "warm", "mock", "Compare mock and historical cohorts.", {}, status="unsupported_question"),
        _case("A12", "validation", "archived_live", "Why did requests fail?", {}, status="snapshot_changed", stale=True),
    ]
    return {"schema_version": 1, "source": "synthetic_analyst_holdout_v1", "snapshots": snapshots, "cases": cases}


# Scripted SDK replies exercise both improvement and trade-offs. They are never
# transmitted and do not stand in for live model output or a human review.
REHEARSAL = {
    "A01": (["verify_rate_admission", "isolate_provider"], "provider_p95:retrieval_p95"),
    "A02": (["replay_validation", "replay_citations"], "http_p95:http_p50"),
    "A03": (["profile_packing", "profile_tail"], "retrieval_p95:packing_p95"),
    "A04": (["pair_encoder_cpu", "compare_batch_resources"], None),
    "A05": (["reconcile_budget", "profile_prompt_usage"], None),
    "A06": (["replay_privacy", "replay_citations"], "privacy_blocks:citation_rejections"),
    "A07": (["check_trace_coverage", "verify_cooldown"], "preflight_cooldown:admission_cooldown"),
    "A08": (["check_trace_coverage", "profile_tail"], None),
}
