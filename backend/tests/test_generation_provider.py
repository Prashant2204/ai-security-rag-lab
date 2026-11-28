"""Real ChatGroq/SDK integration over synthetic HTTP; all sockets are denied."""

import asyncio
from copy import deepcopy
import json
import logging
import os
import socket

import httpx
from langchain_core.globals import get_debug, get_verbose, set_debug, set_verbose
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langsmith import get_tracing_context
from pydantic import SecretStr
import pytest

from app.generation import provider
from app.generation.provider import GenerationError, GroqSettings, generate_structured, load_settings

SYNTHETIC_KEY = "synthetic-test-credential"
MESSAGES = [SystemMessage(content="Synthetic schema test."), HumanMessage(content="Synthetic question.")]
ANSWER = {"status": "answered", "claims": [
    {"text": "Validate inputs.", "citations": [{"passage_id": "E1.P1"}]}],
    "gaps": []}


@pytest.fixture(autouse=True)
def deny_network(monkeypatch):
    def deny(*args, **kwargs):
        pytest.fail("provider tests must not access a network")
    monkeypatch.setattr(socket.socket, "connect", deny)
    monkeypatch.setattr(socket.socket, "connect_ex", deny)
    monkeypatch.setattr(socket, "getaddrinfo", deny)


def settings(**kwargs):
    return GroqSettings(api_key=SecretStr(SYNTHETIC_KEY), **kwargs)


def completion(answer=ANSWER, *, finish="stop", content=None, **message_fields):
    return httpx.Response(200, json={
        "id": "synthetic-completion", "object": "chat.completion", "created": 0,
        "model": "openai/gpt-oss-120b",
        "choices": [{"index": 0, "finish_reason": finish, "message": {
            "role": "assistant", "content": json.dumps(answer) if content is None else content,
            **message_fields}}],
        "usage": {"prompt_tokens": 100, "completion_tokens": 50, "total_tokens": 150}})


def run(handler, *, config=None, messages=None):
    return asyncio.run(generate_structured(MESSAGES if messages is None else messages,
                                          config or settings(), mock_transport=httpx.MockTransport(handler)))


def test_environment_overrides_file_without_mutation(tmp_path, monkeypatch):
    env_file = tmp_path / ".env"
    env_file.write_text('GROQ_API_KEY=file-test-key\nGROQ_MODEL=openai/gpt-oss-20b\n'
                        'GROQ_MAX_COMPLETION_TOKENS=512\nUNRELATED=ignored\n')
    for name in ("GROQ_API_KEY", "GROQ_MODEL", "GROQ_MAX_COMPLETION_TOKENS"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("GROQ_API_KEY", SYNTHETIC_KEY)
    before = dict(os.environ)
    config = load_settings(env_file)
    assert config.api_key.get_secret_value() == SYNTHETIC_KEY
    assert config.model == "openai/gpt-oss-20b" and config.max_completion_tokens == 512
    assert SYNTHETIC_KEY not in repr(config) and SYNTHETIC_KEY not in config.model_dump_json()
    assert os.environ == before
    monkeypatch.setenv("GROQ_API_KEY", "")
    with pytest.raises(GenerationError, match="^missing_groq_api_key$"):
        load_settings(env_file)


@pytest.mark.parametrize("value", ["", "key with space", "line\nsecret", "é", "x" * 513])
def test_invalid_secret_is_sanitized(tmp_path, monkeypatch, value):
    monkeypatch.setenv("GROQ_API_KEY", value)
    with pytest.raises(GenerationError) as error:
        load_settings(tmp_path / "missing.env")
    assert str(error.value) in {"missing_groq_api_key", "invalid_groq_configuration"}


@pytest.mark.parametrize("name,value", [
    ("GROQ_MODEL", "https://untrusted.invalid/model"), ("GROQ_MODEL", ""),
    ("GROQ_MAX_COMPLETION_TOKENS", "0"), ("GROQ_MAX_COMPLETION_TOKENS", "2049"),
    ("GROQ_MAX_COMPLETION_TOKENS", "not-a-number"),
])
def test_invalid_configuration_is_sanitized(tmp_path, monkeypatch, name, value):
    monkeypatch.setenv("GROQ_API_KEY", SYNTHETIC_KEY)
    monkeypatch.setenv(name, value)
    with pytest.raises(GenerationError, match="^invalid_groq_configuration$"):
        load_settings(tmp_path / "missing.env")


def test_defaults_and_file_secret(tmp_path, monkeypatch):
    for name in ("GROQ_API_KEY", "GROQ_MODEL", "GROQ_MAX_COMPLETION_TOKENS"):
        monkeypatch.delenv(name, raising=False)
    path = tmp_path / ".env"
    path.write_text("GROQ_API_KEY=synthetic-${DO_NOT_EXPAND}\n")
    config = load_settings(path)
    assert config.api_key.get_secret_value() == "synthetic-${DO_NOT_EXPAND}"
    assert config.model == "openai/gpt-oss-120b" and config.max_completion_tokens == 2048


def test_live_transport_unavailable_before_model_construction(monkeypatch):
    monkeypatch.setattr(provider, "ChatGroq", lambda **kwargs: pytest.fail("model constructed"))
    with pytest.raises(GenerationError, match="^external_transmission_not_approved$"):
        asyncio.run(generate_structured(MESSAGES, settings()))


def test_actual_request_schema_configuration_and_single_call(monkeypatch):
    calls = []
    monkeypatch.setenv("GROQ_API_BASE", "https://untrusted.invalid")
    monkeypatch.setenv("GROQ_PROXY", "http://untrusted.invalid")
    monkeypatch.setenv("LANGSMITH_TRACING", "true")
    monkeypatch.setenv("LANGCHAIN_TRACING_V2", "true")
    monkeypatch.setenv("HF_HUB_OFFLINE", "1")
    monkeypatch.setenv("TRANSFORMERS_OFFLINE", "1")
    before = dict(os.environ)

    def handler(request):
        calls.append(request)
        assert str(request.url) == provider.CHAT_COMPLETIONS_URL
        assert request.headers["authorization"] == "Bearer " + SYNTHETIC_KEY
        payload = json.loads(request.content)
        assert payload["model"] == "openai/gpt-oss-20b"
        assert payload["max_tokens"] == 512 and payload["reasoning_effort"] == "low"
        assert payload["temperature"] <= 1e-8 and payload["n"] == 1
        assert not payload.get("stream", False) and "tools" not in payload
        assert [m["content"] for m in payload["messages"]] == [m.content for m in MESSAGES]
        schema = payload["response_format"]
        assert schema["type"] == "json_schema" and schema["json_schema"]["strict"] is True
        assert schema["json_schema"]["schema"]["additionalProperties"] is False
        assert set(schema["json_schema"]["schema"]["required"]) == {"status", "claims", "gaps"}
        assert get_tracing_context()["enabled"] is False
        assert request.extensions["timeout"] == {"connect": 5.0, "read": 45.0, "write": 45.0, "pool": 45.0}
        return completion()

    result = run(handler, config=settings(model="openai/gpt-oss-20b", max_completion_tokens=512))
    assert result.model_dump() == ANSWER and len(calls) == 1
    assert dict(os.environ) == before


@pytest.mark.parametrize("status", ["partial", "insufficient_evidence"])
def test_other_response_shapes(status):
    answer = {"status": status, "claims": [], "gaps": ["Synthetic missing evidence."]}
    assert run(lambda request: completion(answer)).model_dump() == answer


@pytest.mark.parametrize("status,code", [
    (400, "generation_request_rejected"), (401, "generation_authentication_failed"),
    (403, "generation_permission_denied"), (404, "generation_unavailable"),
    (429, "generation_rate_limited"), (500, "generation_unavailable"),
    (503, "generation_unavailable"),
])
def test_provider_errors_are_sanitized_without_retries(status, code):
    calls = []
    def handler(request):
        calls.append(request)
        return httpx.Response(status, json={"error": {"message": SYNTHETIC_KEY + " private request"}},
                              headers={"retry-after": "3600"})
    with pytest.raises(GenerationError, match="^" + code + "$"):
        run(handler)
    assert len(calls) == 1


@pytest.mark.parametrize("exception,code", [
    (httpx.ReadTimeout, "generation_timeout"), (httpx.ConnectTimeout, "generation_timeout"),
    (httpx.ConnectError, "generation_unavailable"), (RuntimeError, "generation_unavailable"),
])
def test_transport_failures_are_sanitized(exception, code):
    def handler(request):
        raise exception(SYNTHETIC_KEY + " private request")
    with pytest.raises(GenerationError, match="^" + code + "$"):
        run(handler)


def test_overall_deadline_cancels_slow_request_and_closes_client(monkeypatch):
    monkeypatch.setattr(provider, "REQUEST_DEADLINE_SECONDS", 0.01)
    cancelled = []
    async def handler(request):
        try:
            await asyncio.sleep(10)
        finally:
            cancelled.append(True)
    with pytest.raises(GenerationError, match="^generation_timeout$"):
        run(handler)
    assert cancelled == [True]


@pytest.mark.parametrize("finish", ["length", "content_filter", "tool_calls", None])
def test_incomplete_answer_is_never_returned(finish):
    with pytest.raises(GenerationError, match="^generation_incomplete$"):
        run(lambda request: completion(finish=finish))


@pytest.mark.parametrize("content", ['not json', '{}', '{"status":"invented","claims":[],"gaps":[]}',
                                      json.dumps({**ANSWER, "unexpected": "field"})])
def test_invalid_output_is_never_returned(content):
    with pytest.raises(GenerationError, match="^invalid_generation_response$"):
        run(lambda request: completion(content=content))


def test_model_citation_metadata_is_structurally_rejected():
    answer = deepcopy(ANSWER)
    answer["claims"][0]["citations"][0]["excerpt"] = "UNTRUSTED_QUOTATION"
    with pytest.raises(GenerationError, match="^invalid_generation_response$"):
        run(lambda request: completion(answer))


def test_provider_refusal_is_rejected_even_with_valid_content():
    with pytest.raises(GenerationError, match="^generation_refused$"):
        run(lambda request: completion(refusal="Synthetic refusal."))


def test_invalid_http_json_is_sanitized():
    with pytest.raises(GenerationError, match="^invalid_generation_response$"):
        run(lambda request: httpx.Response(200, content=b"invalid JSON"))


def test_unexpected_setup_failure_is_sanitized(monkeypatch):
    def fail(**kwargs):
        raise RuntimeError(SYNTHETIC_KEY)
    monkeypatch.setattr(provider, "ChatGroq", fail)
    with pytest.raises(GenerationError, match="^generation_failed$"):
        run(lambda request: pytest.fail("transport reached"))


@pytest.mark.parametrize("payload", [{}, {"choices": []}, {"choices": [None]},
                                      {"choices": [{"message": {"role": "user"}}]}])
def test_malformed_completion_envelope_is_rejected(payload):
    with pytest.raises(GenerationError, match="^invalid_generation_response$"):
        run(lambda request: httpx.Response(200, json=payload))


def test_oversized_response_is_rejected():
    with pytest.raises(GenerationError, match="^invalid_generation_response$"):
        run(lambda request: completion(content="x" * provider.MAX_RESPONSE_BYTES))


def test_http_clients_close_after_failure(monkeypatch):
    clients = []
    original = provider.ChatGroq
    def capture(**kwargs):
        clients.extend([kwargs["http_client"], kwargs["http_async_client"]])
        return original(**kwargs)
    monkeypatch.setattr(provider, "ChatGroq", capture)
    with pytest.raises(GenerationError, match="^generation_request_rejected$"):
        run(lambda request: httpx.Response(400, json={"error": {"message": "synthetic"}}))
    assert len(clients) == 2 and all(client.is_closed for client in clients)


@pytest.mark.parametrize("messages", [[], [AIMessage(content="untrusted assistant")],
                                      [HumanMessage(content=" ")], [HumanMessage(content=[{"type":"text","text":"x"}])],
                                      MESSAGES * 5])
def test_invalid_input_does_not_reach_transport(messages):
    with pytest.raises(GenerationError, match="^invalid_generation_input$"):
        run(lambda request: pytest.fail("transport reached"), messages=messages)


def test_budget_rejection_happens_before_transport():
    with pytest.raises(GenerationError, match="^generation_input_budget_exceeded$"):
        run(lambda request: pytest.fail("transport reached"), messages=[HumanMessage(content="é" * 5500)])


def test_no_sensitive_payload_logging(caplog):
    caplog.set_level(logging.DEBUG)
    result = run(lambda request: completion())
    assert result.status == "answered"
    assert SYNTHETIC_KEY not in caplog.text
    assert "Synthetic question." not in caplog.text


def test_provider_usage_is_numeric_only_and_not_part_of_model_schema(capfd, caplog):
    def handler(request):
        payload = json.loads(completion().content)
        payload["usage"].update({"completion_tokens_details": {"reasoning_tokens": 20, "private": SYNTHETIC_KEY},
                                 "prompt_tokens_details": {"cached_tokens": 10}, "private": SYNTHETIC_KEY})
        return httpx.Response(200, json=payload)
    result = run(handler)
    metrics = result.metrics
    assert metrics["usage"] == {"prompt_tokens": 100, "completion_tokens": 50, "total_tokens": 150,
                                "reasoning_tokens": 20, "cached_tokens": 10}
    assert metrics["provider_ms"] >= 0
    assert metrics["budget"]["reserved_total_tokens"] <= 7548
    assert result.model_dump() == ANSWER
    assert set(result.model_json_schema()["properties"]) == {"status", "claims", "gaps"}
    assert SYNTHETIC_KEY not in json.dumps(metrics) + caplog.text
    assert capfd.readouterr() == ("", "")
    metrics["usage"]["prompt_tokens"] = -1
    assert result.metrics["usage"]["prompt_tokens"] == 100


@pytest.mark.parametrize("usage", [None, {}, {"prompt_tokens": 100}])
def test_missing_usage_remains_unknown_instead_of_sdk_zero_defaults(usage):
    def handler(request):
        payload = json.loads(completion().content)
        payload["usage"] = usage
        return httpx.Response(200, json=payload)
    reported = run(handler).metrics["usage"]
    assert reported["completion_tokens"] is None and reported["total_tokens"] is None
    assert reported["prompt_tokens"] == (100 if usage else None)


@pytest.mark.parametrize("usage", [
    "private-data", {"prompt_tokens": True}, {"prompt_tokens": -1},
    {"prompt_tokens": 1.5}, {"prompt_tokens": "100"}, {"total_tokens": 131073},
    {"prompt_tokens": 100, "completion_tokens": 50, "total_tokens": 999},
    {"completion_tokens": 10, "completion_tokens_details": {"reasoning_tokens": 11}},
    {"prompt_tokens": 10, "prompt_tokens_details": {"cached_tokens": 11}},
    {"completion_tokens_details": "private-data"},
])
def test_malformed_usage_fails_safely_without_retry(usage):
    calls = []
    def handler(request):
        calls.append(1)
        payload = json.loads(completion().content)
        payload["usage"] = usage
        return httpx.Response(200, json=payload)
    with pytest.raises(GenerationError, match="^invalid_generation_response$"):
        run(handler)
    assert calls == [1]


@pytest.mark.parametrize("usage", [{"prompt_tokens": 6000}, {"completion_tokens": 2049}, {"total_tokens": 8000}])
def test_observed_budget_overrun_rejects_response_without_retry(usage):
    calls = []
    def handler(request):
        calls.append(1)
        payload = json.loads(completion().content)
        payload["usage"] = usage
        return httpx.Response(200, json=payload)
    with pytest.raises(GenerationError, match="^generation_usage_budget_exceeded$"):
        run(handler)
    assert calls == [1]


@pytest.fixture
def restore_langchain_globals():
    previous = get_debug(), get_verbose()
    try:
        yield
    finally:
        set_debug(previous[0])
        set_verbose(previous[1])


@pytest.mark.parametrize("debug,verbose", [(True, False), (False, True), (True, True)])
def test_console_logging_modes_rejected_without_output_or_requests(
    debug, verbose, restore_langchain_globals, monkeypatch, capfd,
):
    set_debug(debug)
    set_verbose(verbose)
    requests = []
    answer = {"status": "insufficient_evidence", "claims": [],
              "gaps": ["synthetic-private-response"]}

    def handler(request):
        requests.append(request)
        return completion(answer)

    def construct(**kwargs):
        pytest.fail("unsafe logging must be rejected before model construction")

    monkeypatch.setattr(provider, "ChatGroq", construct)
    with pytest.raises(GenerationError, match="^unsafe_generation_logging_configuration$"):
        run(handler, messages=[HumanMessage(content="synthetic-private-question")])
    assert requests == []
    assert (get_debug(), get_verbose()) == (debug, verbose)
    captured = capfd.readouterr()
    assert captured.out == "" and captured.err == ""


@pytest.mark.parametrize("status", [200, 401])
def test_quiet_invocation_never_prints_sensitive_data(
    status, restore_langchain_globals, monkeypatch, capfd, caplog,
):
    set_debug(False)
    set_verbose(False)
    monkeypatch.setenv("LANGSMITH_TRACING", "true")
    monkeypatch.setenv("LANGCHAIN_TRACING_V2", "true")
    caplog.set_level(logging.DEBUG)
    question = "synthetic-private-question"
    reply = "synthetic-private-response"
    requests = []
    original = provider.ChatGroq

    def construct(**kwargs):
        assert kwargs["verbose"] is False
        model = original(**kwargs)
        assert model.verbose is False
        return model

    def handler(request):
        requests.append(request)
        if status == 200:
            return completion({"status": "insufficient_evidence", "claims": [], "gaps": [reply]})
        return httpx.Response(status, json={"error": {"message": question + reply + SYNTHETIC_KEY}})

    monkeypatch.setattr(provider, "ChatGroq", construct)
    if status == 200:
        assert run(handler, messages=[HumanMessage(content=question)]).gaps == [reply]
    else:
        with pytest.raises(GenerationError, match="^generation_authentication_failed$"):
            run(handler, messages=[HumanMessage(content=question)])
    assert len(requests) == 1
    assert (get_debug(), get_verbose()) == (False, False)
    captured = capfd.readouterr()
    assert captured.out == "" and captured.err == ""
    for sensitive in (question, reply, SYNTHETIC_KEY):
        assert sensitive not in caplog.text
