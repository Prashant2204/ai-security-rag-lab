"""Offline tests of the bound snapshot, Analyst decisions and SDK mock seam."""

import asyncio
from hashlib import sha256
import json
import threading

from fastapi.testclient import TestClient
import httpx
import pytest

from analyst_fixtures import publish_analyst_fixtures, respond_to_analyst
from app.api import analyst_explanation
from app.api.boundary import ANALYST_PATH, MAX_ANALYST_BODY_BYTES
from app import main
from support import completion


@pytest.fixture
def capture(tmp_path):
    publish_analyst_fixtures(tmp_path)
    return tmp_path


def _client(directory, transport=None):
    return TestClient(main.create_app(resource_loader=lambda: None, analytics_directory=directory,
                                      analyst_mock=transport),
                      base_url="http://127.0.0.1:8000", client=("127.0.0.1", 50000))


def _turn(directory, question="What should I investigate first?", cohort="mock", revision=None):
    path = directory / f"{cohort}.json"
    return {"cohort": cohort, "question": question,
            "revision": revision or (sha256(path.read_bytes()).hexdigest() if path.exists() else "0" * 64)}


@pytest.mark.parametrize(("question", "cohort", "status", "fact", "value", "samples"), [
    ("Where is the latency?", "mock", "answered", "http_p95", 42, 2),
    ("What should I investigate first?", "archived_live", "answered", "http_p95", 84, 2),
    ("Why did requests fail?", "archived_live", "answered", "post_response_rejections", 2, 2),
    ("What should I investigate first?", "mock", "answered", "provider_429", 1, 2),
    ("Explain rate limits and cooldowns?", "archived_live", "answered", "provider_429", 0, 2),
    ("How many tokens did we use?", "mock", "answered", "reported_total", None, 0),
    ("Explain token usage?", "archived_live", "answered", "reported_total", 100, 2),
    ("What security controls blocked requests?", "archived_live", "answered", "citation_rejections", 2, 2),
    ("How efficient was the replay?", "mock", "no_measurements", "python_cpu", None, 0),
    ("What should I investigate first?", "local_operational", "snapshot_missing", None, None, None),
    ("Compare historical and mock cohorts", "mock", "unsupported_question", None, None, None),
    ("What should I investigate first? PRIVATE_CANARY", "mock", "unsupported_question", None, None, None),
], ids=["mock-latency", "historical-latency", "post-response-rejection", "provider-rate-limit",
        "measured-zero", "missing-token-usage", "reported-token-usage", "security", "missing-resources",
        "missing-cohort", "cross-cohort", "private-text"])
def test_twelve_deterministic_cases(capture, deny_network, question, cohort, status, fact, value, samples):
    with _client(capture) as client:
        turn = _turn(capture, question, cohort)
        response = client.post(ANALYST_PATH, json=turn)
        assert response.status_code == 200 and response.headers["cache-control"] == "no-store"
        answer = response.json()
        assert (answer["status"], answer["cohort"], answer["revision"], answer["mode"]) == (
            status, cohort, turn["revision"], "deterministic")
        chart = client.get("/api/v1/analytics").json()["cohorts"][cohort]
        if chart["status"] == "available":
            assert chart["revision"] == answer["revision"]
            assert chart["snapshot"]["window"] == answer["window"]
        if fact:
            row = next(item for item in answer["facts"] if item["key"] == fact)
            assert (row["value"], row["samples"]) == (value, samples)
            if fact == "http_p95":
                assert row["value"] == chart["snapshot"]["summary"]["latency_ms"]["http_ms"]["p95"]
        assert "PRIVATE_CANARY" not in response.text


def test_ranked_mock_adds_grounded_multi_signal_investigation(capture, deny_network, synthetic_rag_tokenizer):
    packets = []

    def inspect_wire(request):
        body = json.loads(request.content)
        packet = json.loads(body["messages"][1]["content"])
        packets.append(packet)
        assert set(body) == {"model", "max_tokens", "reasoning_effort", "temperature", "stream", "messages", "response_format"}
        assert set(packet) == {"intent", "cohort", "facts", "checks", "comparisons"}
        assert "What should I investigate first?" not in request.content.decode()
        assert b"request_id" not in request.content and b"revision" not in request.content
        assert body["max_tokens"] <= 768 and len(body["messages"]) == 2
        for check in packet["checks"].values():
            assert all(packet["facts"][key]["value"] is not None for key in check["evidence"])
        return respond_to_analyst(request)

    with _client(capture, httpx.MockTransport(inspect_wire)) as mock, _client(capture) as baseline:
        for cohort, priority, evidence in (
            ("mock", "Audit rate admission and cooldown", ["provider_429", "preflight_cooldown", "admission_cooldown"]),
            ("archived_live", "Replay post-response verification", ["post_response_rejections", "http_errors"]),
        ):
            request = _turn(capture, cohort=cohort)
            simple = baseline.post(ANALYST_PATH, json=request).json()
            explained = mock.post(ANALYST_PATH, json=request).json()
            assert explained["mode"] == "mock_ai"
            assert explained["facts"] == simple["facts"]
            assert len(simple["steps"]) == 1 and len(explained["steps"]) == 2
            assert explained["steps"][0]["title"] == priority != simple["steps"][0]["title"]
            assert explained["steps"][0]["evidence"] == evidence
            assert explained["steps"][1]["title"] == "Isolate provider and retrieval time"
            assert explained["comparison"]["first"] == ("provider_p95" if cohort == "mock" else "http_p95")
            assert explained["comparison"]["relation"] == "higher" and simple["comparison"] is None
    assert [packet["cohort"] for packet in packets] == ["mock", "archived_live"]


@pytest.mark.parametrize(("kind", "reason", "dispatches"), [
    ("bad_reference", "invalid_explanation", 1), ("duplicate", "invalid_explanation", 1),
    ("extra_content", "invalid_explanation", 1), ("bad_comparison", "invalid_explanation", 1),
    ("refusal", "invalid_explanation", 1),
    ("rate_limit", "provider_rate_limited", 1), ("timeout", "provider_timeout", 1),
    ("provider_failure", "provider_failed", 1), ("input_over_budget", "budget_exceeded", 0),
    ("output_over_budget", "budget_exceeded", 1), ("body_oversize", "invalid_explanation", 1),
    ("missing_choices", "invalid_explanation", 1),
])
def test_mock_failure_preserves_baseline_without_retry(capture, deny_network, synthetic_rag_tokenizer,
                                                        monkeypatch, kind, reason, dispatches):
    calls = []

    async def respond(request):
        calls.append(request)
        if kind == "timeout":
            await asyncio.sleep(10)
        if kind in {"rate_limit", "provider_failure"}:
            return httpx.Response(429 if kind == "rate_limit" else 503, json={"private": "PRIVATE_CANARY"})
        if kind == "body_oversize":
            return httpx.Response(200, content=b"x" * (analyst_explanation.MAX_REPLY_BYTES + 1))
        if kind == "missing_choices":
            return httpx.Response(200, json={"private": "PRIVATE_CANARY"})
        checks = ["profile_tail", "isolate_provider"]
        if kind == "bad_reference":
            checks[1] = "compare_batch_resources"
        if kind == "duplicate":
            checks[1] = checks[0]
        plan = {"checks": checks, "comparison": "unknown:private" if kind == "bad_comparison" else None}
        if kind == "extra_content":
            return completion({**plan, "description": "PRIVATE_CANARY"})
        if kind == "refusal":
            return completion(plan, refusal="PRIVATE_CANARY")
        response = completion(plan)
        if kind == "output_over_budget":
            payload = response.json()
            payload["usage"].update(completion_tokens=900, total_tokens=1000)
            return httpx.Response(200, json=payload)
        return response

    if kind == "input_over_budget":
        monkeypatch.setattr(analyst_explanation, "MAX_RESERVED_TOKENS", 1)
    if kind == "timeout":
        monkeypatch.setattr(analyst_explanation, "EXPLANATION_DEADLINE_SECONDS", 0.3)
    with _client(capture, httpx.MockTransport(respond)) as client:
        response = client.post(ANALYST_PATH, json=_turn(capture))
        assert response.status_code == 200
        answer = response.json()
        assert (answer["mode"], answer["fallback_reason"]) == ("fallback", reason)
        assert [step["title"] for step in answer["steps"]] == ["Profile the request tail"]
        assert "PRIVATE_CANARY" not in response.text
    assert len(calls) == dispatches


def test_invalid_stale_and_out_of_scope_requests_stop_before_provider(capture, deny_network):
    def unexpected(request):
        pytest.fail("unadmitted Analyst turn reached the mock provider")

    transport = httpx.MockTransport(unexpected)
    with pytest.raises(ValueError, match="mock_transport_required"):
        main.create_app(analyst_mock=httpx.AsyncHTTPTransport())
    with _client(capture, transport) as client:
        turn = _turn(capture)
        for headers in ({"Host": "example.org"}, {"Origin": "https://example.org"},
                        {"Sec-Fetch-Site": "cross-site"}):
            assert client.post(ANALYST_PATH, json=turn, headers=headers).status_code == 403
        assert client.post(ANALYST_PATH, json={**turn, "cohort": "../mock"}).status_code == 422
        assert client.post(ANALYST_PATH, json={**turn, "history": []}).status_code == 422
        assert client.post(ANALYST_PATH + "?path=trace", json=turn).status_code == 422
        assert client.post(ANALYST_PATH, content=b"x" * (MAX_ANALYST_BODY_BYTES + 1),
                           headers={"Content-Type": "application/json"}).status_code == 413
        assert client.post(ANALYST_PATH, content=iter([b"x" * MAX_ANALYST_BODY_BYTES, b"x"]),
                           headers={"Content-Type": "application/json"}).status_code == 413
        for question in ("Compare mock with historical", "What should I investigate first? PRIVATE_CANARY"):
            assert client.post(ANALYST_PATH, json={**turn, "question": question}).json()["status"] == "unsupported_question"
        assert client.post(ANALYST_PATH, json={**turn, "revision": "0" * 64}).json()["status"] == "snapshot_changed"
        assert client.post(ANALYST_PATH, json=_turn(capture, cohort="local_operational")).json()["status"] == "snapshot_missing"
        (capture / "mock.json").write_text('{"raw":"PRIVATE_CANARY"}')
        response = client.post(ANALYST_PATH, json=turn)
        assert response.json()["status"] == "snapshot_invalid" and "PRIVATE_CANARY" not in response.text


def test_timeout_keeps_analyst_slot_until_work_finishes(capture, deny_network, monkeypatch):
    release = threading.Event()
    original = main.prepare_analysis

    def delayed(*args):
        try:
            assert release.wait(5)
        finally:
            release.set()
        return original(*args)

    monkeypatch.setattr(main, "prepare_analysis", delayed)
    monkeypatch.setattr(main, "ANALYST_DEADLINE_SECONDS", 0.05)
    with _client(capture) as client:
        try:
            response = client.post(ANALYST_PATH, json=_turn(capture))
            assert response.status_code == 504
            assert client.post(ANALYST_PATH, json=_turn(capture)).json() == {"error": {"code": "service_busy"}}
            assert client.get("/api/v1/analytics").status_code == 200
            assert client.get("/health").status_code == 200
        finally:
            release.set()
