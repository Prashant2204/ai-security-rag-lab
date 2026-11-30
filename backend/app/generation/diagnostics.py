"""Private context-local diagnostics; no logging, policy or transport configuration."""

from contextlib import contextmanager
from contextvars import ContextVar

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
})
_citation_observation: ContextVar[dict | None] = ContextVar("citation_observation", default=None)


@contextmanager
def citation_diagnostics():
    """Python-only controlled evaluation scope; no CLI/env switch or logging.

    Retain only the first fixed citation reason and first invalid-answer reason,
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
