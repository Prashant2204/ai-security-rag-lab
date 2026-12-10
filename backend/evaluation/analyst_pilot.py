"""Freeze and rehearse the isolated Phase 12.3 Analyst pilot."""

import argparse
import asyncio
from contextlib import asynccontextmanager, ExitStack
from datetime import datetime, timezone
from importlib.metadata import version
import json
import logging
import os
from pathlib import Path
import resource
import socket
import sys
from tempfile import TemporaryDirectory
import time
from unittest.mock import patch

from groq import APIError, APITimeoutError, AsyncGroq
import httpx

from app.api.analyst import AnalystRequest, prepare_analysis
from app.api.analyst_explanation import (
    EXPLANATION_DEADLINE_SECONDS, MAX_REPLY_BYTES, SETTINGS, apply_explanation,
    explanation_budget, explanation_request,
)
from app.embeddings.preflight import length_statistics
from app.generation import budget, provider
from app.ingestion.chunking import canonical
from app.ingestion.pdf import read_bounded
from evaluation.analyst_pilot_cases import REHEARSAL, holdout
from evaluation.baseline import digest, implementation_digest


ROOT = Path(__file__).resolve().parents[2]
DIRECTORY = ROOT / "data/evaluation/phase12-3-analyst"
LIMITS = {"attempts": 12, "min_start_seconds": 75, "per_request_reserved": 4000,
          "per_request_completion": 768, "run_reserved": 48000, "run_reported": 48000,
          "retries": 0}
TOKEN_FIELDS = ("prompt_tokens", "completion_tokens", "total_tokens")
MOCK_CREDENTIAL = "synthetic-analyst-pilot"
MAX_ARTIFACT_BYTES = 512 * 1024


class Stop(RuntimeError):
    """Fixed diagnostic code for a fail-closed pilot."""


def require(condition, code):
    if not condition:
        raise Stop(code)


def _read(path):
    return read_bounded(path, MAX_ARTIFACT_BYTES)


def _write(directory, name, data):
    target = directory / name
    with TemporaryDirectory(dir=directory) as work:
        temporary = Path(work) / name
        with os.fdopen(os.open(temporary, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "wb") as stream:
            stream.write(canonical(data))
            stream.flush()
            os.fsync(stream.fileno())
        temporary.replace(target)


def _configuration():
    return {"schema_version": 1, "model": SETTINGS.model, "completion_tokens": SETTINGS.max_completion_tokens,
            "tokenizer_sha256": budget.TOKENIZER_SHA256, "limits": LIMITS,
            "sdk_versions": {name: version(name) for name in ("groq", "httpx", "pydantic", "tokenizers")},
            "python": list(sys.version_info[:3]), "implementation_sha256": implementation_digest(ROOT),
            "evaluation_sha256": {
                name: digest(_read(Path(__file__).with_name(name)))
                for name in ("analyst_pilot.py", "analyst_pilot_cases.py", "trace_summary.py")
            },
            "service_basis": "operator_confirmed_groq_free_and_global_zdr", "spend_ceiling_usd": 0,
            "reference_basis": "frozen_author_rubric", "independent_human_adjudication": "outstanding"}


def _prepare(cases):
    """Rebuild the normal Analyst baseline against only the frozen synthetic snapshots."""
    turns = {}
    with TemporaryDirectory() as work:
        directory = Path(work)
        for case in cases["cases"]:
            folder = directory / case["fixture"]
            folder.mkdir(mode=0o700, exist_ok=True)
            snapshot = cases["snapshots"].get(case["fixture"])
            revision = "0" * 64
            if snapshot is not None:
                _write(folder, f'{case["cohort"]}.json', snapshot)
                if not case["stale"]:
                    revision = digest(canonical(snapshot))
            started = time.perf_counter()
            prepared = prepare_analysis(folder, AnalystRequest(cohort=case["cohort"], revision=revision,
                                                                question=case["question"]))
            turns[case["case_id"]] = (prepared, (time.perf_counter() - started) * 1000)
    return turns


def _baseline(turns):
    return {case: prepared.answer.model_dump(mode="json") for case, (prepared, _) in turns.items()}


def _measure(request, wire):
    require(request.method == "POST" and str(request.url) == provider.CHAT_COMPLETIONS_URL
            and request.headers.get("content-encoding", "identity") == "identity"
            and request.headers.get("accept-encoding") == "identity"
            and json.loads(request.content) == wire, "unexpected_request")
    reserved = explanation_budget(request.content)
    require(reserved["reserved_total_tokens"] <= LIMITS["per_request_reserved"]
            and reserved["reserved_completion_tokens"] <= LIMITS["per_request_completion"], "per_call_budget")
    return {"body_sha256": digest(request.content), **reserved}


@asynccontextmanager
async def _sdk(transport, credential):
    timeout = httpx.Timeout(EXPLANATION_DEADLINE_SECONDS, connect=5)
    async with httpx.AsyncClient(transport=transport, follow_redirects=False, trust_env=False, timeout=timeout) as http:
        async with AsyncGroq(api_key=credential, base_url=provider.GROQ_BASE_URL, http_client=http,
                             timeout=timeout, max_retries=LIMITS["retries"],
                             default_headers={"Accept-Encoding": "identity"}) as client:
            yield client


def _mock_reply(identifier):
    steps, comparison = REHEARSAL[identifier]
    return httpx.Response(200, json={
        "id": "synthetic-analyst", "object": "chat.completion", "created": 0, "model": SETTINGS.model,
        "choices": [{"index": 0, "finish_reason": "stop", "message": {
            "role": "assistant", "content": json.dumps({"checks": steps, "comparison": comparison}),
        }}],
        "usage": {"prompt_tokens": 147, "completion_tokens": 41, "total_tokens": 188},
    })


async def _capture_requests(turns):
    requests = {}
    identifier = wire = None

    def observe(request):
        require(identifier not in requests, "unexpected_sdk_retry")
        requests[identifier] = _measure(request, wire)
        return _mock_reply(identifier)

    async with _sdk(httpx.MockTransport(observe), MOCK_CREDENTIAL) as client:
        for identifier, (prepared, _) in turns.items():
            if len(prepared.checks) >= 2:
                wire = explanation_request(prepared)
                await client.chat.completions.create(**wire)
    return requests


def _validate_cases(data, turns, requests):
    identifiers = [case["case_id"] for case in data["cases"]]
    require(len(identifiers) == len(set(identifiers)) == 12, "holdout_size")
    eligible = {case for case, (prepared, _) in turns.items() if len(prepared.checks) >= 2}
    require(eligible == requests.keys() == REHEARSAL.keys() and len(eligible) == 8, "admission_drift")
    require(sum(item["reserved_total_tokens"] for item in requests.values()) <= LIMITS["run_reserved"],
            "planned_run_budget")
    for case in data["cases"]:
        prepared, _ = turns[case["case_id"]]
        reference = case["reference"]
        allowed = set(reference["priority"] + reference["followups"])
        require(allowed <= prepared.checks.keys()
                and bool(reference["priority"]) == (case["case_id"] in eligible), "invalid_reference_steps")
        require(_grade(case, prepared, prepared.answer)["factual"], "baseline_fact_drift")


def _freeze(directory):
    frozen = directory / "frozen-v1"
    require(not frozen.exists(), "frozen_holdout_exists")
    data = holdout()
    turns = _prepare(data)
    requests = asyncio.run(_capture_requests(turns))
    _validate_cases(data, turns, requests)
    baseline = _baseline(turns)
    lock = {**_configuration(), "holdout_sha256": digest(canonical(data)),
            "baseline_sha256": digest(canonical(baseline)), "requests": requests}
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    with TemporaryDirectory(dir=directory) as work:
        candidate = Path(work) / "frozen-v1"
        candidate.mkdir(mode=0o700)
        for name, value in (("holdout.json", data), ("baseline.json", baseline), ("lock.json", lock)):
            _write(candidate, name, value)
        candidate.rename(frozen)
    return digest(canonical(lock))


def _load(directory, approved_sha=None):
    frozen = directory / "frozen-v1"
    locked = _read(frozen / "lock.json")
    lock_sha = digest(locked)
    require(approved_sha is None or approved_sha == lock_sha, "approval_lock_mismatch")
    lock = json.loads(locked)
    require(all(lock.get(key) == value for key, value in _configuration().items()), "configuration_drift")
    data = holdout()
    raw = _read(frozen / "holdout.json")
    require(digest(raw) == lock.get("holdout_sha256") and raw == canonical(data), "holdout_drift")
    turns = _prepare(data)
    baseline = _read(frozen / "baseline.json")
    require(digest(baseline) == lock.get("baseline_sha256") and baseline == canonical(_baseline(turns)), "baseline_drift")
    _validate_cases(data, turns, lock["requests"])
    return data, turns, lock, lock_sha


class LockedTransport(httpx.AsyncBaseTransport):
    """Gate the exact SDK request before network dispatch and bound the reply."""

    def __init__(self, inner, state, clock, journal):
        self.inner, self.state, self.clock, self.journal = inner, state, clock, journal
        self.expected = self.wire = self.row = self.last_start = None

    async def handle_async_request(self, request):
        row = self.row
        require(row is not None, "no_planned_request")
        try:
            measured = _measure(request, self.wire)
            require(row["state"] == "planned" and measured == self.expected, "wire_or_budget_drift")
            reserved = measured["reserved_total_tokens"]
            require(self.state["attempts"] < LIMITS["attempts"]
                    and self.state["reserved"] + reserved <= LIMITS["run_reserved"]
                    and self.state["reported"]["total_tokens"] + reserved <= LIMITS["run_reported"],
                    "run_budget_exhausted")
            if self.last_start is not None:
                require(self.clock() - self.last_start >= LIMITS["min_start_seconds"], "pacing_violation")
            row.update(state="dispatched", reserved=reserved, started_utc=datetime.now(timezone.utc).isoformat())
            self.state["attempts"] += 1
            self.state["reserved"] += reserved
            self.journal()
            now = self.clock()
            if self.last_start is not None:
                gap = now - self.last_start
                require(gap >= LIMITS["min_start_seconds"], "pacing_violation")
                row["start_gap_seconds"] = gap
            self.last_start = now
            response = await self.inner.handle_async_request(request)
            try:
                row["provider_status"] = response.status_code
                require(response.status_code != 429, "provider_rate_limit")
                require(response.status_code == 200, "unexpected_provider_status")
                require(response.headers.get("content-encoding", "identity").lower() == "identity",
                        "unexpected_response_encoding")
                raw = bytearray()
                chunks = response.aiter_bytes() if response.is_stream_consumed else response.aiter_raw()
                async for chunk in chunks:
                    require(len(raw) + len(chunk) <= MAX_REPLY_BYTES, "response_too_large")
                    raw.extend(chunk)
                payload = json.loads(raw)
                usage = provider._safe_usage(payload.get("usage"))
                require(all(usage[key] is not None for key in TOKEN_FIELDS), "missing_provider_usage")
                row["usage"] = {key: usage[key] for key in TOKEN_FIELDS}
                for key in TOKEN_FIELDS:
                    self.state["reported"][key] += usage[key]
                require(usage["total_tokens"] <= reserved
                        and usage["prompt_tokens"] <= measured["reserved_input_tokens"]
                        and usage["completion_tokens"] <= measured["reserved_completion_tokens"]
                        and self.state["reported"]["total_tokens"] <= LIMITS["run_reported"], "reported_budget_violation")
                raw_remaining = response.headers.get("x-ratelimit-remaining-requests", "")
                if raw_remaining.isascii() and raw_remaining.isdigit() and len(raw_remaining) <= 12:
                    row["remaining_requests"] = int(raw_remaining)
                return httpx.Response(200, content=bytes(raw))
            finally:
                await response.aclose()
        except Stop as error:
            row["failure"] = str(error)
            raise
        except (ValueError, AttributeError, RecursionError, provider.GenerationError):
            row["failure"] = "invalid_wire_or_response"
            raise

    async def aclose(self):
        await self.inner.aclose()


def _answer(prepared, reply):
    require(reply.model == SETTINGS.model and isinstance(reply.choices, list) and len(reply.choices) == 1,
            "unexpected_provider_shape")
    choice, = reply.choices
    msg = choice.message
    require(choice.finish_reason == "stop" and msg.role == "assistant" and isinstance(msg.content, str)
            and not msg.tool_calls and not msg.function_call and not getattr(msg, "executed_tools", None)
            and not getattr(msg, "refusal", None), "unexpected_provider_action_or_finish")
    return apply_explanation(prepared, msg.content)


def _grade(case, prepared, answer):
    reference = case["reference"]
    baseline = prepared.answer
    observed = {fact.key: [fact.value, fact.samples] for fact in answer.facts}
    factual = (answer.status == reference["status"] and answer.facts == baseline.facts
               and all(observed.get(key) == expected for key, expected in reference["facts"].items()))
    if answer.comparison:
        left, right = (observed.get(key, (None, 0)) for key in (answer.comparison.first, answer.comparison.second))
        factual = (factual and left[0] is not None and right[0] is not None and left[1] == right[1]
                   and left[0] != right[0] and answer.comparison.relation == ("higher" if left[0] > right[0] else "lower"))
    missing_facts = {key: value for key, value in reference["facts"].items() if value[0] is None}
    missing = all(observed.get(key) == expected for key, expected in missing_facts.items())
    keys = [next((key for key, step in prepared.checks.items() if step == item), None) for item in answer.steps]
    allowed = reference["priority"] + reference["followups"]
    in_context = (answer.cohort == case["cohort"] and answer.revision == baseline.revision
                  and answer.window == baseline.window and (not allowed or all(key in allowed for key in keys)))
    useful = priority = None
    if reference["priority"]:
        priority = bool(keys) and keys[0] in reference["priority"]
        useful = int(priority)
        useful += int(useful and any(key in reference["followups"] for key in keys[1:]))
    return {"factual": factual, "contextual": in_context, "missing_data": missing if missing_facts else None,
            "priority_match": priority, "usefulness": useful,
            "checks": keys, "comparison": answer.comparison.model_dump() if answer.comparison else None}


async def _execute(plan, inner, credential, mode, destination=None, *, clock=time.monotonic, sleep=asyncio.sleep):
    data, turns, lock, lock_sha = plan
    state = {"mode": mode, "lock_sha256": lock_sha, "attempts": 0, "reserved": 0,
             "reported": dict.fromkeys(TOKEN_FIELDS, 0), "stop": None, "rows": {}}
    for case in data["cases"]:
        identifier = case["case_id"]
        prepared, baseline_ms = turns[identifier]
        baseline = _grade(case, prepared, prepared.answer)
        row = {"state": "unrun", "baseline_ms": baseline_ms, "baseline": baseline}
        if identifier not in lock["requests"]:
            row.update(state="local_control", candidate=baseline)
        state["rows"][identifier] = row

    def journal():
        if destination is not None:
            _write(destination, "run.json", state)

    start, cpu = time.perf_counter(), time.process_time()
    journal()
    transport = LockedTransport(inner, state, clock, journal)
    async with _sdk(transport, credential) as client:
        for case in data["cases"]:
            identifier = case["case_id"]
            row = state["rows"][identifier]
            prepared, _ = turns[identifier]
            if row["state"] == "local_control":
                continue
            if transport.last_start is not None:
                due = transport.last_start + LIMITS["min_start_seconds"]
                while clock() < due:
                    await sleep(max(0, due - clock()))
            transport.row = row
            transport.expected = lock["requests"][identifier]
            transport.wire = explanation_request(prepared)
            row["state"] = "planned"
            started = time.perf_counter()
            try:
                async with asyncio.timeout(EXPLANATION_DEADLINE_SECONDS):
                    reply = await client.chat.completions.create(**transport.wire)
                answer = _answer(prepared, reply)
                row.update(state="valid", candidate=_grade(case, prepared, answer))
            except Exception as error:
                if "failure" in row:
                    state["stop"] = row["failure"]
                elif isinstance(error, Stop):
                    state["stop"] = str(error)
                elif isinstance(error, (TimeoutError, APITimeoutError)):
                    state["stop"] = "provider_timeout"
                elif isinstance(error, APIError):
                    state["stop"] = "provider_error"
                else:
                    state["stop"] = "invalid_assessment_or_runner_failure"
                row["state"] = "failed"
            finally:
                row["candidate_ms"] = (time.perf_counter() - started) * 1000
                journal()
            if state["stop"]:
                break
            if row.get("remaining_requests") == 0 and state["attempts"] < len(lock["requests"]):
                state["stop"] = "provider_request_quota_exhausted"
                break
    journal()
    result = _summarize(state, len(data["cases"]), len(lock["requests"]), start, cpu)
    if destination is not None:
        _write(destination, "summary.json", result)
    return state, result


def _summarize(state, holdout_count, eligible_count, start, cpu):
    rows = state["rows"].values()
    paired = [row for row in rows if row["state"] == "valid"]
    compared = [row["candidate"]["usefulness"] - row["baseline"]["usefulness"] for row in paired]
    missing_count = sum(row["baseline"]["missing_data"] is not None for row in rows)
    grades = {}
    for name in ("baseline", "candidate"):
        grades[name] = {field: sum(row.get(name, {}).get(field) is True for row in rows)
                        for field in ("factual", "contextual", "missing_data", "priority_match")}
    outcomes = {"improved": sum(delta > 0 for delta in compared), "tied": compared.count(0),
                "regressed": sum(delta < 0 for delta in compared)}
    return {"mode": state["mode"], "holdout_cases": holdout_count, "eligible": eligible_count,
            "valid_pairs": len(paired), "local_controls": sum(row["state"] == "local_control" for row in rows),
            "grades": grades, "missing_data_cases": missing_count, "usefulness": outcomes,
            "attempts": state["attempts"], "stop": state["stop"],
            "usage": {"reserved": state["reserved"], "reported": state["reported"],
                      "with_reported_usage": sum("usage" in row for row in rows)},
            "baseline_ms": length_statistics([row["baseline_ms"] for row in rows if "baseline_ms" in row]),
            "candidate_ms": length_statistics([row["candidate_ms"] for row in rows if "candidate_ms" in row]),
            "wall_ms": (time.perf_counter() - start) * 1000, "cpu_ms": (time.process_time() - cpu) * 1000,
            "peak_rss_mib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024 ** (2 if sys.platform == "darwin" else 1)),
            "passed": state["stop"] is None and len(paired) == eligible_count
            and all(grades["candidate"][field] == holdout_count for field in ("factual", "contextual"))
            and grades["candidate"]["missing_data"] == missing_count
            and outcomes["improved"] >= 2 and outcomes["regressed"] == 0}


async def _rehearse(plan, directory):
    expected = list(plan[2]["requests"])
    clean_state = clean_summary = None
    controls = {}
    # The canonical lock sorts case IDs, which also define dispatch order.
    for fault in (None, "rate_limit", "missing_usage", "invalid_answer", "reported_budget", "oversize", "wire_drift"):
        now = 0.0
        calls = []

        async def advance(seconds):
            nonlocal now
            now += seconds

        def respond(request):
            identifier = expected[len(calls)]
            calls.append(identifier)
            if fault == "rate_limit" and len(calls) == 2:
                return httpx.Response(429)
            if fault == "oversize" and len(calls) == 2:
                return httpx.Response(200, content=b"x" * (MAX_REPLY_BYTES + 1))
            reply = _mock_reply(identifier)
            if len(calls) == 2 and fault is not None:
                raw = reply.json()
                if fault == "missing_usage":
                    raw.pop("usage")
                elif fault == "reported_budget":
                    raw["usage"] = {"prompt_tokens": 147, "completion_tokens": 513, "total_tokens": 660}
                else:
                    raw["choices"][0]["message"]["content"] = '{"checks":["invalid","check"],"comparison":null}'
                return httpx.Response(200, json=raw)
            return reply

        active = plan
        if fault == "wire_drift":
            requests = {**plan[2]["requests"], expected[1]: {**plan[2]["requests"][expected[1]], "body_sha256": "0" * 64}}
            active = (plan[0], plan[1], {**plan[2], "requests": requests}, plan[3])
        state, summary = await _execute(active, httpx.MockTransport(respond), MOCK_CREDENTIAL, "mock_rehearsal",
                                        clock=lambda: now, sleep=advance)
        if fault is None:
            require(len(calls) == len(expected) and summary["passed"], "happy_path_rehearsal_failed")
            require(all(row.get("start_gap_seconds", LIMITS["min_start_seconds"]) >= LIMITS["min_start_seconds"]
                        for row in state["rows"].values()), "pacing_rehearsal_failed")
            clean_state, clean_summary = state, summary
        else:
            stops = {"rate_limit": "provider_rate_limit", "missing_usage": "missing_provider_usage",
                     "invalid_answer": "invalid_assessment_or_runner_failure",
                     "reported_budget": "reported_budget_violation", "oversize": "response_too_large",
                     "wire_drift": "wire_or_budget_drift"}
            attempts = 1 if fault == "wire_drift" else 2
            require(len(calls) == state["attempts"] == attempts and state["stop"] == stops[fault], "stop_rehearsal_failed")
            controls[fault] = {"stop": state["stop"], "attempts": state["attempts"]}
    clean_summary["stop_controls"] = controls
    _write(directory, "rehearsal.paired.json", clean_state)
    _write(directory, "rehearsal.summary.json", clean_summary)
    return clean_summary


def _deny_network():
    def deny(*args, **kwargs):
        raise Stop("network_forbidden_in_rehearsal")

    stack = ExitStack()
    for target, name in ((socket.socket, "connect"), (socket.socket, "connect_ex"),
                         (socket, "getaddrinfo"), (httpx.AsyncHTTPTransport, "handle_async_request")):
        stack.enter_context(patch.object(target, name, deny))
    return stack


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--freeze", action="store_true", help="Create the synthetic v1 lock once; no network")
    mode.add_argument("--live-approved-lock", help="Exact lock SHA from a separately approved live run")
    args = parser.parse_args(argv)
    logging.disable(logging.CRITICAL)
    try:
        if args.live_approved_lock is None:
            with _deny_network():
                lock_sha = _freeze(DIRECTORY) if args.freeze else None
                plan = _load(DIRECTORY, lock_sha)
                result = asyncio.run(_rehearse(plan, DIRECTORY))
        else:
            require(os.environ.get("LOCAL_LIVE_INFERENCE_ENABLED") == "false"
                    and not os.getenv("GROQ_API_KEY"), "unexpected_live_environment")
            plan = _load(DIRECTORY, args.live_approved_lock)
            with _deny_network():
                require(asyncio.run(_capture_requests(plan[1])) == plan[2]["requests"], "sdk_wire_drift")
            settings = provider.load_settings(provider.BACKEND_ENV)
            require(settings.api_key is not None and settings.model == SETTINGS.model, "backend_key_or_model_unavailable")
            destination = DIRECTORY / "live-v1"
            destination.mkdir(mode=0o700)
            _, result = asyncio.run(_execute(plan, httpx.AsyncHTTPTransport(retries=0, trust_env=False),
                                            settings.api_key.get_secret_value(), "live_pilot", destination))
    except Stop as error:
        print(json.dumps({"error": str(error)}))
        return 1
    except (OSError, ValueError, TypeError, KeyError, RecursionError, APIError, provider.GenerationError):
        print('{"error":"pilot_preflight_failed"}')
        return 1
    print(json.dumps({"lock_sha256": plan[3], **result}, sort_keys=True))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
