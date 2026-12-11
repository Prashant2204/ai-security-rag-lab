"""Loopback-only FastAPI fixture for the real-browser smoke check."""

import json
from pathlib import Path
import socket
import sys
from types import SimpleNamespace
from unittest.mock import patch

import httpx
import uvicorn

from app.api.runtime import Resources
from app.generation import __main__ as cli, budget
from app.main import create_app
from analyst_fixtures import publish_analyst_fixtures, respond_to_analyst
from run_local import capture_live_operations
from support import DemoEmbeddings, SETTINGS, completion, response_for


def main(directory, run_id, port):
    publish_analyst_fixtures(directory)

    def respond(request):
        payload = json.loads(json.loads(request.content)["messages"][1]["content"])
        return completion(response_for(payload))

    store, records, pages, policy = cli.build_demo(DemoEmbeddings())
    resources = Resources(store, SETTINGS, records, pages, authorized_sources=policy,
                          mock_transport=httpx.MockTransport(respond))
    resources.ready = lambda: None
    resources.close = lambda: None
    app = create_app(resource_loader=lambda: resources, analytics_directory=directory,
                     analyst_mock=httpx.MockTransport(respond_to_analyst))

    @app.get("/__browser_smoke")
    async def identify_fixture():
        return {"run_id": run_id}

    def deny_connect(*args, **kwargs):
        raise AssertionError("Browser fixture attempted an outbound connection")

    tokenizer = SimpleNamespace(encode=lambda text, **kwargs: SimpleNamespace(ids=text.split()))
    with (capture_live_operations(directory), patch.object(budget, "load_tokenizer", lambda: tokenizer),
          patch.object(socket.socket, "connect", deny_connect),
          patch.object(socket.socket, "connect_ex", deny_connect)):
        uvicorn.run(app, host="127.0.0.1", port=port, workers=1, limit_concurrency=8,
                    access_log=False, proxy_headers=False)


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]))
