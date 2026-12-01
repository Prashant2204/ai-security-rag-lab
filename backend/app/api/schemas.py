"""Strict public schemas; secrets, raw errors and rejected model content have no fields."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.generation.prompts import ConversationTurn
from app.generation.provider import ClarificationCode


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, hide_input_in_errors=True)


class HealthResponse(StrictModel):
    status: Literal["ok"] = "ok"


class ReadyResponse(StrictModel):
    status: Literal["ready"] = "ready"
    generation_enabled: bool = False


class QuestionRequest(StrictModel):
    question: str = Field(min_length=1, max_length=8192)
    history: list[ConversationTurn] = Field(default_factory=list, max_length=20)

    @field_validator("history")
    @classmethod
    def bounded_history(cls, value):
        if sum(len(turn.text) for turn in value) > 12000:
            raise ValueError("invalid_context")
        return value

    @field_validator("question")
    @classmethod
    def nonblank(cls, value):
        if not value.strip():
            raise ValueError("invalid_question")
        return value  # Preserve original text; do not silently trim/redact.


Hash = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
Count = Annotated[int, Field(ge=0, le=131072)]


class SourceSpan(StrictModel):
    pdf_page_number: int = Field(ge=1, le=200)
    start: int = Field(ge=0)
    end: int = Field(gt=0)
    excerpt_start: int = Field(ge=0)
    excerpt_end: int = Field(gt=0)


class VerifiedCitation(StrictModel):
    passage_id: str = Field(pattern=r"^E[1-5]\.P[1-9][0-9]*$")
    evidence_id: str = Field(pattern=r"^E[1-5]$")
    excerpt: str = Field(min_length=1, max_length=1600)
    chunk_id: Hash
    source_id: str = Field(min_length=1, max_length=64)
    title: str = Field(min_length=1, max_length=512)
    edition: str = Field(min_length=1, max_length=32)
    url: str = Field(pattern=r"^https://", max_length=2048)
    document_sha256: Hash
    pdf_pages: list[Annotated[int, Field(ge=1, le=200)]] = Field(min_length=1)
    page_labels: dict[str, str | None]
    source_spans: list[SourceSpan] = Field(min_length=1)


class VerifiedClaim(StrictModel):
    text: str = Field(min_length=1, max_length=65536)
    citations: list[VerifiedCitation] = Field(min_length=1)


class Usage(StrictModel):
    prompt_tokens: Count | None
    completion_tokens: Count | None
    total_tokens: Count | None
    reasoning_tokens: Count | None
    cached_tokens: Count | None


class Budget(StrictModel):
    message_tokens: int = Field(ge=0, le=16000)
    overhead_bytes: int = Field(ge=0, le=131072)
    framing_reserve: int = Field(ge=0, le=5500)
    reserved_input_tokens: int = Field(ge=0, le=16000)
    reserved_completion_tokens: int = Field(ge=1, le=4096)
    reserved_total_tokens: int = Field(ge=1, le=16000)
    request_bytes: int = Field(ge=1, le=131072)


class GenerationMetrics(StrictModel):
    usage: Usage
    budget: Budget
    provider_ms: float = Field(ge=0, allow_inf_nan=False)
    model_calls: int = Field(default=1, ge=1, le=2)

    @model_validator(mode="after")
    def bounded_aggregate(self):
        if self.model_calls == 1 and self.budget.reserved_input_tokens > 8000:
            raise ValueError("invalid_generation_budget")
        if self.budget.reserved_total_tokens != self.budget.reserved_input_tokens + self.budget.reserved_completion_tokens:
            raise ValueError("invalid_generation_budget")
        return self


class QuestionResponse(StrictModel):
    status: Literal["answered", "partial", "insufficient_evidence", "needs_context", "conversation"]
    claims: list[VerifiedClaim]
    clarifications: list[ClarificationCode] = Field(default_factory=list, max_length=3)
    notice: Literal[
        "Some requested information is not supported by the supplied evidence.",
        "The supplied evidence is insufficient to answer this question.",
    ] | None
    generation: GenerationMetrics
    conversation: str | None = Field(default=None, min_length=1, max_length=4096)
    evidence_limited: bool = False

    @model_validator(mode="after")
    def conversation_shape(self):
        if self.status == "conversation" and (
            not self.conversation or not self.conversation.strip()
            or self.claims or self.clarifications or self.notice is not None
            or self.evidence_limited
        ):
            raise ValueError("invalid_answer")
        if self.status != "conversation" and self.conversation is not None:
            raise ValueError("invalid_answer")
        return self


class ErrorDetail(StrictModel):
    code: Literal[
        "invalid_request", "request_body_too_large", "unsupported_media_type", "request_timeout",
        "service_busy", "dependencies_unavailable", "generation_not_enabled", "question_rejected",
        "question_too_long", "invalid_answer", "generation_timeout", "generation_failed", "generation_incomplete",
        "internal_error", "not_found", "method_not_allowed", "local_access_only",
        "provider_rate_limited",
        "context_budget_exceeded", "source_not_authorized",
    ]


class ErrorResponse(StrictModel):
    error: ErrorDetail
