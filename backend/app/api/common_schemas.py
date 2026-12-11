"""Validation models shared by serving and the Live operations publisher."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, hide_input_in_errors=True)


Count = Annotated[int, Field(ge=0, le=131072)]


class Usage(StrictModel):
    prompt_tokens: Count | None
    completion_tokens: Count | None
    total_tokens: Count | None
    reasoning_tokens: Count | None
    cached_tokens: Count | None


class ErrorDetail(StrictModel):
    code: Literal[
        "invalid_request", "request_body_too_large", "unsupported_media_type", "request_timeout",
        "service_busy", "dependencies_unavailable", "generation_not_enabled", "question_rejected",
        "question_too_long", "invalid_answer", "generation_timeout", "generation_failed", "generation_incomplete",
        "internal_error", "not_found", "method_not_allowed", "local_access_only",
        "provider_rate_limited",
        "context_budget_exceeded", "source_not_authorized",
    ]
