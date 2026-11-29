"""Small ASGI boundary: bound question bodies before parsing and suppress raw errors."""

import asyncio
import re

from starlette.responses import JSONResponse

MAX_BODY_BYTES = 8192
BODY_DEADLINE_SECONDS = 5.0
MAX_QUESTION_REQUESTS = 4


def error_response(status: int, code: str):
    return JSONResponse({"error": {"code": code}}, status_code=status,
                        headers={"Cache-Control": "no-store"})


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
                    return await error_response(429, "service_busy")(scope, receive, safe_send)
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
