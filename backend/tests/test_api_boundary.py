"""ASGI-level streaming/body admission limits, independent of database availability."""

import asyncio
import json

import pytest

from app.api import boundary


def scope(headers=None):
    return {"type": "http", "method": "POST", "path": "/api/v1/questions", "query_string": b"",
            "headers": [(b"content-type", b"application/json"), *(headers or [])]}


async def unused(*args):
    pytest.fail("invalid request reached application parsing")


@pytest.mark.parametrize("length", [None, b"1"])
def test_chunked_actual_byte_limit_ignores_absent_or_misleading_content_length(length):
    async def exercise():
        chunks = iter([b"x" * 32768, b"x" * 32768, b"x"])
        async def receive():
            return {"type": "http.request", "body": next(chunks), "more_body": True}
        output = []
        async def send(message): output.append(message)
        await boundary.RequestBoundary(unused)(scope([] if length is None else [(b"content-length", length)]), receive, send)
        assert output[0]["status"] == 413
        assert json.loads(output[1]["body"]) == {"error": {"code": "request_body_too_large"}}
    asyncio.run(exercise())


def test_body_timeout_and_intake_capacity_are_bounded(monkeypatch):
    monkeypatch.setattr(boundary, "BODY_DEADLINE_SECONDS", 0.03)
    async def exercise():
        gate = asyncio.Event()
        async def receive():
            await gate.wait()
        responses = [[] for _ in range(5)]
        middleware = boundary.RequestBoundary(unused)
        async def request(index):
            async def send(message): responses[index].append(message)
            await middleware(scope(), receive, send)
        pending = [asyncio.create_task(request(i)) for i in range(4)]
        await asyncio.sleep(0)  # All four wait on the body; none reaches parsing.
        await request(4)
        await asyncio.gather(*pending)
        assert [r[0]["status"] for r in responses] == [408, 408, 408, 408, 503]
        assert middleware.questions == 0
    asyncio.run(exercise())


def test_unexpected_errors_are_suppressed_before_server_logging(caplog, capfd):
    async def exercise():
        async def app(*args):
            raise RuntimeError("private unhandled details")
        async def receive(): return {"type": "http.request", "body": b"{}"}
        messages = []
        async def send(message): messages.append(message)
        await boundary.RequestBoundary(app)(scope(), receive, send)
        assert messages[0]["status"] == 500
        assert json.loads(messages[1]["body"]) == {"error": {"code": "internal_error"}}
    asyncio.run(exercise())
    assert "private unhandled details" not in caplog.text + capfd.readouterr().out
