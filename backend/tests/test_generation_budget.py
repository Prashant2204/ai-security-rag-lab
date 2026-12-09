"""Offline request accounting, pinned assets and disabled live wiring."""

import asyncio
from copy import deepcopy
import hashlib
import json
import os

import httpx
from langchain_core.messages import HumanMessage
import pytest

from app.generation import budget, provider
from support import run_provider as run, settings, SYNTHETIC_KEY

pytestmark = pytest.mark.usefixtures("deny_network")


def request(text="Synthetic text.", **extra):
    return {"model": "openai/gpt-oss-120b", "max_tokens": 2048,
            "messages": [{"role": "user", "content": text}],
            "response_format": {"type": "json_schema", "json_schema": {"strict": True, "schema": {
                "type": "object", "properties": {"status": {"type": "string"}},
                "additionalProperties": False}}}, **extra}


def encode(payload):
    return json.dumps(payload, ensure_ascii=False).encode()


def test_message_count_schema_parameters_reserve_and_input_unchanged():
    payload = request('Unicode café / 🛡️; JSON {"quoted":"value"}\nNext line.')
    original = deepcopy(payload)
    counted = budget.request_budget(encode(payload), settings())
    expected = len(budget.load_tokenizer().encode(payload["messages"][0]["content"], add_special_tokens=False).ids)
    empty = deepcopy(payload)
    empty["messages"][0]["content"] = ""
    overhead = len(json.dumps(empty, ensure_ascii=False, separators=(",", ":")).encode())
    assert counted["message_tokens"] == expected
    assert counted["overhead_bytes"] == overhead
    assert counted["reserved_input_tokens"] == expected + overhead + 1024
    assert counted["reserved_total_tokens"] == expected + overhead + 1024 + 2048 <= 7548
    assert payload == original


def test_exact_budget_boundary_and_one_token_over(monkeypatch):
    body = encode(request())
    count = budget.request_budget(body, settings())["reserved_input_tokens"]
    monkeypatch.setattr(budget, "MAX_INPUT_TOKENS", count)
    assert budget.request_budget(body, settings())["reserved_input_tokens"] == count
    monkeypatch.setattr(budget, "MAX_INPUT_TOKENS", count - 1)
    with pytest.raises(provider.GenerationError, match="^generation_input_budget_exceeded$"):
        budget.request_budget(body, settings())


def test_interactive_tokenizes_overhead_without_byte_charge_or_framing_margin():
    payload = request()
    strict = budget.request_budget(encode(payload), settings())
    interactive = budget.request_budget(encode(payload), settings(), interactive=True)
    empty = deepcopy(payload)
    empty['messages'][0]['content'] = ''
    overhead_tokens = len(budget.load_tokenizer().encode(
        json.dumps(empty, ensure_ascii=False, separators=(',', ':')), add_special_tokens=False).ids)
    assert interactive['framing_reserve'] == 0
    assert interactive['reserved_input_tokens'] == interactive['message_tokens'] + overhead_tokens
    assert interactive['reserved_total_tokens'] < strict['reserved_total_tokens']


@pytest.mark.parametrize(('limit', 'metric'), [
    ('INTERACTIVE_REQUEST_TOKENS', 'reserved_total_tokens'),
    ('MAX_REQUEST_BYTES', 'request_bytes'),
])
def test_packing_sizer_matches_exact_serialized_limits(monkeypatch, limit, metric):
    config = settings(max_completion_tokens=1024)
    system = provider.SystemMessage(content='Fixed system text.')
    text = 'Café 🛡 with "quotes", a backslash \\ and a newline\n.'
    wire = provider.request_content([system, HumanMessage(content=text)], config)
    ceiling = budget.request_budget(wire, config, interactive=True)[metric]
    for cap, expected in ((ceiling, True), (ceiling - 1, False)):
        monkeypatch.setattr(budget, limit, cap)
        assert budget.interactive_user_sizer(system, config)(text) is expected


def test_interactive_actual_usage_is_not_rejected_for_exceeding_an_estimate():
    def handler(request):
        from support import completion
        response = json.loads(completion().content)
        response['usage'] = {'prompt_tokens': 4000, 'completion_tokens': 50, 'total_tokens': 4050}
        return httpx.Response(200, json=response)
    result = asyncio.run(provider.generate_structured([HumanMessage(content='Synthetic')], settings(),
        mock_transport=httpx.MockTransport(handler), interactive=True))
    assert result.metrics['usage']['total_tokens'] == 4050
    assert result.metrics['usage']['prompt_tokens'] > result.metrics['budget']['reserved_input_tokens']


def test_schema_is_charged_and_large_schema_cannot_bypass_budget():
    payload = request()
    before = budget.request_budget(encode(payload), settings())
    payload["response_format"]["json_schema"]["schema"]["description"] = "é" * 2200
    assert len(encode(payload)) < budget.MAX_REQUEST_BYTES
    with pytest.raises(provider.GenerationError, match="^generation_input_budget_exceeded$"):
        budget.request_budget(encode(payload), settings())
    assert before["overhead_bytes"] > 0


@pytest.mark.parametrize("problem", ["model", "completion", "role", "content", "json", "body_size"])
def test_invalid_or_oversized_serialization_rejected(problem):
    payload = request()
    if problem == "model": payload["model"] = "unapproved"
    if problem == "completion": payload["max_tokens"] = 2049
    if problem == "role": payload["messages"][0]["role"] = "assistant"
    if problem == "content": payload["messages"][0]["content"] = []
    body = b"{" if problem == "json" else encode(payload)
    if problem == "body_size": body = b"x" * (budget.MAX_REQUEST_BYTES + 1)
    with pytest.raises(provider.GenerationError):
        budget.request_budget(body, settings())


def test_unknown_model_has_no_budget_fallback_and_no_http():
    with pytest.raises(provider.GenerationError, match="^unsupported_generation_budget_model$"):
        run(lambda request: pytest.fail("HTTP dispatched"), config=settings(model="unapproved-model"))


def test_budget_block_before_http_and_sanitized_logs(monkeypatch, capfd, caplog):
    monkeypatch.setattr(budget, "MAX_INPUT_TOKENS", 1)
    with pytest.raises(provider.GenerationError, match="^generation_input_budget_exceeded$"):
        run(lambda request: pytest.fail("HTTP dispatched"), messages=[HumanMessage(content="synthetic-private-question")])
    assert capfd.readouterr() == ("", "")
    assert "synthetic-private-question" not in caplog.text and SYNTHETIC_KEY not in caplog.text


@pytest.mark.parametrize("problem", ["missing", "corrupt", "symlink", "oversize"])
def test_tokenizer_artifacts_fail_closed_without_network(tmp_path, monkeypatch, problem):
    data = b'{"synthetic":"tokenizer"}'
    monkeypatch.setattr(budget, "TOKENIZER_SIZE", len(data))
    monkeypatch.setattr(budget, "TOKENIZER_SHA256", hashlib.sha256(data).hexdigest())
    target = tmp_path / "tokenizer.json"
    if problem == "corrupt": target.write_bytes(b"x" * len(data))
    if problem == "oversize": target.write_bytes(data + b"x")
    if problem == "symlink":
        (tmp_path / "original").write_bytes(data)
        target.symlink_to(tmp_path / "original")
    monkeypatch.setattr(budget, "load_tokenizer", lambda: budget.verified_tokenizer_bytes(tmp_path))
    with pytest.raises(provider.GenerationError, match="^invalid_local_generation_tokenizer$"):
        run(lambda request: pytest.fail("HTTP dispatched"))


def test_explicit_acquisition_is_pinned_bounded_and_does_not_change_environment(tmp_path, monkeypatch):
    data = b'{"synthetic":"tokenizer"}'
    directory = tmp_path / "tokenizer"
    monkeypatch.setattr(budget, "TOKENIZER_DIR", directory)
    monkeypatch.setattr(budget, "TOKENIZER_SIZE", len(data))
    monkeypatch.setattr(budget, "TOKENIZER_SHA256", hashlib.sha256(data).hexdigest())
    actual_client = httpx.Client
    calls = []
    def handler(request):
        calls.append(str(request.url))
        assert "authorization" not in request.headers
        return httpx.Response(200, content=data)
    monkeypatch.setattr(httpx, "Client", lambda **kwargs: actual_client(
        **kwargs, transport=httpx.MockTransport(handler)))
    before = dict(os.environ)
    budget.acquire_tokenizer()
    budget.acquire_tokenizer()
    assert calls == [budget.TOKENIZER_URL]
    assert budget.verified_tokenizer_bytes(directory) == data
    assert dict(os.environ) == before


@pytest.mark.parametrize("payload", [b"corrupt", b"x" * 128])
def test_acquisition_failure_never_publishes_a_tokenizer(tmp_path, monkeypatch, payload):
    directory = tmp_path / "tokenizer"
    monkeypatch.setattr(budget, "TOKENIZER_DIR", directory)
    monkeypatch.setattr(budget, "TOKENIZER_SIZE", 32)
    actual_client = httpx.Client
    monkeypatch.setattr(httpx, "Client", lambda **kwargs: actual_client(
        **kwargs, transport=httpx.MockTransport(lambda request: httpx.Response(200, content=payload))))
    with pytest.raises(provider.GenerationError):
        budget.acquire_tokenizer()
    assert not (directory / "tokenizer.json").exists()
    assert not list(directory.glob(".pending-*"))


def test_unrelated_environment_flags_cannot_enable_transport(monkeypatch):
    monkeypatch.setenv("GROQ_LIVE_ENABLED", "true")
    monkeypatch.setenv("LIVE_INFERENCE_ENABLED", "true")
    def fail(**kwargs): pytest.fail("live HTTP transport constructed")
    monkeypatch.setattr(httpx, "HTTPTransport", fail)
    monkeypatch.setattr(httpx, "AsyncHTTPTransport", fail)
    with pytest.raises(provider.GenerationError, match="^external_transmission_not_approved$"):
        asyncio.run(provider.generate_structured([HumanMessage(content="test")], settings()))


def test_opted_in_transport_uses_zero_retries_without_network(monkeypatch):
    calls = []
    def fake(**kwargs):
        calls.append(kwargs)
        return httpx.MockTransport(lambda request: pytest.fail("HTTP dispatched"))
    monkeypatch.setattr(httpx, "HTTPTransport", fake)
    monkeypatch.setattr(httpx, "AsyncHTTPTransport", fake)
    # Test only the opted-in factory; no invocation, source permission or real HTTP.
    from app.generation.local_policy import LiveSession
    assert all(type(t) is httpx.MockTransport for t in provider._transports(None, settings(local_live_inference_enabled=True), LiveSession()))
    assert calls == [{"retries": 0}, {"retries": 0}]


def test_opted_in_transport_setup_error_is_sanitized_without_network(monkeypatch, capfd, caplog):
    def fail(**kwargs): raise RuntimeError(SYNTHETIC_KEY)
    from app.generation.local_policy import LiveSession
    monkeypatch.setattr(httpx, "HTTPTransport", fail)
    with pytest.raises(provider.GenerationError, match="^generation_failed$"):
        asyncio.run(provider.generate_structured([HumanMessage(content="test")],
            settings(local_live_inference_enabled=True), live_session=LiveSession()))
    assert capfd.readouterr() == ("", "")
    assert SYNTHETIC_KEY not in caplog.text


def test_real_pinned_tokenizer_compresses_without_truncation(real_generation_tokenizer):
    text = "Preserve all five original evidence chunks. " * 200
    tokenizer = real_generation_tokenizer
    encoded = tokenizer.encode(text, add_special_tokens=False)
    assert tokenizer.decode(encoded.ids, skip_special_tokens=False) == text
    assert len(encoded.ids) < len(text.encode()) / 2
    assert tokenizer.truncation is None and tokenizer.padding is None
    literal = tokenizer.encode("<|endoftext|>", add_special_tokens=False)
    assert len(literal.ids) > 1
    assert tokenizer.decode(literal.ids, skip_special_tokens=False) == "<|endoftext|>"


def test_sdk_budget_drift_cannot_dispatch_or_consume_a_call(monkeypatch):
    original = provider.request_content
    def drift(*args, **kwargs):
        body = json.loads(original(*args, **kwargs))
        body["response_format"]["json_schema"]["schema"]["description"] = "Synthetic SDK drift."
        return json.dumps(body).encode()
    monkeypatch.setattr(provider, "request_content", drift)
    with pytest.raises(provider.GenerationError, match="generation_budget_drift"):
        asyncio.run(provider.generate_structured(
            [provider.SystemMessage(content="Synthetic"), provider.HumanMessage(content="Synthetic")], settings(),
            interactive=True, mock_transport=httpx.MockTransport(lambda r: pytest.fail("drift reached HTTP"))))
