"""Small ASGI boundary: bound question bodies before parsing and suppress raw errors."""

import asyncio
from contextvars import ContextVar
import ipaddress
import re
import time
from typing import get_args
from uuid import uuid4

from starlette.responses import JSONResponse

from app.generation.diagnostics import elapsed_ms, emit_development_record

from .schemas import ErrorDetail

MAX_BODY_BYTES = 65536
BODY_DEADLINE_SECONDS = 5.0
MAX_QUESTION_REQUESTS = 4
ANALYST_PATH = "/api/v1/analytics/analyst"
MAX_ANALYST_BODY_BYTES = 4096
_HTTP_ERROR_CODES = frozenset(get_args(ErrorDetail.model_fields["code"].annotation))
_question_trace: ContextVar[dict | None] = ContextVar("question_trace", default=None)


def _is_question(scope):
    return scope["method"] == "POST" and scope["path"].rstrip("/") == "/api/v1/questions"


def error_response(status: int, code: str, *, retry_after: int | None = None):
    trace = _question_trace.get()
    if trace is not None:
        trace["error_code"] = code if type(code) is str and code in _HTTP_ERROR_CODES else None
    headers = {"Cache-Control": "no-store"}
    if retry_after is not None:
        headers["Retry-After"] = str(retry_after)
    return JSONResponse({"error": {"code": code}}, status_code=status, headers=headers)


LOCAL_HOSTS = frozenset(f"{host}:{port}" for host in ("127.0.0.1", "localhost", "[::1]")
                        for port in (8000, 5173, 4173))
LOCAL_ORIGINS = frozenset("http://" + host for host in LOCAL_HOSTS)


class QuestionTrace:
    """Observe question intake and ASGI completion outside both request boundaries."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or not _is_question(scope):
            return await self.app(scope, receive, send)
        started = time.monotonic()
        request_id = uuid4()
        scope = {**scope, "question_request_id": request_id}
        trace = {"started": started, "intake_ms": None, "error_code": None}
        token = _question_trace.set(trace)
        status = None
        response_complete = disconnected = cancelled = send_failed = False

        async def traced_receive():
            nonlocal disconnected
            message = await receive()
            disconnected |= message["type"] == "http.disconnect"
            return message

        async def traced_send(message):
            nonlocal status, response_complete, send_failed
            try:
                await send(message)
            except OSError:
                send_failed = True
                raise
            if message["type"] == "http.response.start":
                value = message["status"]
                status = value if type(value) is int and 100 <= value <= 599 else None
            if message["type"] == "http.response.body" and not message.get("more_body", False):
                response_complete = True

        try:
            await self.app(scope, traced_receive, traced_send)
        except asyncio.CancelledError:
            cancelled = True
            raise
        finally:
            _question_trace.reset(token)
            if response_complete:
                outcome = "response_complete"
            elif disconnected:
                outcome = "client_disconnect"
            elif cancelled:
                outcome = "cancelled"
            elif send_failed:
                outcome = "send_failed"
            else:
                outcome = "no_response"
            http_ms = elapsed_ms(started)
            intake_ms = trace["intake_ms"]
            emit_development_record("development_request", {
                "request_id": request_id.hex, "outcome": outcome, "http_status": status,
                "error_code": trace["error_code"], "http_ms": http_ms,
                "intake_ms": http_ms if intake_ms is None else intake_ms,
            })


class LocalOnly:
    """Reject non-loopback peers and unexpected browser origins/hosts, before body reads."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        headers = scope.get("headers", [])
        hosts = [v.decode("latin1") for k, v in headers if k.lower() == b"host"]
        origins = [v.decode("latin1") for k, v in headers if k.lower() == b"origin"]
        sites = [v for k, v in headers if k.lower() == b"sec-fetch-site"]
        try:
            local_peer = ipaddress.ip_address(scope["client"][0]).is_loopback
        except (ValueError, KeyError, TypeError, IndexError):
            local_peer = False
        if (not local_peer or len(hosts) != 1 or hosts[0] not in LOCAL_HOSTS
                or len(origins) > 1 or any(origin not in LOCAL_ORIGINS for origin in origins)
                or any(site == b"cross-site" for site in sites)):
            return await error_response(403, "local_access_only")(scope, receive, send)
        return await self.app(scope, receive, send)


class RequestBoundary:
    def __init__(self, app):
        self.app = app
        self.questions = 0
        self.analyst_busy = False

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        started = False

        async def safe_send(message):
            nonlocal started
            if message["type"] == "http.response.start":
                started = True
                headers = list(message.get("headers", []))
                if not any(k.lower() == b"cache-control" for k, _ in headers):
                    headers.append((b"cache-control", b"no-store"))
                message = {**message, "headers": headers}
            await send(message)

        question = _is_question(scope)
        analyst = scope["method"] == "POST" and scope["path"].rstrip("/") == ANALYST_PATH
        body_limit = MAX_ANALYST_BODY_BYTES if analyst else MAX_BODY_BYTES
        admitted = False
        try:
            if question or analyst:
                if (question and self.questions >= MAX_QUESTION_REQUESTS) or (analyst and self.analyst_busy):
                    return await error_response(503, "service_busy")(scope, receive, safe_send)
                if question:
                    self.questions += 1
                else:
                    self.analyst_busy = True
                admitted = True
                headers = scope.get("headers", [])
                lengths = [v for k, v in headers if k.lower() == b"content-length"]
                if len(lengths) > 1 or lengths and not re.fullmatch(rb"[0-9]{1,10}", lengths[0]):
                    return await error_response(400, "invalid_request")(scope, receive, safe_send)
                if lengths and int(lengths[0]) > body_limit:
                    return await error_response(413, "request_body_too_large")(scope, receive, safe_send)
                types = [v for k, v in headers if k.lower() == b"content-type"]
                encodings = [v for k, v in headers if k.lower() == b"content-encoding"]
                if (len(types) != 1 or types[0].split(b";")[0].strip().lower() != b"application/json"
                        or any(v.strip().lower() != b"identity" for v in encodings)):
                    return await error_response(415, "unsupported_media_type")(scope, receive, safe_send)
                if scope.get("query_string"):
                    return await error_response(422, "invalid_request")(scope, receive, safe_send)
                body = bytearray()
                async with asyncio.timeout(BODY_DEADLINE_SECONDS):
                    while True:
                        message = await receive()
                        if message["type"] == "http.disconnect":
                            return
                        chunk = message.get("body", b"")
                        if len(body) + len(chunk) > body_limit:
                            return await error_response(413, "request_body_too_large")(scope, receive, safe_send)
                        body.extend(chunk)
                        if not message.get("more_body", False):
                            break
                try:
                    body.decode("utf-8")
                except UnicodeDecodeError:
                    return await error_response(422, "invalid_request")(scope, receive, safe_send)
                replayed = False
                original_receive = receive

                async def replay():
                    nonlocal replayed
                    if not replayed:
                        replayed = True
                        return {"type": "http.request", "body": bytes(body), "more_body": False}
                    return await original_receive()

                receive = replay
                trace = _question_trace.get()
                if trace is not None:
                    trace["intake_ms"] = elapsed_ms(trace["started"])
            await self.app(scope, receive, safe_send)
        except TimeoutError:
            if not started:
                await error_response(408, "request_timeout")(scope, receive, safe_send)
        except Exception:
            # Catch before ServerErrorMiddleware can re-raise/log an upstream error.
            if not started:
                await error_response(500, "internal_error")(scope, receive, safe_send)
        finally:
            if admitted:
                if question:
                    self.questions -= 1
                else:
                    self.analyst_busy = False
