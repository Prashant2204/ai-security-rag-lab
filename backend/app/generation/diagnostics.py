"""Private evaluation seams and content-free local development diagnostics."""

from contextlib import contextmanager
from contextvars import ContextVar
from functools import wraps
import json
import logging
import time
from uuid import UUID

CITATION_FAILURE_REASONS = frozenset({
    "citation_reference_invalid",
    "citation_excerpt_empty",
    "citation_validation_internal_error",
})
ANSWER_FAILURE_REASONS = frozenset({
    "answer_schema_invalid", "answer_gap_blank", "answer_clarifications_duplicate",
    "answer_needs_context_shape", "answer_clarifications_unexpected",
    "answer_answered_shape", "answer_partial_shape", "answer_insufficient_evidence_shape",
    "answer_claim_blank", "answer_claim_uncited", "answer_validation_internal_error",
    "output_sensitive_data", "output_unsafe_unicode", "output_invalid_text",
    "output_instruction_disclosure", "output_validation_internal_error",
})
_citation_observation: ContextVar[dict | None] = ContextVar("citation_observation", default=None)


@contextmanager
def citation_diagnostics():
    """Python-only controlled evaluation scope; no CLI/env switch or logging.

    Retain only the first fixed citation reason and first answer/output rejection reason,
    never rejected content or indices. Other existing public error codes remain
    unchanged; this does not capture provider parsing failures or raw replies.
    Context-local state isolates concurrent calls and is reset even on failure.
    This grants no source permission and does not enable live inference.
    """
    observation = {"citation_failure_reason": None, "answer_failure_reason": None}
    token = _citation_observation.set(observation)
    try:
        yield observation
    finally:
        _citation_observation.reset(token)


def _observe_citation_failure(reason: str) -> None:
    observation = _citation_observation.get()
    if observation is not None and observation["citation_failure_reason"] is None:
        observation["citation_failure_reason"] = (
            reason if reason in CITATION_FAILURE_REASONS else "citation_validation_internal_error")


def _observe_answer_failure(reason: str) -> None:
    observation = _citation_observation.get()
    if observation is not None and observation["answer_failure_reason"] is None:
        observation["answer_failure_reason"] = (
            reason if reason in ANSWER_FAILURE_REASONS else "answer_validation_internal_error")


_generation_observer: ContextVar = ContextVar("generation_observer", default=None)


@contextmanager
def _generation_scope(observer):
    """Trusted evaluation code only; never installed through HTTP or environment."""
    token = _generation_observer.set(observer)
    try:
        yield
    finally:
        _generation_observer.reset(token)


def _observe(event, value):
    observer = _generation_observer.get()
    if observer is not None:
        observer(event, value)


# Separate from the raw trusted evaluation observer above. Only fixed labels and
# validated numbers enter development logs; never copy arbitrary metadata/content.
_development_turn: ContextVar[dict | None] = ContextVar('development_turn', default=None)
_development_call: ContextVar[dict | None] = ContextVar('development_call', default=None)
_STAGES = frozenset({
    'preflight', 'preparation', 'context_selection', 'retrieval', 'evidence_validation',
    'packing', 'verification', 'response_validation',
})
_FAILURE_CODES = frozenset({
    'provider_rate_limited', 'generation_rate_limited', 'generation_session_exhausted',
    'generation_timeout', 'generation_incomplete', 'generation_refused',
    'generation_authentication_failed', 'generation_permission_denied',
    'generation_request_rejected', 'generation_unavailable', 'generation_failed',
    'invalid_generation_response', 'invalid_generation_input', 'invalid_generation_request',
    'invalid_generation_endpoint', 'generation_input_budget_exceeded', 'generation_budget_drift',
    'generation_usage_budget_exceeded', 'external_transmission_not_approved',
    'unsafe_generation_logging_configuration', 'invalid_citation',
    'invalid_answer', 'unsafe_generation_output', 'outbound_sensitive_data',
    'outbound_suspicious_content', 'source_transmission_not_authorized',
    'dependencies_unavailable', 'invalid_evidence_provenance', 'invalid_prompt_evidence',
    'embedding_token_limit', 'retrieval_failed', 'invalid_transmission_policy', 'internal_error',
})
_TOKEN_FIELDS = ('prompt_tokens', 'completion_tokens', 'total_tokens', 'reasoning_tokens', 'cached_tokens')
PROVIDER_ERROR_CATEGORIES = frozenset({'json_validate_failed', 'tool_use_failed', 'context_length_exceeded'})
MAX_DEVELOPMENT_RECORD_BYTES = 4096
_development_record_socket = None


def elapsed_ms(started):
    return round((time.monotonic() - started) * 1000, 3)


@contextmanager
def relay_development_records(sender):
    """Install the local launcher's nonblocking socket for both API threads."""
    global _development_record_socket
    previous = _development_record_socket
    _development_record_socket = sender
    try:
        yield
    finally:
        _development_record_socket = previous


def emit_development_record(event, fields):
    try:
        logger = logging.getLogger('uvicorn.error')
        log_enabled = logger.isEnabledFor(logging.INFO)
        sender = _development_record_socket
        if not log_enabled and sender is None:
            return
        record = json.dumps({'event': event, **fields}, separators=(',', ':'))
        if sender is not None and event in ('development_request', 'development_inference'):
            data = record.encode()
            if len(data) <= MAX_DEVELOPMENT_RECORD_BYTES:
                try:
                    sender.send(data)
                except OSError:
                    pass  # A full or closed collector cannot delay or fail the request.
        if log_enabled:
            logger.info('%s %s', event, record)
    except Exception:
        pass  # Diagnostics must not change the answer/security outcome.


def _failure_code(value):
    return value if isinstance(value, str) and value in _FAILURE_CODES else 'generation_failed'


def _turn_failure(value):
    turn = _development_turn.get()
    if turn is not None:
        turn['failure_reason'] = _failure_code(value)


@contextmanager
def development_stage(name):
    turn = _development_turn.get()
    if turn is None or name not in _STAGES:
        yield None
        return
    started = time.monotonic()
    stage = {'start_ms': round((started - turn['started']) * 1000, 3)}
    turn['stages'][name] = stage
    try:
        yield stage
    except BaseException:
        # A specific nested stage takes precedence over its enclosing stage.
        if turn['failure_stage'] is None:
            turn['failure_stage'] = name
        raise
    finally:
        stage['duration_ms'] = elapsed_ms(started)


@contextmanager
def development_diagnostics(request_id: UUID | None = None):
    """One content-free local API worker record, also on failure; no persistence.

    Use Uvicorn's existing terminal logger. This scope grants no provider/source
    permission and never installs the raw evaluation observer.
    """
    started = time.monotonic()
    turn = {'calls': [], 'stages': {}, 'failure_reason': None, 'failure_stage': None, 'started': started}
    token = _development_turn.set(turn)
    try:
        with citation_diagnostics() as verification:
            try:
                yield
            except BaseException as error:
                if turn['failure_reason'] is None:
                    _turn_failure(getattr(error, 'code', None) or str(error))
                raise
            finally:
                calls = turn['calls']
                failed = next((call for call in reversed(calls) if call['failure_reason']), None)
                usage = {key: sum(c['usage'][key] for c in calls)
                         if calls and all(c['usage'][key] is not None for c in calls) else None
                         for key in _TOKEN_FIELDS}
                record = {'request_id': request_id.hex if type(request_id) is UUID else None,
                    'outcome': 'failed' if turn['failure_reason'] else 'completed',
                    'stages': turn['stages'], 'calls': calls, 'usage': usage, 'failed_call': failed['index'] if failed else None,
                    'last_call': len(calls) or None,
                    'failure_location': ('model_call' if failed else 'application_validation')
                        if turn['failure_reason'] else None,
                    'failure_reason': turn['failure_reason'], 'failure_stage': turn['failure_stage'],
                    **verification, 'worker_ms': elapsed_ms(started)}
                emit_development_record('development_inference', record)
    finally:
        _development_turn.reset(token)


def diagnose_model_call(function):
    """Capture stages without changing provider signatures, calls, retries or policy."""
    @wraps(function)
    async def wrapped(*args, **kwargs):
        turn = _development_turn.get()
        if turn is None:
            return await function(*args, **kwargs)
        call = {'index': len(turn['calls']) + 1, 'purpose': 'rag_generation', 'dispatched': False, 'dispatch_ms': None,
                'provider_status': None, 'provider_error_category': None,
                'finish_reason': None, 'rate_limits': {}, 'usage': dict.fromkeys(_TOKEN_FIELDS),
                'failure_reason': None, 'estimated_input_tokens': None, 'requested_completion_tokens': None}
        turn['calls'].append(call)
        token = _development_call.set(call)
        started = time.monotonic()
        try:
            return await function(*args, **kwargs)
        except BaseException as error:
            call['failure_reason'] = _failure_code(str(error))
            _turn_failure(call['failure_reason'])
            turn['failure_stage'] = 'provider'
            raise
        finally:
            call['duration_ms'] = elapsed_ms(started)
            _development_call.reset(token)
    return wrapped


def _call_dispatched(budget):
    call = _development_call.get()
    if call is not None:
        call['dispatched'] = True
        call['dispatch_ms'] = elapsed_ms(_development_turn.get()['started'])
        call['estimated_input_tokens'] = budget['reserved_input_tokens']
        call['requested_completion_tokens'] = budget['reserved_completion_tokens']


def _provider_bad_request(code):
    """Only fixed categories enter diagnostics; no provider message/body is retained."""
    call = _development_call.get()
    if call is not None:
        call['provider_error_category'] = (code if type(code) is str and code in PROVIDER_ERROR_CATEGORIES
                                           else 'unclassified_bad_request')


def _provider_response(status, headers):
    call = _development_call.get()
    if call is None:
        return
    from .local_policy import _delay, _remaining

    call['provider_status'] = status if type(status) is int and 100 <= status <= 599 else None
    for name in ('retry-after', 'x-ratelimit-limit-requests', 'x-ratelimit-remaining-requests',
                 'x-ratelimit-reset-requests', 'x-ratelimit-limit-tokens',
                 'x-ratelimit-remaining-tokens', 'x-ratelimit-reset-tokens'):
        if name in headers:
            try:
                value = (_delay(headers[name]) if name == 'retry-after' or '-reset-' in name
                         else _remaining(headers[name]))
            except (ValueError, OverflowError, TypeError):
                value = None
            call['rate_limits'][name] = value


def _call_usage(usage, *, finish_reason=None):
    call = _development_call.get()
    if call is not None:
        call['finish_reason'] = finish_reason if finish_reason in ('stop', 'length', 'content_filter', 'tool_calls', 'function_call') else None
        call['usage'] = {key: value if type(value := usage.get(key)) is int and 0 <= value <= 131072 else None
                         for key in _TOKEN_FIELDS}
