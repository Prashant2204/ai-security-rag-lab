"""Rehearse the Analyst's bounded structured Groq request with a mock only."""

import asyncio
import json
import logging

from groq import APIError, APITimeoutError, AsyncGroq, RateLimitError
import httpx
from pydantic import Field

from app.generation.budget import request_budget
from app.generation.provider import (
    CHAT_COMPLETIONS_URL, GROQ_BASE_URL, GenerationError, GroqSettings, _safe_usage,
)

from .analyst import AnalystAnswer, Comparison, PreparedAnalysis
from .schemas import StrictModel

MAX_RESERVED_TOKENS = 4000
MAX_REPLY_BYTES = 16 * 1024
EXPLANATION_DEADLINE_SECONDS = 12
SETTINGS = GroqSettings(max_completion_tokens=512)
SYSTEM_PROMPT = (
    "Prioritize two or three investigation checks that best answer the intent for this one capture. "
    "Order them as a practical investigation. Prefer checks supported by distinct observations where useful. "
    "Consider sample coverage, different measurement populations, and whether an observed control already blocked a request. "
    "Cohort labels indicate capture provenance. Counts do not establish causes or production behavior. "
    "Choose only supplied check IDs. Choose a measured comparison that helps explain your priorities, or null."
)
COMPARISONS = (("http_p95", "http_p50"), ("provider_p95", "retrieval_p95"),
               ("retrieval_p95", "packing_p95"), ("preflight_cooldown", "admission_cooldown"),
               ("privacy_blocks", "citation_rejections"))


class RankedChecks(StrictModel):
    checks: list[str] = Field(min_length=2, max_length=3)
    comparison: str | None


def _comparisons(prepared: PreparedAnalysis, used: set[str]) -> dict[str, Comparison]:
    facts = {fact.key: fact for fact in prepared.answer.facts}
    pairs = {}
    for first, second in COMPARISONS:
        if first not in used or second not in used:
            continue
        left, right = facts[first], facts[second]
        if (left.value is not None and right.value is not None and left.samples == right.samples
                and abs(left.value - right.value) >= 0.01):
            relation = "higher" if left.value > right.value else "lower"
            pairs[f"{first}:{second}"] = Comparison(first=first, second=second, relation=relation)
    return pairs


def explanation_request(prepared: PreparedAnalysis) -> dict:
    """Only application-authored categories, approved check choices and numeric facts."""
    used = {key for step in prepared.checks.values() for key in step.evidence}
    facts = {fact.key: {"value": fact.value, "unit": fact.unit, "n": fact.samples}
             for fact in prepared.answer.facts if fact.key in used}
    selection = {
        "intent": prepared.intent,
        "cohort": prepared.answer.cohort,
        "facts": facts,
        "comparisons": list(_comparisons(prepared, used)),
        "checks": {key: {"action": step.action, "evidence": step.evidence}
                   for key, step in prepared.checks.items()},
    }
    return {
        "model": SETTINGS.model, "max_tokens": SETTINGS.max_completion_tokens,
        "reasoning_effort": "low", "temperature": 0, "stream": False,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": json.dumps(selection, separators=(",", ":"), allow_nan=False)},
        ],
        "response_format": {"type": "json_schema", "json_schema": {
            "name": "investigation_checks", "strict": True,
            "schema": {"type": "object", "additionalProperties": False, "required": ["checks", "comparison"],
                       "properties": {
                           "checks": {"type": "array", "items": {"type": "string", "enum": list(prepared.checks)}},
                           "comparison": {"type": ["string", "null"], "enum": [*selection["comparisons"], None]},
                       }},
        }},
    }


def explanation_budget(body: bytes) -> dict:
    reserved = request_budget(body, SETTINGS)
    if reserved["reserved_total_tokens"] > MAX_RESERVED_TOKENS:
        raise GenerationError("generation_input_budget_exceeded")
    return reserved


def apply_explanation(prepared: PreparedAnalysis, content: str) -> AnalystAnswer:
    """Bind the proposed order and comparison to this exact set of eligible facts."""
    ranked = RankedChecks.model_validate_json(content)
    used = {key for step in prepared.checks.values() for key in step.evidence}
    comparisons = _comparisons(prepared, used)
    if (len(set(ranked.checks)) != len(ranked.checks) or not prepared.checks.keys() >= set(ranked.checks)
            or ranked.comparison is not None and ranked.comparison not in comparisons):
        raise ValueError("invalid_explanation_checks")
    return prepared.answer.model_copy(update={
        "steps": tuple(prepared.checks[key] for key in ranked.checks),
        "comparison": comparisons.get(ranked.comparison) if ranked.comparison else None,
    })


async def explain_with_mock(prepared: PreparedAnalysis, transport: httpx.MockTransport) -> AnalystAnswer:
    """One SDK dispatch behind an exact MockTransport gate, with a safe fallback."""
    if type(transport) is not httpx.MockTransport:
        raise ValueError("analyst_mock_transport_required")
    wire = explanation_request(prepared)
    reserved = None
    usage = None
    failure = None

    async def check_request(request: httpx.Request) -> None:
        nonlocal reserved, failure
        if (reserved is not None or request.method != "POST" or str(request.url) != CHAT_COMPLETIONS_URL
                or json.loads(request.content) != wire):
            raise ValueError("invalid_explanation_request")
        try:
            reserved = explanation_budget(request.content)
        except GenerationError:
            failure = "budget_exceeded"
            raise

    async def check_response(response: httpx.Response) -> None:
        nonlocal failure, usage
        if len(await response.aread()) > MAX_REPLY_BYTES:
            failure = "invalid_explanation"
            raise ValueError("invalid_explanation_response")
        if response.is_success:
            try:
                body = response.json()
                choices = body["choices"]
                if not isinstance(choices, list) or len(choices) != 1:
                    raise ValueError("invalid_explanation_response")
                message = choices[0]["message"]
                if message["role"] != "assistant" or not isinstance(message.get("content"), str):
                    raise ValueError("invalid_explanation_response")
                usage = _safe_usage(body.get("usage"))
            except (KeyError, TypeError, AttributeError, ValueError, GenerationError):
                failure = "invalid_explanation"
                raise ValueError("invalid_explanation_response") from None

    logging.getLogger("groq._base_client").disabled = True
    try:
        async with asyncio.timeout(EXPLANATION_DEADLINE_SECONDS):
            async with httpx.AsyncClient(
                transport=transport, trust_env=False, follow_redirects=False,
                timeout=EXPLANATION_DEADLINE_SECONDS,
                event_hooks={"request": [check_request], "response": [check_response]},
            ) as http:
                async with AsyncGroq(api_key="mock-analyst-credential", base_url=GROQ_BASE_URL,
                                     http_client=http, max_retries=0,
                                     timeout=EXPLANATION_DEADLINE_SECONDS) as client:
                    reply = await client.chat.completions.create(**wire)
        if reserved is None or usage is None or len(reply.choices) != 1:
            raise ValueError("invalid_explanation_response")
        if any(usage[key] is not None and usage[key] > reserved[cap] for key, cap in (
            ("prompt_tokens", "reserved_input_tokens"), ("completion_tokens", "reserved_completion_tokens"),
            ("total_tokens", "reserved_total_tokens"),
        )):
            failure = "budget_exceeded"
            raise ValueError("invalid_explanation_budget")
        choice = reply.choices[0]
        message = choice.message
        if (choice.finish_reason != "stop" or message.role != "assistant" or not message.content
                or message.tool_calls is not None or message.function_call is not None
                or getattr(message, "refusal", None)):
            raise ValueError("invalid_explanation_response")
        return apply_explanation(prepared, message.content).model_copy(update={"mode": "mock_ai"})
    except (TimeoutError, APITimeoutError):
        failure = "provider_timeout"
    except RateLimitError:
        failure = "provider_rate_limited"
    except APIError:
        failure = failure or "provider_failed"
    except (ValueError, GenerationError):
        failure = failure or "invalid_explanation"
    return prepared.answer.model_copy(update={"mode": "fallback", "fallback_reason": failure})
