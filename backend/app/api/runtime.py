"""One worker and one validated resource set per local server process."""

import asyncio
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from uuid import UUID

import httpx
from pydantic import ValidationError

from app.embeddings.assets import EmbeddingError
from app.generation import prompts, rag
from app.generation.provider import GenerationError, GroqSettings
from app.generation.local_policy import LiveSession
from app.generation.diagnostics import development_diagnostics, development_stage, _turn_failure
from app.storage import StorageError
from .schemas import QuestionResponse

QUESTION_DEADLINE_SECONDS = 65.0  # Whole pipeline; never wait/queue for quota.
READY_DEADLINE_SECONDS = 12.0


class ApiError(Exception):
    """Only fixed public codes cross the worker boundary."""

    def __init__(self, status: int, code: str, *, unavailable: bool = False, retry_after: int | None = None):
        self.status, self.code, self.unavailable = status, code, unavailable
        self.retry_after = retry_after
        super().__init__(code)


def generation_error(error: GenerationError) -> ApiError:
    code = str(error)
    if code == "source_transmission_not_authorized":
        return ApiError(503, "source_not_authorized")
    if code == "external_transmission_not_approved":
        return ApiError(503, "generation_not_enabled")
    if code in {"outbound_sensitive_data", "outbound_suspicious_content"}:
        return ApiError(422, "question_rejected")
    if code == "embedding_token_limit":
        return ApiError(422, "question_too_long")
    if code in {"invalid_generation_input", "invalid_embedding_input"}:
        return ApiError(422, "invalid_request")
    if code == "provider_rate_limited":
        return ApiError(429, code)
    if code == "generation_input_budget_exceeded":
        return ApiError(422, "context_budget_exceeded")
    if code == "generation_timeout":
        return ApiError(504, "generation_timeout")
    if code == "generation_incomplete":
        return ApiError(502, "generation_incomplete")
    if code in {"invalid_citation", "invalid_answer", "invalid_generation_response",
                "unsafe_generation_output", "generation_usage_budget_exceeded",
                "generation_budget_drift"}:
        return ApiError(502, "invalid_answer")
    if code in {"invalid_evidence_provenance", "invalid_prompt_evidence", "retrieval_failed",
                "invalid_retrieval_result", "retrieval_corpus_changed", "invalid_retrieval_connection",
                "embedding_configuration_changed", "embedding_token_mismatch", "local_embedding_failed",
                "embedding_tokenization_failed", "invalid_embedding_vectors", "empty_index"}:
        return ApiError(503, "dependencies_unavailable", unavailable=True)
    return ApiError(502, "generation_failed")


def _validate_reference_binding(retriever, records):
    if records != {cid: {k: v for k, v in entry["metadata"].items() if k != "embedding"}
                   for cid, entry in retriever._entries.items()}:
        raise EmbeddingError("retrieval_snapshot_mismatch")


@dataclass(repr=False)
class Resources:
    retriever: object
    settings: GroqSettings
    records: dict
    pages: dict
    # Startup selects the fixed policy only under opt-in. Trusted tests may supply
    # synthetic policy/transport; HTTP input cannot populate these fields.
    authorized_sources: frozenset = prompts.AUTHORIZED_GROQ_SOURCES
    mock_transport: httpx.MockTransport | None = None
    live_session: LiveSession | None = None

    @property
    def generation_enabled(self):
        return self.settings.local_live_inference_enabled and self.live_session is not None

    def ready(self):
        try:
            self.retriever.check_ready()
            _validate_reference_binding(self.retriever, self.records)
        except Exception:
            raise ApiError(503, "dependencies_unavailable", unavailable=True) from None

    def answer(self, question, history=None):
        try:
            with development_stage("preflight"):
                prompts.validate_conversation(question, history, self.settings)
                self.ready()
                if self.mock_transport is None and not self.generation_enabled:
                    raise GenerationError("external_transmission_not_approved")
                if self.live_session is not None:
                    retry_after = self.live_session.retry_after()
                    if retry_after is not None:
                        raise ApiError(429, "provider_rate_limited", retry_after=retry_after)
            result = asyncio.run(rag.answer_question(
                self.retriever, question, self.settings, self.records, self.pages,
                authorized_sources=self.authorized_sources, mock_transport=self.mock_transport,
                live_session=self.live_session, history=history, interactive=True))
            with development_stage("response_validation"):
                return QuestionResponse.model_validate(result, strict=True)
        except ApiError:
            raise
        except GenerationError as error:
            _turn_failure(str(error))
            mapped = generation_error(error)
            if mapped.code == "provider_rate_limited" and self.live_session is not None:
                mapped.retry_after = self.live_session.retry_after()
            raise mapped from None
        except (EmbeddingError, StorageError):
            raise ApiError(503, "dependencies_unavailable", unavailable=True) from None
        except ValidationError:
            raise ApiError(502, "invalid_answer") from None
        except Exception:
            raise ApiError(500, "internal_error") from None

    def close(self):
        self.retriever.connection.close()


def load_resources() -> Resources:
    """Explicit startup only: no acquisition, import, migrations or provider requests."""
    from app.embeddings.assets import PROJECT_ROOT
    from app.embeddings.local import LocalEmbeddings
    from app.generation.budget import SUPPORTED_MODELS, load_tokenizer
    from app.generation.provider import load_settings
    from app.ingestion.pdf import load_sources
    from app.storage.database import connect
    from app.storage.retrieval import PostgresRetriever

    settings = load_settings()
    if settings.model not in SUPPORTED_MODELS:
        raise GenerationError("unsupported_generation_budget_model")
    connection = connect(read_only=True)
    try:
        connection.execute("SET statement_timeout = '5s'")
        connection.execute("SET lock_timeout = '1s'")
        sources = load_sources(PROJECT_ROOT / "data/sources.json")
        root = PROJECT_ROOT / "data/processed"
        model = LocalEmbeddings()
        records, pages = rag.load_references(sources, root)
        retriever = PostgresRetriever(connection, model, sources, root, source_scope=(
            prompts.LOCAL_INTERACTIVE_SOURCES if settings.local_live_inference_enabled else None),
            excluded_chunks=(prompts.interactive_search_exclusions(records)
                             if settings.local_live_inference_enabled else frozenset()),
            cache_queries=True)
        _validate_reference_binding(retriever, records)
        load_tokenizer()
        if settings.local_live_inference_enabled:
            return Resources(retriever, settings, records, pages,
                             authorized_sources=prompts.LOCAL_INTERACTIVE_SOURCES, live_session=LiveSession(interactive=True))
        return Resources(retriever, settings, records, pages)
    except BaseException:
        connection.close()
        raise


class Runtime:
    """No work queue: keep the slot occupied until the worker actually finishes."""

    def __init__(self):
        self.executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="rag")
        self.resources = None
        self.work = None
        self.failed = False

    async def start(self, loader):
        future = asyncio.get_running_loop().run_in_executor(self.executor, loader)
        try:
            self.resources = await asyncio.shield(future)
        except asyncio.CancelledError:
            try:
                self.resources = await asyncio.shield(future)
            except Exception:
                self.failed = True
            raise
        except Exception:
            self.failed = True  # Do not retain/log an upstream exception or partial resource set.

    async def run(self, operation, *, deadline, request_id: UUID | None = None):
        if self.resources is None or self.failed:
            raise ApiError(503, "dependencies_unavailable")
        if self.work is not None:
            raise ApiError(503, "service_busy")

        def traced_operation():
            # Propagate the ID without copying the HTTP or evaluation context.
            with development_diagnostics(request_id):
                return operation()

        work = traced_operation if request_id is not None else operation
        future = asyncio.get_running_loop().run_in_executor(self.executor, work)
        self.work = future

        def finished(done):
            error = None if done.cancelled() else done.exception()  # Consume even after caller disconnect/timeout.
            if isinstance(error, ApiError) and error.unavailable:
                self.failed = True
            if self.work is done:
                self.work = None

        future.add_done_callback(finished)
        try:
            return await asyncio.wait_for(asyncio.shield(future), timeout=deadline)
        except TimeoutError:
            raise ApiError(504, "request_timeout") from None

    async def close(self):
        self.failed = True
        try:
            if self.work is not None:
                try:
                    await asyncio.shield(self.work)
                except Exception:
                    pass
            if self.resources is not None:
                try:
                    await asyncio.get_running_loop().run_in_executor(self.executor, self.resources.close)
                except Exception:
                    pass  # Never log a driver exception during shutdown.
        finally:
            self.executor.shutdown(wait=True)
            self.resources = None
