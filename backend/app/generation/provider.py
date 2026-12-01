"""Single-call ChatGroq integration; private local inference requires startup opt-in."""

import asyncio
import json
import logging
import os
from pathlib import Path
import time
from typing import Literal

from dotenv import dotenv_values
import groq
import httpx
from langchain_core.globals import get_debug, get_verbose
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.utils.function_calling import convert_to_json_schema
from langchain_groq import ChatGroq
from langsmith import tracing_context
from pydantic import BaseModel, ConfigDict, Field, PrivateAttr, SecretStr, field_validator, model_validator

from .diagnostics import diagnose_model_call

BACKEND_ENV = Path(__file__).resolve().parents[2] / ".env"
GROQ_BASE_URL = "https://api.groq.com"
CHAT_COMPLETIONS_URL = GROQ_BASE_URL + "/openai/v1/chat/completions"
CONNECT_TIMEOUT_SECONDS = 5.0
REQUEST_DEADLINE_SECONDS = 45.0
MAX_RESPONSE_BYTES = 65536


class GenerationError(Exception):
    """A fixed public code; never includes input, credentials or provider details."""


class GroqSettings(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, hide_input_in_errors=True)

    api_key: SecretStr | None = Field(default=None, repr=False, exclude=True)
    model: str = Field(default="openai/gpt-oss-120b",
                       pattern=r"^[A-Za-z0-9][A-Za-z0-9._/-]{0,127}$")
    local_live_inference_enabled: bool = Field(default=False, strict=True)
    max_completion_tokens: int = Field(default=2048, strict=True, ge=1, le=2048)

    @field_validator("api_key")
    @classmethod
    def validate_key(cls, value: SecretStr | None) -> SecretStr | None:
        if value is None:
            return None
        key = value.get_secret_value()
        if not key or len(key) > 512 or any(ord(c) < 33 or ord(c) > 126 for c in key):
            raise ValueError("invalid_api_key")
        return value

    @model_validator(mode="after")
    def require_live_key(self):
        if self.local_live_inference_enabled and self.api_key is None:
            raise ValueError("missing_groq_api_key")
        return self


def load_settings(env_file: Path = BACKEND_ENV) -> GroqSettings:
    """Read only named backend settings without modifying the process environment."""
    try:
        values = dotenv_values(env_file, interpolate=False)

        def setting(name: str, default: str = "") -> str:
            # An explicitly empty process value must not fall back to a file secret.
            return os.environ.get(name, values.get(name, default))

        key = setting("GROQ_API_KEY")
        enabled = setting("LOCAL_LIVE_INFERENCE_ENABLED", "false")
        if enabled not in {"true", "false"}:
            raise GenerationError("invalid_groq_configuration")
        if enabled == "true" and not key:
            raise GenerationError("missing_groq_api_key")
        model = setting("GROQ_MODEL", "openai/gpt-oss-120b")
        if enabled == "true" and model != "openai/gpt-oss-120b":
            raise GenerationError("invalid_groq_configuration")
        return GroqSettings(api_key=SecretStr(key) if key else None, model=model,
                            local_live_inference_enabled=enabled == "true",
                            max_completion_tokens=int(setting("GROQ_MAX_COMPLETION_TOKENS", "2048")))
    except GenerationError:
        raise
    except Exception:
        raise GenerationError("invalid_groq_configuration") from None


class Citation(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    passage_id: str = Field(description="Select an application-supplied passage ID supporting the whole claim.")


class Claim(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    text: str = Field(description=(
        "Evidence-supported claim applicable to confirmed user constraints. "
        "Tests need setup, action and observable outcome; necessary checks do not prove sufficient authorization."
    ))
    citations: list[Citation]


ClarificationCode = Literal["architecture", "capabilities", "data", "access", "reference"]
CLARIFICATION_QUESTIONS = {
    "architecture": "What kind of AI application are you building: RAG, an agent, or a chatbot?",
    "capabilities": "Which tools or actions can it use, and which actions are forbidden?",
    "data": "What categories of data will it handle? Describe categories only, without sensitive values.",
    "access": "Who can access it, and which resources should each user be allowed to use?",
    "reference": "Which earlier control or boundary does your follow-up refer to?",
}


class GenerationResponse(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    status: Literal["answered", "partial", "insufficient_evidence", "needs_context"] = Field(description=(
        "answered: fully supported deliverable. partial: supported claims but missing evidence. "
        "insufficient_evidence: no supported claims. needs_context: a necessary USER fact is missing, "
        "not missing framework evidence or proof of compliance."
    ))
    claims: list[Claim] = Field(description=(
        "Nonempty for answered/partial; empty for insufficient_evidence; optional for needs_context."
    ))
    gaps: list[str] = Field(description=(
        "Nonempty missing-evidence descriptions for partial/insufficient_evidence; [] for answered/needs_context."
    ))
    clarifications: list[ClarificationCode] = Field(default_factory=list, max_length=3, description=(
        "1-3 unique codes for needs_context; [] for every other status."
    ))
    _metrics: dict = PrivateAttr(default_factory=dict)

    @property
    def metrics(self) -> dict:
        from copy import deepcopy

        return deepcopy(self._metrics)


# Application-authored text only. Router output selects a code, never display prose.
CONVERSATION_REPLIES = {
    "greeting": "Hello. What would you like to discuss?",
    "acknowledgement": "Understood. What would you like to examine next?",
    "capabilities": "I can discuss AI application security using authorized documents and suggest supported tests. I cannot inspect your code, execute tests or change settings.",
    "scope": "I can help with AI application security questions.",
    "unknown": "I do not have access to that information.",
    "reference": CLARIFICATION_QUESTIONS["reference"],
}


class RouteDecision(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, hide_input_in_errors=True)
    reply: Literal["", "greeting", "acknowledgement", "capabilities", "scope", "unknown", "reference"] = Field(
        description="Application response code only; empty for any substantive security request.")
    query: str = Field(max_length=512)
    _metrics: dict = PrivateAttr(default_factory=dict)

    @property
    def metrics(self) -> dict:
        from copy import deepcopy
        return deepcopy(self._metrics)


def request_content(messages, settings: GroqSettings, response_model=GenerationResponse) -> bytes:
    """Offline serialization for the pinned SDK; dispatch verifies budget equality.

    No client, credentials, transport, tokenizer acquisition or provider call.
    Tests compare this plan against actual SDK bytes/parameters. Drift fails closed.
    """
    if response_model not in (GenerationResponse, RouteDecision):
        raise GenerationError("invalid_generation_input")
    schema = convert_to_json_schema(response_model, strict=True)
    payload = {"messages": [{"role": "system" if type(m) is SystemMessage else "user", "content": m.content}
                             for m in messages],
               "model": settings.model, "max_tokens": settings.max_completion_tokens, "n": 1,
               "reasoning_effort": "low", "reasoning_format": None, "service_tier": "on_demand",
               "stop": None, "stream": False, "temperature": 1e-8,
               "response_format": {"type": "json_schema", "json_schema": {
                   "name": schema.get("title", ""), "schema": schema, "strict": True}}}
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode()


def _transports(mock_transport, settings: GroqSettings, live_session=None):
    """Only explicit backend settings plus a local session permit live wiring."""
    from .local_policy import LiveSession

    mocked = type(mock_transport) is httpx.MockTransport
    if not mocked and (mock_transport is not None or settings.local_live_inference_enabled is not True
            or settings.model != "openai/gpt-oss-120b" or type(live_session) is not LiveSession):
        raise GenerationError("external_transmission_not_approved")
    if settings.api_key is None:
        raise GenerationError("missing_groq_api_key")
    GroqSettings.validate_key(settings.api_key)
    if mocked:
        return mock_transport, mock_transport
    return httpx.HTTPTransport(retries=0), httpx.AsyncHTTPTransport(retries=0)


def _safe_usage(value) -> dict:
    """Whitelist provider-reported counts; absent means unknown, never inferred zero."""
    fields = {"prompt_tokens": None, "completion_tokens": None, "total_tokens": None,
              "reasoning_tokens": None, "cached_tokens": None}
    if value is None:
        return fields
    try:
        if not isinstance(value, dict):
            raise ValueError()
        for name in ("prompt_tokens", "completion_tokens", "total_tokens"):
            fields[name] = value.get(name)
        for container, name in (("completion_tokens_details", "reasoning_tokens"),
                                ("prompt_tokens_details", "cached_tokens")):
            details = value.get(container)
            if details is not None:
                if not isinstance(details, dict):
                    raise ValueError()
                fields[name] = details.get(name)
        if any(v is not None and (type(v) is not int or not 0 <= v <= 131072) for v in fields.values()):
            raise ValueError()
        prompt, completion, total = (fields[n] for n in ("prompt_tokens", "completion_tokens", "total_tokens"))
        if (all(v is not None for v in (prompt, completion, total)) and total != prompt + completion
                or fields["reasoning_tokens"] is not None and completion is not None
                and fields["reasoning_tokens"] > completion
                or fields["cached_tokens"] is not None and prompt is not None and fields["cached_tokens"] > prompt):
            raise ValueError()
        return fields
    except Exception:
        raise GenerationError("invalid_generation_response") from None


@diagnose_model_call
async def generate_structured(
    messages: list[SystemMessage | HumanMessage], settings: GroqSettings, *,
    mock_transport: httpx.MockTransport | None = None,
    live_session=None,
    response_model=GenerationResponse,
    turn=None,
) -> GenerationResponse | RouteDecision:
    """Use one structured SDK call, default-off or explicitly opted-in private local.

    The test seam is trusted Python code, never a request option. Real sources
    require the validated RAG path, exact source permission and startup opt-in.
    This function does not retrieve evidence, build prompts or verify citations.
    """
    from .diagnostics import _observe, _call_dispatched, _provider_response, _call_usage

    # LangChain installs console callbacks independently of tracing/callbacks=[].
    # Reject unsafe global settings before constructing clients or the chain;
    # never change process-wide LangChain settings on the caller's behalf.
    if get_debug() or get_verbose():
        raise GenerationError("unsafe_generation_logging_configuration")
    if (not isinstance(messages, list) or not 1 <= len(messages) <= 8
            or any(type(m) not in (SystemMessage, HumanMessage)
                   or not isinstance(m.content, str) or not m.content.strip()
                   or len(m.content) > 65536 for m in messages)):
        raise GenerationError("invalid_generation_input")
    _observe("request", messages)

    if response_model not in (GenerationResponse, RouteDecision):
        raise GenerationError("invalid_generation_input")
    planned = None
    if turn is not None:
        from .budget import request_budget
        planned = request_budget(request_content(messages, settings, response_model), settings, interactive=True)
        turn.check(planned)

    budget, usage = {}, {}

    async def check_request(request: httpx.Request) -> None:
        from .budget import request_budget

        if str(request.url) != CHAT_COMPLETIONS_URL:
            raise GenerationError("invalid_generation_endpoint")
        budget.update(request_budget(request.content, settings, interactive=turn is not None))
        if planned is not None and budget != planned:
            raise GenerationError("generation_budget_drift")
        if turn is not None:
            turn.check(budget)
        if live_session is not None:
            # After all RAG and actual serialized-budget checks, before HTTP dispatch.
            live_session.admit()
        if turn is not None:
            turn.charge(budget)
        _call_dispatched(budget)

    async def check_response(response: httpx.Response) -> None:
        _provider_response(response.status_code, response.headers)
        if live_session is not None:
            live_session.observe(response.headers, rate_limited=response.status_code == 429)
        # ChatGroq 1.2.1 does not retain the provider's refusal field in AIMessage.
        # Check it before conversion; a refusal must never be returned as an answer.
        if response.is_success:
            await response.aread()
            if len(response.content) > MAX_RESPONSE_BYTES:
                raise GenerationError("invalid_generation_response")
            try:
                payload = response.json()
            except ValueError:
                raise GenerationError("invalid_generation_response") from None
            if (not isinstance(payload, dict) or not isinstance(payload.get("choices"), list)
                    or len(payload["choices"]) != 1):
                raise GenerationError("invalid_generation_response")
            choice = payload["choices"][0]
            if (not isinstance(choice, dict) or not isinstance(choice.get("message"), dict)
                    or choice["message"].get("role") != "assistant"):
                raise GenerationError("invalid_generation_response")
            usage.update(_safe_usage(payload.get("usage")))
            _call_usage(usage, finish_reason=choice.get("finish_reason"))
            _observe("response", choice["message"])
            if choice["message"].get("refusal"):
                raise GenerationError("generation_refused")
            if (usage["completion_tokens"] is not None
                    and usage["completion_tokens"] > settings.max_completion_tokens
                    or turn is None and (usage["prompt_tokens"] is not None
                    and usage["prompt_tokens"] > budget["reserved_input_tokens"]
                    or usage["total_tokens"] is not None and usage["total_tokens"] > budget["reserved_total_tokens"])):
                raise GenerationError("generation_usage_budget_exceeded")

    try:
        sync_transport, async_transport = _transports(mock_transport, settings, live_session)
        # The SDK logs complete request bodies and exception details at DEBUG.
        # Disable that logger even if GROQ_LOG or root logging enables DEBUG.
        logging.getLogger("groq._base_client").disabled = True
        # Scoped tracing suppression also overrides inherited LangSmith settings.
        # Explicit clients ignore proxy settings, forbid redirects and close on exit.
        with tracing_context(enabled=False):
            timeout = httpx.Timeout(REQUEST_DEADLINE_SECONDS, connect=CONNECT_TIMEOUT_SECONDS)
            with httpx.Client(transport=sync_transport, trust_env=False, follow_redirects=False,
                              timeout=timeout) as sync_client:
                async with httpx.AsyncClient(
                    transport=async_transport, trust_env=False, follow_redirects=False,
                    timeout=timeout, event_hooks={"request": [check_request], "response": [check_response]},
                ) as async_client:
                    async with asyncio.timeout(REQUEST_DEADLINE_SECONDS):
                        model = ChatGroq(
                            model=settings.model, api_key=settings.api_key, base_url=GROQ_BASE_URL,
                            groq_proxy="", temperature=0, reasoning_effort="low",
                            max_tokens=settings.max_completion_tokens, timeout=timeout,
                            max_retries=0, streaming=False, n=1, cache=False, verbose=False,
                            http_client=sync_client, http_async_client=async_client,
                        )
                        chain = model.with_structured_output(
                            response_model, method="json_schema", strict=True, include_raw=True,
                        )
                        started = time.monotonic()
                        result = await chain.ainvoke(messages, config={"callbacks": []})
                        elapsed_ms = round((time.monotonic() - started) * 1000, 3)
                        raw = result["raw"]
                        if raw.additional_kwargs.get("refusal"):
                            raise GenerationError("generation_refused")
                        if raw.response_metadata.get("finish_reason") != "stop":
                            raise GenerationError("generation_incomplete")
                        if result["parsing_error"] is not None or not isinstance(
                            result["parsed"], response_model
                        ):
                            raise GenerationError("invalid_generation_response")
                        result["parsed"]._metrics = {"usage": usage, "budget": budget, "provider_ms": elapsed_ms}
                        if turn is not None:
                            turn.record(result["parsed"].metrics)
                        return result["parsed"]
    except GenerationError:
        raise
    except (TimeoutError, groq.APITimeoutError):
        raise GenerationError("generation_timeout") from None
    except groq.AuthenticationError:
        raise GenerationError("generation_authentication_failed") from None
    except groq.RateLimitError:
        raise GenerationError("provider_rate_limited") from None
    except groq.PermissionDeniedError:
        raise GenerationError("generation_permission_denied") from None
    except groq.BadRequestError:
        raise GenerationError("generation_request_rejected") from None
    except groq.APIConnectionError as error:
        # SDK wraps failures raised by our HTTP hooks; preserve fixed public codes.
        if isinstance(error.__cause__, GenerationError):
            raise GenerationError(str(error.__cause__)) from None
        raise GenerationError("generation_unavailable") from None
    except groq.APIStatusError:
        raise GenerationError("generation_unavailable") from None
    except Exception:
        raise GenerationError("generation_failed") from None
