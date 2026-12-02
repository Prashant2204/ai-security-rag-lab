"""Opt-in and private-session controls; synthetic transports and clocks, no live calls."""

import asyncio
from copy import deepcopy
import json

from fastapi.testclient import TestClient
import httpx
import pytest

from app.api import boundary, runtime
from app.generation import budget, prompts, provider, rag
from app.generation.local_policy import LiveSession
from app.main import create_app
from support import MESSAGES, completion, settings
from support import response_for, QUESTION

pytestmark = pytest.mark.usefixtures("deny_network", "synthetic_rag_tokenizer")


def test_opt_in_is_strict_backend_only_and_never_mutates_environment(tmp_path, monkeypatch):
    path = tmp_path / '.env'
    path.write_text('GROQ_API_KEY=synthetic-local-key\nLOCAL_LIVE_INFERENCE_ENABLED=true\n')
    monkeypatch.delenv('LOCAL_LIVE_INFERENCE_ENABLED', raising=False)
    monkeypatch.delenv('GROQ_MODEL', raising=False)
    assert provider.load_settings(path).local_live_inference_enabled is True
    monkeypatch.setenv('LOCAL_LIVE_INFERENCE_ENABLED', 'false')
    assert provider.load_settings(path).local_live_inference_enabled is False
    for value in ('', 'TRUE', '1', 'yes'):
        monkeypatch.setenv('LOCAL_LIVE_INFERENCE_ENABLED', value)
        with pytest.raises(provider.GenerationError, match='^invalid_groq_configuration$'):
            provider.load_settings(path)
    monkeypatch.setenv('LOCAL_LIVE_INFERENCE_ENABLED', 'true')
    monkeypatch.setenv('GROQ_MODEL', 'openai/gpt-oss-20b')
    with pytest.raises(provider.GenerationError, match='^invalid_groq_configuration$'):
        provider.load_settings(path)
    assert settings().local_live_inference_enabled is False
    assert not prompts.AUTHORIZED_GROQ_SOURCES
    assert prompts.LOCAL_INTERACTIVE_SOURCES == frozenset({
        ('owasp-llm-top10', '2025', 'eee39216f0e6750fe08f11d17beb1b7e132557db3ed87dcd389cd3d035c4a4c1'),
        ('owasp-aisvs', '1.01', '4fe4d0189e2603f29fb0edfb4889aca9636134398abf1aa57b587fb630fcce43'),
        ('owasp-agentic-top10', '2026', 'a2db94cd00b08e0b3a5e5b619afe024bdbcd74503111085705e4f3dd886fcb5c'),
        ("ncsc-secure-ai", "1.0", "f61a22f012a999fdb1d9d555f484648ddc53a40cbd4313985a4e1da09dde87f9"),
        ("nist-genai-profile", "2024", "6e73620ab6b64e90ef2c04bf0e0d6246185a2f4b1b13cab0df494496cff89b6a"),
    })


def test_live_factory_requires_both_explicit_settings_and_session(monkeypatch):
    def deny(**kwargs): pytest.fail('constructed unapproved live transport')
    monkeypatch.setattr(httpx, 'HTTPTransport', deny)
    monkeypatch.setattr(httpx, 'AsyncHTTPTransport', deny)
    for config, session in [(settings(), LiveSession()), (settings(local_live_inference_enabled=True), None)]:
        with pytest.raises(provider.GenerationError, match='^external_transmission_not_approved$'):
            provider._transports(None, config, session)


def test_session_interval_cap_and_failed_attempt_reservation():
    now = [100.0]
    session = LiveSession(clock=lambda: now[0])
    for index in range(20):
        session.admit()
        assert session.attempts == index + 1 and session.retry_after() == 65
        now[0] += 64.9
        with pytest.raises(provider.GenerationError, match='generation_(rate_limited|session_exhausted)'):
            session.admit()
        assert session.attempts == index + 1
        now[0] += .1
    with pytest.raises(provider.GenerationError, match='^generation_session_exhausted$'):
        session.admit()


def test_interactive_has_no_lifetime_cap_token_ledger_or_synthetic_cooldown():
    session = LiveSession(interactive=True, clock=lambda: 0.0)
    for _ in range(100):
        session.observe({'x-ratelimit-remaining-tokens': '0'}, rate_limited=False)
        session.admit()
    assert session.attempts == 100 and session.retry_after() is None


@pytest.mark.parametrize('headers,delay', [
    ({'retry-after': '2'}, 2),
    ({'x-ratelimit-remaining-tokens': '0', 'x-ratelimit-reset-tokens': '30s'}, 30),
    ({'x-ratelimit-remaining-requests': '0', 'x-ratelimit-reset-requests': '1h'}, 3600),
    # Actual manual-session 429 headers included positive TPM balances.
    ({'retry-after': '22', 'x-ratelimit-remaining-tokens': '1167',
      'x-ratelimit-reset-tokens': '51.247s', 'x-ratelimit-remaining-requests': '991',
      'x-ratelimit-reset-requests': '777.599s'}, 52),
    ({'retry-after': '1', 'x-ratelimit-remaining-tokens': '4095',
      'x-ratelimit-reset-tokens': '29.287s'}, 30),
    ({'retry-after': '60', 'x-ratelimit-remaining-tokens': '4095',
      'x-ratelimit-reset-tokens': '29.287s'}, 60),
    ({'retry-after': '2', 'x-ratelimit-reset-tokens': 'invalid'}, 2),
    ({'x-ratelimit-reset-tokens': '3s'}, 3),
    ({'retry-after': '1', 'x-ratelimit-remaining-tokens': '4095',
      'x-ratelimit-reset-tokens': '29.287s', 'x-ratelimit-remaining-requests': '0',
      'x-ratelimit-reset-requests': '1h'}, 3600),
])
def test_interactive_only_actual_provider_429_establishes_a_cooldown(headers, delay):
    now = [0.0]
    session = LiveSession(interactive=True, clock=lambda: now[0])
    session.observe(headers, rate_limited=False)
    session.admit()
    session.observe(headers, rate_limited=True)
    with pytest.raises(provider.GenerationError, match='^provider_rate_limited$'):
        session.admit()
    assert session.attempts == 1 and session.retry_after() == delay
    now[0] = delay
    session.admit()
    assert session.attempts == 2 and session.retry_after() is None


@pytest.mark.parametrize('headers', [{}, {'retry-after': 'bad'}, {'retry-after': '999999999'},
    {'x-ratelimit-remaining-tokens': '0'}, {'x-ratelimit-remaining-tokens': '-1'}])
def test_interactive_missing_quota_headers_do_not_require_restart_or_guess_a_wait(headers):
    session = LiveSession(interactive=True, clock=lambda: 0.0)
    session.observe(headers, rate_limited=True)
    assert session.retry_after() is None
    session.admit()  # Only an explicit caller retry; no automatic retry.
    assert session.attempts == 1


@pytest.mark.parametrize('headers,limited,delay', [
    ({'retry-after': '120'}, True, 120),
    ({'x-ratelimit-remaining-tokens': '4000', 'x-ratelimit-reset-tokens': '1m30.5s'}, False, 91),
    ({'x-ratelimit-remaining-requests': '0', 'x-ratelimit-reset-requests': '2h1m'}, False, 7260),
    ({'x-ratelimit-remaining-tokens': '8000', 'x-ratelimit-reset-tokens': '20m'}, False, 65),
    ({'retry-after': '1'}, True, 65),
])
def test_provider_quota_headers_extend_but_never_shorten_cooldown(headers, limited, delay):
    now = [10.0]
    session = LiveSession(clock=lambda: now[0])
    session.admit()
    session.observe(headers, rate_limited=limited)
    assert session.retry_after() == delay
    with pytest.raises(provider.GenerationError, match='^generation_rate_limited$'):
        session.admit()
    now[0] += delay
    session.admit()


@pytest.mark.parametrize('headers', [{}, {'retry-after': 'private invalid value'},
    {'retry-after': '9999999999'}, {'x-ratelimit-remaining-tokens': '0'},
    {'x-ratelimit-remaining-tokens': '-1'}])
def test_unusable_rate_limit_data_stops_session_without_guessing(headers):
    now = [10.0]
    session = LiveSession(clock=lambda: now[0])
    session.admit()
    session.observe(headers, rate_limited=True)
    now[0] += 90000
    assert session.retry_after() is None
    with pytest.raises(provider.GenerationError, match='^generation_rate_limited$'):
        session.admit()
    assert session.attempts == 1


def test_budget_rejection_does_not_consume_attempt_but_provider_failure_does(monkeypatch):
    session = LiveSession()
    calls = []
    def handler(request):
        calls.append(True)
        return httpx.Response(429, json={'error': {'message': 'private provider details'}}, headers={'retry-after': '120'})
    transport = httpx.MockTransport(handler)
    config = settings(local_live_inference_enabled=True)
    monkeypatch.setattr(budget, 'MAX_INPUT_TOKENS', 1)
    with pytest.raises(provider.GenerationError, match='^generation_input_budget_exceeded$'):
        asyncio.run(provider.generate_structured(MESSAGES, config, mock_transport=transport, live_session=session))
    assert session.attempts == 0 and not calls
    monkeypatch.setattr(budget, 'MAX_INPUT_TOKENS', 5500)
    with pytest.raises(provider.GenerationError, match='^provider_rate_limited$'):
        asyncio.run(provider.generate_structured(MESSAGES, config, mock_transport=transport, live_session=session))
    assert session.attempts == 1 and len(calls) == 1 and session.retry_after() >= 119
    with pytest.raises(provider.GenerationError, match='^generation_rate_limited$'):
        asyncio.run(provider.generate_structured(MESSAGES, config, mock_transport=transport, live_session=session))
    assert session.attempts == 1 and len(calls) == 1


def test_enabled_rag_preserves_privacy_authorization_provenance_and_output_checks(demo):
    store, records, pages, policy = demo
    session = LiveSession(clock=lambda: 100.0)
    calls = []
    def handler(request):
        calls.append(True)
        data = json.loads(request.content)
        return completion(response_for(json.loads(data['messages'][1]['content'])))
    config = settings(local_live_inference_enabled=True)
    def invoke(question=QUESTION, sources=policy, refs=records):
        return asyncio.run(rag.answer_question(store, question, config, refs, pages,
            authorized_sources=sources, mock_transport=httpx.MockTransport(handler), live_session=session))
    with pytest.raises(provider.GenerationError, match='^outbound_sensitive_data$'):
        invoke(question='password="synthetic-private-value"')
    with pytest.raises(provider.GenerationError, match='^source_transmission_not_authorized$'):
        invoke(sources=prompts.LOCAL_INTERACTIVE_SOURCES)
    corrupt = deepcopy(records)
    next(iter(corrupt.values()))['text'] += ' altered'
    with pytest.raises(provider.GenerationError):
        invoke(refs=corrupt)
    assert not calls and session.attempts == 0
    result = invoke()
    assert result['status'] == 'answered' and result['claims'][0]['citations']
    assert len(calls) == 1 and session.attempts == 1


@pytest.mark.parametrize('client,host,origin,site,allowed', [
    ('127.0.0.1', '127.0.0.1:8000', None, None, True),
    ('::1', '[::1]:8000', 'http://127.0.0.1:5173', 'same-site', True),
    ('127.0.0.1', 'localhost:5173', 'http://localhost:5173', 'same-origin', True),
    ('192.0.2.1', '127.0.0.1:8000', None, None, False),
    ('127.0.0.1', 'public.invalid:8000', None, None, False),
    ('127.0.0.1', '127.0.0.1:8000', 'https://public.invalid', None, False),
    ('127.0.0.1', '127.0.0.1:8000', 'null', None, False),
    ('127.0.0.1', '127.0.0.1:8000', None, 'cross-site', False),
])
def test_local_boundary_before_body_or_application(client, host, origin, site, allowed):
    async def exercise():
        entered, output = [], []
        async def app(*args): entered.append(True)
        async def receive(): pytest.fail('guard read request body')
        async def send(message): output.append(message)
        headers = [(b'host', host.encode())]
        if origin: headers.append((b'origin', origin.encode()))
        if site: headers.append((b'sec-fetch-site', site.encode()))
        await boundary.LocalOnly(app)({'type': 'http', 'client': (client, 50000), 'headers': headers}, receive, send)
        assert bool(entered) == allowed
        if not allowed:
            assert output[0]['status'] == 403
            assert json.loads(output[1]['body']) == {'error': {'code': 'local_access_only'}}
    asyncio.run(exercise())


def test_status_and_sanitized_cooldown_contract():
    class Resources:
        generation_enabled = True
        def ready(self): pass
        def close(self): pass
        def answer(self, question, history=None):
            raise runtime.ApiError(429, 'provider_rate_limited', retry_after=65)
    with TestClient(create_app(resource_loader=Resources), base_url='http://127.0.0.1:8000',
                    client=('127.0.0.1', 50000)) as client:
        assert client.get('/ready').json() == {'status': 'ready', 'generation_enabled': True}
        response = client.post('/api/v1/questions', json={'question': 'General security question'})
        assert response.status_code == 429 and response.headers['retry-after'] == '65'
        assert response.json() == {'error': {'code': 'provider_rate_limited'}}
        assert client.post('/api/v1/questions', json={'question': 'Hello', 'local_live_inference_enabled': True}).status_code == 422


@pytest.mark.parametrize("body,heading,allowed", [
    ([1, 2, 3], [], False),
    ([19, 20], [], False),
    ([3], [2], False),
    ([4, 5], [3], True),
])
def test_ncsc_interactive_excerpt_policy_checks_body_and_heading_provenance(body, heading, allowed):
    record = {"source": {"source_id": "ncsc-secure-ai"}, "pdf_pages": body,
              "headings": [{"source_spans": [{"pdf_page_number": p} for p in heading]}]}
    assert prompts.interactive_excerpt_allowed(record) is allowed
    record["source"]["source_id"] = "nist-genai-profile"
    assert prompts.interactive_excerpt_allowed(record)


def test_nist_interactive_excerpt_policy_excludes_only_the_contact_chunk():
    record = {"source": {"source_id": "nist-genai-profile"}, "pdf_pages": [3],
              "chunk_id": "71edeb251f9be87c43c58359b4f3b11509831057be5a22a10a25adc646c92e0f"}
    assert not prompts.interactive_excerpt_allowed(record)
    assert prompts.interactive_excerpt_allowed({**record, "chunk_id": "a" * 64})
