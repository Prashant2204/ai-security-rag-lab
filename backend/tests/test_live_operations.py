"""Exercise the local collector and its publication through the existing API."""

import errno
import json
import logging
from pathlib import Path
import socket
import subprocess
import sys
import time

from fastapi.testclient import TestClient
import pytest

from app.api.analytics import read_snapshot
from app.generation import diagnostics
from app.main import create_app
from evaluation import live_operations
from run_local import capture_live_operations

from analyst_fixtures import publish_analyst_fixtures
from test_trace_summary import http, worker


def test_publisher_import_does_not_load_generation_dependencies():
    script = (
        "import sys\n"
        "import evaluation.live_operations\n"
        "unexpected = {'groq', 'langchain_core', 'langchain_groq', 'langsmith'} & sys.modules.keys()\n"
        "assert not unexpected, unexpected\n"
    )
    subprocess.run(
        [sys.executable, "-B", "-c", script],
        cwd=Path(__file__).resolve().parents[1], check=True, timeout=15,
    )


def receive(capture, *events):
    for event in events:
        capture.receive(json.dumps(event).encode())


def summary(directory):
    status, snapshot, _ = read_snapshot(directory, "local_operational")
    assert status == "available"
    assert snapshot.window.start <= snapshot.window.end
    return snapshot.summary


def test_capture_joins_late_events_ignores_duplicates_and_keeps_pairs_bounded(tmp_path, monkeypatch):
    monkeypatch.setattr(live_operations, "MAX_REQUESTS", 2)
    capture = live_operations.LiveOperations(tmp_path)
    receive(capture, http(1), worker(2))
    capture.publish()
    first = summary(tmp_path)
    assert (first.http_without_worker, first.worker_without_http, first.joined) == (1, 1, 0)
    receive(capture, worker(1), http(2), http(2, status=422, error="invalid_request"))
    capture.publish()
    second = summary(tmp_path)
    assert (second.http_records, second.worker_records, second.joined) == (2, 2, 2)
    assert second.http_errors == {}
    assert second.reported_tokens["total_tokens"].p95 is None
    receive(capture, http(3, status=422, error="invalid_request"))
    capture.publish()
    bounded = summary(tmp_path)
    assert (bounded.http_records, bounded.worker_records, bounded.joined) == (2, 1, 1)
    assert bounded.http_errors == {"invalid_request": 1}
    raw = (tmp_path / "local_operational.json").read_bytes()
    assert b"PRIVATE_" not in raw and b"request_id" not in raw
    assert (tmp_path / "local_operational.json").stat().st_mode & 0o777 == 0o600


def test_bad_records_cannot_replace_the_last_snapshot(tmp_path, capsys):
    capture = live_operations.LiveOperations(tmp_path)
    receive(capture, http(1))
    capture.publish()
    path = tmp_path / "local_operational.json"
    previous = path.read_bytes()
    capture.receive(b"[not JSON]")
    capture.receive(b" " * live_operations.MAX_DEVELOPMENT_RECORD_BYTES + b"{}")
    receive(capture, {**http(2), "request_id": "PRIVATE_CANARY"})
    capture.publish()
    assert path.read_bytes() == previous
    receive(capture, http(2, error="PRIVATE_CANARY"))
    capture.publish()
    assert path.read_bytes() == previous
    assert capsys.readouterr().err == "Live operations: invalid_capture\n"
    receive(capture, http(3, status=422, error="invalid_request"))
    capture.publish()
    assert summary(tmp_path).http_errors == {"invalid_request": 1}


def test_failed_atomic_write_retains_previous_snapshot_and_retries(tmp_path, monkeypatch, capsys):
    capture = live_operations.LiveOperations(tmp_path)
    receive(capture, http(1))
    capture.publish()
    path = tmp_path / "local_operational.json"
    previous = path.read_bytes()

    def failed_replace(self, target):
        assert target == path
        raise OSError("PRIVATE_PRIVATE_PATH")

    receive(capture, http(2))
    with monkeypatch.context() as patch:
        patch.setattr(Path, "replace", failed_replace)
        capture.publish()
        capture.publish()
        assert path.read_bytes() == previous
        assert list(tmp_path.iterdir()) == [path]
    assert capsys.readouterr().err == "Live operations: write_failed\n"
    capture.publish()
    assert summary(tmp_path).http_records == 2


def test_full_collector_socket_drops_without_breaking_terminal_diagnostics(caplog):
    receiver, sender = socket.socketpair(type=socket.SOCK_DGRAM)
    with receiver, sender, diagnostics.relay_development_records(sender):
        sender.setblocking(False)
        with pytest.raises(OSError) as exhausted:
            for _ in range(10_000):
                sender.send(b"x" * 1024)
        assert exhausted.value.errno in {errno.EAGAIN, errno.ENOBUFS}
        caplog.set_level(logging.INFO, logger="uvicorn.error")
        diagnostics.emit_development_record("development_request", {"http_status": 422})
    assert 'development_request {"event":"development_request","http_status":422}' in caplog.text


def test_launcher_companion_updates_api_and_starts_a_new_window_on_restart(tmp_path, deny_network):
    publish_analyst_fixtures(tmp_path)
    originals = {name: (tmp_path / name).read_bytes() for name in ("mock.json", "archived_live.json")}
    path = tmp_path / "local_operational.json"
    app = create_app(resource_loader=lambda: None, analytics_directory=tmp_path)
    with TestClient(app, base_url="http://127.0.0.1:8000", client=("127.0.0.1", 50000)) as client:
        def live():
            return client.get("/api/v1/analytics").json()["cohorts"]["local_operational"]

        with capture_live_operations(tmp_path):
            assert live() == {"status": "missing"}
            started = time.monotonic()
            response = client.post("/api/v1/questions", json={"question": "PRIVATE_CANARY", "history": {}})
            assert response.status_code == 422
            while time.monotonic() - started < 5 and live()["status"] == "missing":
                time.sleep(0.025)
            first = live()
            assert time.monotonic() - started < 5
            assert first["snapshot"]["summary"]["http_errors"] == {"invalid_request": 1}
        previous = path.read_bytes()
        assert b"PRIVATE_CANARY" not in previous

        with capture_live_operations(tmp_path):
            assert path.read_bytes() == previous
            assert client.post("/api/v1/questions", json={"question": "Synthetic question"}).status_code == 503
        assert path.read_bytes() != previous  # Shutdown flushes the new session's single event.
        restarted = summary(tmp_path)
        assert restarted.http_records == 1
        assert restarted.http_errors == {"dependencies_unavailable": 1}
    assert all((tmp_path / name).read_bytes() == raw for name, raw in originals.items())
