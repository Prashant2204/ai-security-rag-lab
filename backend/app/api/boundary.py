"""Small ASGI boundary: bound question bodies before parsing and suppress raw errors."""

import asyncio
import ipaddress
import re

from starlette.responses import JSONResponse

MAX_BODY_BYTES = 65536
BODY_DEADLINE_SECONDS = 5.0
MAX_QUESTION_REQUESTS = 4


def error_response(status: int, code: str, *, retry_after: int | None = None):
    headers = {"Cache-Control": "no-store"}
    if retry_after is not None:
        headers["Retry-After"] = str(retry_after)
    return JSONResponse({"error": {"code": code}}, status_code=status, headers=headers)


LOCAL_HOSTS = frozenset(f"{host}:{port}" for host in ("127.0.0.1", "localhost", "[::1]")
                        for port in (8000, 5173, 4173))
LOCAL_ORIGINS = frozenset("http://" + host for host in LOCAL_HOSTS)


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

        question = scope["method"] == "POST" and scope["path"].rstrip("/") == "/api/v1/questions"
        admitted = False
        try:
            if question:
                if self.questions >= MAX_QUESTION_REQUESTS:
                    return await error_response(503, "service_busy")(scope, receive, safe_send)
                self.questions += 1
                admitted = True
                headers = scope.get("headers", [])
                lengths = [v for k, v in headers if k.lower() == b"content-length"]
                if len(lengths) > 1 or lengths and not re.fullmatch(rb"[0-9]{1,10}", lengths[0]):
                    return await error_response(400, "invalid_request")(scope, receive, safe_send)
                if lengths and int(lengths[0]) > MAX_BODY_BYTES:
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
                        if len(body) + len(chunk) > MAX_BODY_BYTES:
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
                self.questions -= 1
