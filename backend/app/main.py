"""Local RAG API. Validated resources are loaded once; live inference stays gated."""

import asyncio
from contextlib import asynccontextmanager
import logging
import os
from pathlib import Path

from dotenv import dotenv_values
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError, ResponseValidationError
import httpx
from starlette.exceptions import HTTPException

from .api import runtime
from .api.analytics import SNAPSHOT_DIRECTORY, read_dashboard
from .api.analyst import AnalystAnswer, AnalystRequest, prepare_analysis
from .api.analyst_explanation import explain_with_mock
from .api.boundary import ANALYST_PATH, LocalOnly, QuestionTrace, RequestBoundary, error_response
from .api.schemas import ErrorResponse, HealthResponse, QuestionRequest, QuestionResponse, ReadyResponse


ANALYST_DEADLINE_SECONDS = 2.0


def create_app(*, resource_loader=runtime.load_resources, analytics_directory=SNAPSHOT_DIRECTORY,
               analyst_mock: httpx.MockTransport | None = None) -> FastAPI:
    """Resource loader, snapshot directory and Analyst mock are trusted Python seams."""
    if analyst_mock is not None and type(analyst_mock) is not httpx.MockTransport:
        raise ValueError("analyst_mock_transport_required")
    analyst_preparation = None
    # Uvicorn otherwise logs raw query strings, including rejected requests.
    logging.getLogger("uvicorn.access").disabled = True

    @asynccontextmanager
    async def lifespan(application):
        state = runtime.Runtime()
        application.state.runtime = state
        try:
            await state.start(resource_loader)
            yield
        finally:
            await state.close()

    values = dotenv_values(Path(__file__).resolve().parents[1] / ".env", interpolate=False)
    application = FastAPI(title=os.environ.get("APP_NAME", values.get("APP_NAME", "AI Security & Trust Platform")),
                          lifespan=lifespan, redirect_slashes=False)
    application.add_middleware(RequestBoundary)
    application.add_middleware(LocalOnly)
    application.add_middleware(QuestionTrace)

    @application.exception_handler(RequestValidationError)
    async def invalid_request(request, error):
        return error_response(422, "invalid_request")

    @application.exception_handler(RecursionError)
    async def deeply_nested_request(request, error):
        return error_response(422, "invalid_request")

    @application.exception_handler(ResponseValidationError)
    async def invalid_response(request, error):
        return error_response(502, "invalid_answer")

    @application.exception_handler(HTTPException)
    async def http_error(request, error):
        code = {404: "not_found", 405: "method_not_allowed"}.get(error.status_code, "invalid_request")
        return error_response(error.status_code, code)

    @application.exception_handler(runtime.ApiError)
    async def api_error(request, error):
        return error_response(error.status, error.code, retry_after=error.retry_after)

    @application.get("/health", response_model=HealthResponse)
    async def health():
        """Process health only; works when resources are unavailable or busy."""
        return HealthResponse()

    @application.get("/api/v1/analytics")
    def analytics():
        """Return validated aggregate snapshots without entering the Advisor worker."""
        return read_dashboard(analytics_directory)

    @application.post(ANALYST_PATH, response_model=AnalystAnswer)
    async def analyst(payload: AnalystRequest):
        """Analyze a displayed snapshot outside the RAG runtime."""
        nonlocal analyst_preparation
        if analyst_preparation is not None and not analyst_preparation.done():
            return error_response(503, "service_busy")
        analyst_preparation = asyncio.get_running_loop().run_in_executor(
            None, prepare_analysis, analytics_directory, payload)
        analyst_preparation.add_done_callback(lambda done: None if done.cancelled() else done.exception())
        try:
            # Keep admission closed while the bounded file read actually finishes.
            prepared = await asyncio.wait_for(asyncio.shield(analyst_preparation), ANALYST_DEADLINE_SECONDS)
        except TimeoutError:
            return error_response(504, "request_timeout")
        if analyst_mock is not None and len(prepared.checks) >= 2:
            return await explain_with_mock(prepared, analyst_mock)
        return prepared.answer

    @application.get("/ready", response_model=ReadyResponse, responses={503: {"model": ErrorResponse}})
    async def ready(request: Request):
        """Check initialized local resources/database, without generation or authorization."""
        state = request.app.state.runtime
        try:
            await state.run(lambda: state.resources.ready(), deadline=runtime.READY_DEADLINE_SECONDS)
        except runtime.ApiError as error:
            if error.code == "service_busy":
                return error_response(503, "service_busy")
            if error.code == "request_timeout":
                return error_response(503, "dependencies_unavailable")
            raise
        return ReadyResponse(generation_enabled=state.resources.generation_enabled)

    @application.post("/api/v1/questions", response_model=QuestionResponse,
                      responses={status: {"model": ErrorResponse} for status in (400, 403, 408, 413, 415, 422, 429, 500, 502, 503, 504)})
    async def questions(payload: QuestionRequest, request: Request):
        """Bounded question/context; only the verified RAG result can be released."""
        state = request.app.state.runtime
        return await state.run(lambda: state.resources.answer(payload.question, payload.history),
                               deadline=runtime.QUESTION_DEADLINE_SECONDS,
                               request_id=request.scope.get("question_request_id"))

    return application


app = create_app()
