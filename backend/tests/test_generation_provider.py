"""Real ChatGroq/SDK integration over synthetic HTTP; all sockets are denied."""

import asyncio
from copy import deepcopy
import json
import logging
import os

import httpx
from langchain_core.globals import get_debug, get_verbose, set_debug, set_verbose
from langchain_core.messages import AIMessage, HumanMessage
from langsmith import get_tracing_context
import pytest

from app.generation import provider
from support import SYNTHETIC_KEY, MESSAGES, ANSWER, settings, completion, run_provider as run
from app.generation.provider import GenerationError, generate_structured, load_settings

pytestmark = pytest.mark.usefixtures("deny_network")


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
    assert load_settings(env_file).api_key is None


@pytest.mark.parametrize("value", ["", "key with space", "line\nsecret", "é", "x" * 513])
def test_invalid_secret_is_sanitized(tmp_path, monkeypatch, value):
    monkeypatch.setenv("GROQ_API_KEY", value)
    monkeypatch.setenv("LOCAL_LIVE_INFERENCE_ENABLED", "true")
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


def test_default_settings_reject_before_model_construction(monkeypatch):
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
        assert set(schema["json_schema"]["schema"]["required"]) == {"status", "claims", "gaps", "clarifications"}
        properties = schema["json_schema"]["schema"]["properties"]
        assert "necessary USER fact" in properties["status"]["description"]
        assert "empty for insufficient_evidence" in properties["claims"]["description"]
        assert "[] for answered/needs_context" in properties["gaps"]["description"]
        assert "[] for every other status" in properties["clarifications"]["description"]
        assert properties["clarifications"]["maxItems"] == 3
        assert properties["clarifications"]["items"]["enum"] == ["architecture", "capabilities", "data", "access", "reference"]
        assert "necessary checks do not prove sufficient authorization" in properties["claims"]["items"]["properties"]["text"]["description"]
        assert get_tracing_context()["enabled"] is False
        assert request.extensions["timeout"] == {"connect": 5.0, "read": 45.0, "write": 45.0, "pool": 45.0}
        return completion()

    result = run(handler, config=settings(model="openai/gpt-oss-20b", max_completion_tokens=512))
    assert result.model_dump() == ANSWER and len(calls) == 1
    assert dict(os.environ) == before


@pytest.mark.parametrize("status", ["partial", "insufficient_evidence"])
def test_other_response_shapes(status):
    answer = {"status": status, "claims": [], "gaps": ["Synthetic missing evidence."], "clarifications": []}
    assert run(lambda request: completion(answer)).model_dump() == answer


@pytest.mark.parametrize("status,code", [
    (400, "generation_request_rejected"), (401, "generation_authentication_failed"),
    (403, "generation_permission_denied"), (404, "generation_unavailable"),
    (429, "provider_rate_limited"), (500, "generation_unavailable"),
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
    assert set(result.model_json_schema()["properties"]) == {"status", "claims", "gaps", "clarifications"}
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


@pytest.mark.parametrize("contents", ["", 'GROQ_API_KEY=""\n'])
def test_offline_settings_need_no_key_or_placeholder(tmp_path, monkeypatch, contents):
    path = tmp_path / ".env"
    path.write_text(contents)
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.delenv("LOCAL_LIVE_INFERENCE_ENABLED", raising=False)
    before = dict(os.environ)
    config = load_settings(path)
    assert config.api_key is None and config.local_live_inference_enabled is False
    assert "api_key" not in config.model_dump() and os.environ == before


def test_enabled_settings_reject_missing_key_before_clients(tmp_path, monkeypatch):
    from pydantic import ValidationError

    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.setenv("LOCAL_LIVE_INFERENCE_ENABLED", "true")
    with pytest.raises(GenerationError, match="^missing_groq_api_key$"):
        load_settings(tmp_path / "missing.env")
    with pytest.raises(ValidationError):
        provider.GroqSettings(local_live_inference_enabled=True)


@pytest.mark.parametrize("enabled,session,code", [
    (False, False, "external_transmission_not_approved"),
    (False, True, "external_transmission_not_approved"),
    (True, False, "external_transmission_not_approved"),
    (True, True, "missing_groq_api_key"),
])
def test_missing_key_never_reaches_clients_or_ambient_sdk_credentials(monkeypatch, enabled, session, code):
    from app.generation.local_policy import LiveSession

    monkeypatch.setenv("GROQ_API_KEY", SYNTHETIC_KEY)
    def deny(*args, **kwargs):
        pytest.fail("unapproved provider client/transport constructed")
    monkeypatch.setattr(provider, "ChatGroq", deny)
    monkeypatch.setattr(httpx, "HTTPTransport", deny)
    monkeypatch.setattr(httpx, "AsyncHTTPTransport", deny)
    # Trusted model_copy can bypass Pydantic; the transport guard must still reject.
    config = provider.GroqSettings().model_copy(update={"local_live_inference_enabled": enabled})
    with pytest.raises(GenerationError, match="^" + code + "$"):
        asyncio.run(generate_structured(MESSAGES, config, live_session=LiveSession() if session else None))


def test_mocked_provider_without_key_cannot_fall_back_to_environment(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", SYNTHETIC_KEY)
    monkeypatch.setattr(provider, "ChatGroq", lambda **kwargs: pytest.fail("SDK constructed without explicit key"))
    with pytest.raises(GenerationError, match="^missing_groq_api_key$"):
        asyncio.run(generate_structured(MESSAGES, provider.GroqSettings(),
            mock_transport=httpx.MockTransport(lambda request: pytest.fail("HTTP dispatched"))))


def diagnostic_records(caplog):
    return [json.loads(record.getMessage().split(' ', 1)[1]) for record in caplog.records
            if record.name == 'uvicorn.error' and record.getMessage().startswith('development_inference ')]


def test_development_diagnostics_capture_only_allowlisted_metadata(caplog):
    from app.generation.diagnostics import development_diagnostics
    caplog.set_level(logging.INFO, logger='uvicorn.error')
    def handler(request):
        data = json.loads(completion(ANSWER).content)
        return httpx.Response(200, json=data, headers={
            'x-ratelimit-limit-requests': '1000', 'x-ratelimit-remaining-requests': '998',
            'x-ratelimit-limit-tokens': '8000', 'x-ratelimit-remaining-tokens': '7000',
            'x-ratelimit-reset-tokens': '2m3s', 'x-ratelimit-reset-requests': 'PRIVATE_HEADER_TEXT',
            'x-private': SYNTHETIC_KEY})
    with development_diagnostics():
        asyncio.run(generate_structured([HumanMessage(content='PRIVATE_PROMPT_TEXT')], settings(),
            mock_transport=httpx.MockTransport(handler)))
    record, = diagnostic_records(caplog)
    call, = record['calls']
    assert record['outcome'] == 'completed' and record['failed_call'] is None
    assert call['purpose'] == 'rag_generation' and call['index'] == 1 and call['dispatched']
    assert call['provider_status'] == 200 and call['duration_ms'] >= 0
    assert call['provider_error_category'] is None
    assert call['finish_reason'] == 'stop'
    assert call['usage'] == record['usage'] == {'prompt_tokens': 100, 'completion_tokens': 50, 'total_tokens': 150,
        'reasoning_tokens': None, 'cached_tokens': None}
    assert call['rate_limits']['x-ratelimit-reset-tokens'] == 123
    assert call['rate_limits']['x-ratelimit-reset-requests'] is None
    assert call['rate_limits']['x-ratelimit-remaining-tokens'] == 7000
    for private in (SYNTHETIC_KEY, 'PRIVATE_PROMPT_TEXT', 'PRIVATE_GENERATED_TEXT', 'PRIVATE_HEADER_TEXT', 'Validate inputs.'):
        assert private not in caplog.text


@pytest.mark.parametrize('failure', ['429', 'incomplete'])
def test_development_diagnostics_identify_failed_call_with_usage_or_unknown(caplog, failure):
    from app.generation.diagnostics import development_diagnostics
    caplog.set_level(logging.INFO, logger='uvicorn.error')
    calls = []
    def handler(request):
        calls.append(1)
        if failure == '429':
            return httpx.Response(429, json={'error': {'message': SYNTHETIC_KEY}}, headers={'retry-after': '2'})
        return completion(ANSWER, finish='length')
    async def invoke():
        await generate_structured(MESSAGES, settings(), mock_transport=httpx.MockTransport(handler))
    with pytest.raises(GenerationError), development_diagnostics():
        asyncio.run(invoke())
    record, = diagnostic_records(caplog)
    call = record['calls'][-1]
    assert len(calls) == 1 and record['failed_call'] == 1
    assert record['last_call'] == 1 and record['failure_location'] == 'model_call'
    assert call['provider_status'] == (429 if failure == '429' else 200)
    assert call['failure_reason'] == ('provider_rate_limited' if failure == '429' else 'generation_incomplete')
    assert call['provider_error_category'] is None
    assert call['finish_reason'] == (None if failure == '429' else 'length')
    assert record['usage']['total_tokens'] == (None if failure == '429' else 150)
    assert SYNTHETIC_KEY not in caplog.text


@pytest.mark.parametrize('category', ['json_validate_failed', 'tool_use_failed', 'context_length_exceeded'])
def test_http400_category_is_private_allowlisted_and_has_no_raw_content(caplog, capsys, category):
    from app.generation.diagnostics import development_diagnostics
    caplog.set_level(logging.INFO, logger='uvicorn.error')
    calls = []
    def handler(request):
        calls.append(1)
        return httpx.Response(400, json={'error': {'code': category,
            'message': SYNTHETIC_KEY + ' PRIVATE_USER_TEXT', 'type': 'PRIVATE_ERROR_TYPE',
            'failed_generation': 'PRIVATE_GENERATED_TEXT', 'param': 'PRIVATE_PARAMETER'}})
    async def invoke():
        await generate_structured(MESSAGES, settings(), mock_transport=httpx.MockTransport(handler))
    with pytest.raises(GenerationError, match='^generation_request_rejected$') as caught, development_diagnostics():
        asyncio.run(invoke())
    record, = diagnostic_records(caplog)
    call = record['calls'][-1]
    assert len(calls) == 1 and record['failed_call'] == 1
    assert call['provider_status'] == 400 and call['provider_error_category'] == category
    assert call['purpose'] == 'rag_generation'
    assert call['usage']['total_tokens'] is None and record['failure_location'] == 'model_call'
    assert call['failure_reason'] == record['failure_reason'] == 'generation_request_rejected'
    assert vars(caught.value) == {} and caught.value.__cause__ is None
    for private in (SYNTHETIC_KEY, 'PRIVATE_USER_TEXT', 'PRIVATE_ERROR_TYPE',
                    'PRIVATE_GENERATED_TEXT', 'PRIVATE_PARAMETER'):
        assert private not in caplog.text and private not in str(caught.value)
    assert capsys.readouterr() == ('', '')
    with development_diagnostics():
        run(lambda request: completion())
    assert diagnostic_records(caplog)[-1]['calls'][0]['provider_error_category'] is None


@pytest.mark.parametrize('body', [
    {}, None, {'error': None}, {'error': []}, {'error': 'PRIVATE_USER_TEXT'},
    {'error': {'code': None}}, {'error': {'code': []}}, {'error': {'code': {'private': 'PRIVATE_USER_TEXT'}}},
    {'error': {'code': 'PRIVATE_USER_TEXT'}},
    {'error': {'code': 'json_validate_failed PRIVATE_USER_TEXT'}},
    {'code': 'json_validate_failed'}, '<html>PRIVATE_USER_TEXT</html>',
])
def test_http400_unknown_or_malformed_category_never_copies_provider_values(caplog, body):
    from app.generation.diagnostics import development_diagnostics
    caplog.set_level(logging.INFO, logger='uvicorn.error')
    def handler(request):
        return httpx.Response(400, text=body) if isinstance(body, str) else httpx.Response(400, json=body)
    with pytest.raises(GenerationError, match='^generation_request_rejected$'), development_diagnostics():
        run(handler)
    record, = diagnostic_records(caplog)
    assert record['calls'][0]['provider_error_category'] == 'unclassified_bad_request'
    assert record['calls'][0]['provider_status'] == 400
    assert 'PRIVATE_USER_TEXT' not in caplog.text


def test_development_diagnostics_sanitize_unknown_failures_and_reset_scope(caplog):
    from app.generation.diagnostics import development_diagnostics
    caplog.set_level(logging.INFO, logger='uvicorn.error')
    with pytest.raises(RuntimeError), development_diagnostics():
        raise RuntimeError(SYNTHETIC_KEY)
    record, = diagnostic_records(caplog)
    assert record['failure_reason'] == 'generation_failed' and record['calls'] == []
    run(lambda request: completion())  # Outside the development scope: no metadata emission.
    assert len(diagnostic_records(caplog)) == 1 and SYNTHETIC_KEY not in caplog.text



def test_diagnostics_show_cached_cooldown_without_claiming_another_provider_request(caplog):
    from app.generation.diagnostics import development_diagnostics
    from app.generation.local_policy import LiveSession
    caplog.set_level(logging.INFO, logger='uvicorn.error')
    session = LiveSession(interactive=True, clock=lambda: 0.0)
    calls = []
    def handler(request):
        calls.append(1)
        return httpx.Response(429, json={'error': {'message': 'PRIVATE_PROVIDER_TEXT'}}, headers={'retry-after': '30'})
    for _ in range(2):
        with pytest.raises(GenerationError, match='provider_rate_limited'), development_diagnostics():
            asyncio.run(generate_structured(MESSAGES, settings(), live_session=session, mock_transport=httpx.MockTransport(handler)))
    first, blocked = diagnostic_records(caplog)
    assert first['calls'][0]['dispatched'] and first['calls'][0]['provider_status'] == 429
    assert not blocked['calls'][0]['dispatched'] and blocked['calls'][0]['provider_status'] is None
    assert len(calls) == session.attempts == 1 and 'PRIVATE_PROVIDER_TEXT' not in caplog.text
