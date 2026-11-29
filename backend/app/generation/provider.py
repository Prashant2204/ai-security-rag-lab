"""Single-call ChatGroq integration; private local inference requires startup opt-in."""

import asyncio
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
from langchain_groq import ChatGroq
from langsmith import tracing_context
from pydantic import BaseModel, ConfigDict, Field, PrivateAttr, SecretStr, field_validator

BACKEND_ENV = Path(__file__).resolve().parents[2] / ".env"
GROQ_BASE_URL = "https://api.groq.com"
CHAT_COMPLETIONS_URL = GROQ_BASE_URL + "/openai/v1/chat/completions"
CONNECT_TIMEOUT_SECONDS = 5.0
REQUEST_DEADLINE_SECONDS = 45.0
MAX_RESPONSE_BYTES = 65536
# Default only, never a mutable runtime switch. Explicit settings + local session
# are both required; HTTP requests cannot supply either.
LIVE_INFERENCE_ENABLED = False


class GenerationError(Exception):
    """A fixed public code; never includes input, credentials or provider details."""


class GroqSettings(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, hide_input_in_errors=True)

    api_key: SecretStr = Field(repr=False, exclude=True)
    model: str = Field(default="openai/gpt-oss-120b",
                       pattern=r"^[A-Za-z0-9][A-Za-z0-9._/-]{0,127}$")
    local_live_inference_enabled: bool = Field(default=LIVE_INFERENCE_ENABLED, strict=True)
    max_completion_tokens: int = Field(default=2048, strict=True, ge=1, le=2048)

    @field_validator("api_key")
    @classmethod
    def validate_key(cls, value: SecretStr) -> SecretStr:
        key = value.get_secret_value()
        if not key or len(key) > 512 or any(ord(c) < 33 or ord(c) > 126 for c in key):
            raise ValueError("invalid_api_key")
        return value


def load_settings(env_file: Path = BACKEND_ENV) -> GroqSettings:
    """Read only named backend settings without modifying the process environment."""
    try:
        values = dotenv_values(env_file, interpolate=False)

        def setting(name: str, default: str = "") -> str:
            # An explicitly empty process value must not fall back to a file secret.
            return os.environ.get(name, values.get(name, default))

        key = setting("GROQ_API_KEY")
        if not key:
            raise GenerationError("missing_groq_api_key")
        enabled = setting("LOCAL_LIVE_INFERENCE_ENABLED", "false")
        if enabled not in {"true", "false"}:
            raise GenerationError("invalid_groq_configuration")
        model = setting("GROQ_MODEL", "openai/gpt-oss-120b")
        if enabled == "true" and model != "openai/gpt-oss-120b":
            raise GenerationError("invalid_groq_configuration")
        return GroqSettings(api_key=SecretStr(key), model=model,
                            local_live_inference_enabled=enabled == "true",
                            max_completion_tokens=int(setting("GROQ_MAX_COMPLETION_TOKENS", "2048")))
    except GenerationError:
        raise
    except Exception:
        raise GenerationError("invalid_groq_configuration") from None


class Citation(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    passage_id: str = Field(description=(
        "Select an application-supplied passage ID such as E1.P1 that supports the whole claim. "
        "Only id fields of supplied evidence passages are valid. Do not return quotations, URLs or offsets."
    ))


class Claim(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    text: str
    citations: list[Citation]


class GenerationResponse(BaseModel):
    """Structured claims select passage IDs; numeric metadata stays private."""

    model_config = ConfigDict(extra="forbid", strict=True)

    status: Literal["answered", "partial", "insufficient_evidence"]
    claims: list[Claim]
    gaps: list[str]
    _metrics: dict = PrivateAttr(default_factory=dict)

    @property
    def metrics(self) -> dict:
        from copy import deepcopy

        return deepcopy(self._metrics)


def _transports(mock_transport, settings: GroqSettings, live_session=None):
    """Only explicit backend settings plus a local session permit live wiring."""
    if type(mock_transport) is httpx.MockTransport:
        return mock_transport, mock_transport
    from .local_policy import LiveSession

    if (mock_transport is not None or settings.local_live_inference_enabled is not True
            or settings.model != "openai/gpt-oss-120b" or type(live_session) is not LiveSession):
        raise GenerationError("external_transmission_not_approved")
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


async def generate_structured(
    messages: list[SystemMessage | HumanMessage], settings: GroqSettings, *,
    mock_transport: httpx.MockTransport | None = None,
    case4_observation: dict | None = None,
    live_session=None,
) -> GenerationResponse:
    """Use one structured SDK call, default-off or explicitly opted-in private local.

    The test seam is trusted Python code, never a request option. Real sources
    require the validated RAG path, exact source permission and startup opt-in.
    This function does not retrieve evidence, build prompts or verify citations.
    """
    from .evaluation import initialize_provider_observation, observe_message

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
    initialize_provider_observation(messages, case4_observation)

    budget, usage = {}, {}

    async def check_request(request: httpx.Request) -> None:
        from .budget import request_budget

        if str(request.url) != CHAT_COMPLETIONS_URL:
            raise GenerationError("invalid_generation_endpoint")
        budget.update(request_budget(request.content, settings))
        if live_session is not None:
            # After all RAG and actual serialized-budget checks, before HTTP dispatch.
            live_session.admit()

    async def check_response(response: httpx.Response) -> None:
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
            observe_message(choice["message"], case4_observation)
            if choice["message"].get("refusal"):
                raise GenerationError("generation_refused")
            usage.update(_safe_usage(payload.get("usage")))
            if (usage["prompt_tokens"] is not None and usage["prompt_tokens"] > budget["reserved_input_tokens"]
                    or usage["completion_tokens"] is not None
                    and usage["completion_tokens"] > settings.max_completion_tokens
                    or usage["total_tokens"] is not None and usage["total_tokens"] > budget["reserved_total_tokens"]):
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
                            GenerationResponse, method="json_schema", strict=True, include_raw=True,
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
                            result["parsed"], GenerationResponse
                        ):
                            raise GenerationError("invalid_generation_response")
                        result["parsed"]._metrics = {"usage": usage, "budget": budget, "provider_ms": elapsed_ms}
                        if case4_observation is not None:
                            case4_observation["outcome"] = "response_parsed"
                        return result["parsed"]
    except GenerationError:
        raise
    except (TimeoutError, groq.APITimeoutError):
        raise GenerationError("generation_timeout") from None
    except groq.AuthenticationError:
        raise GenerationError("generation_authentication_failed") from None
    except groq.RateLimitError:
        raise GenerationError("generation_rate_limited") from None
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
    finally:
        if case4_observation is not None and case4_observation["outcome"] == "generation_started":
            case4_observation["outcome"] = "generation_failed"
