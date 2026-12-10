"""Verify that dashboard reads remain local, bounded and independent of inference."""

import json
import os

from fastapi.testclient import TestClient
import pytest

from app.api.analytics import MAX_SNAPSHOT_BYTES, read_dashboard
from app.main import create_app
from evaluation import analytics_snapshot, trace_summary


def event(kind, **fields):
    return {"event": kind, "request_id": "0" * 32, **fields}


def test_publish_projects_warm_replay_without_leaking_raw_fields(tmp_path):
    http = event(trace_summary.HTTP_EVENT, http_status=200, http_ms=42, question="SYNTHETIC_QUESTION")
    worker = event(trace_summary.WORKER_EVENT, stages={}, calls=[], answer="SYNTHETIC_ANSWER")
    replay = {"live_provider_calls": 0, "warm": [
        {"http": http, "worker": worker, "python_cpu_ms": 4.5, "encoder_calls": 0}],
        "db_before_warm": {"container_cpu_usec": 1_000},
        "db_after_warm": {"container_cpu_usec": 2_500, "container_memory_bytes": 4 * 1024**2},
        "python_after_warm": {"python_rss_kib": 1024}}
    records, resources = analytics_snapshot.phase11_warm_capture(replay)
    window = {"start": "2026-12-10T09:00:00+01:00", "end": "2026-12-10T09:01:00+01:00"}
    analytics_snapshot.publish_snapshot(records, cohort="mock", directory=tmp_path,
                                        window=window, replay_resources=resources)

    dashboard = read_dashboard(tmp_path)
    assert dashboard["cohorts"]["local_operational"] == dashboard["cohorts"]["archived_live"] == {"status": "missing"}
    saved = dashboard["cohorts"]["mock"]
    assert saved["status"] == "available"
    assert saved["snapshot"]["window"] == window
    summary = saved["snapshot"]["summary"]
    assert summary["joined"] == 1 and summary["latency_ms"]["http_ms"]["p95"] == 42
    assert summary["reported_tokens"]["total_tokens"]["median"] is None
    data = saved["snapshot"]["replay_resources"]
    assert data["encoder_calls"]["median"] == 0
    assert (data["python_rss_mib"], data["postgres_memory_mib"], data["postgres_batch_cpu_ms"]) == (1, 4, 1.5)
    wire = json.dumps(dashboard)
    assert "SYNTHETIC_" not in wire and "request_id" not in wire
    assert (tmp_path / "mock.json").stat().st_mode & 0o777 == 0o600


@pytest.mark.parametrize("drift", ["raw_field", "unknown_category", "bad_metric", "bad_count",
                                   "wrong_cohort", "oversize", "symlink", "fifo"])
def test_bad_snapshot_is_isolated_and_never_echoed(tmp_path, drift):
    analytics_snapshot.publish_snapshot([], cohort="mock", directory=tmp_path)
    analytics_snapshot.publish_snapshot([], cohort="archived_live", directory=tmp_path)
    path = tmp_path / "mock.json"
    doc = json.loads(path.read_bytes())
    if drift == "oversize":
        path.write_bytes(b" " * (MAX_SNAPSHOT_BYTES + 1))
    elif drift in {"symlink", "fifo"}:
        path.unlink()
        if drift == "symlink":
            path.symlink_to(tmp_path / "archived_live.json")
        else:
            os.mkfifo(path)
    else:
        summary = doc["summary"]
        if drift == "raw_field":
            doc["prompt"] = "PRIVATE_CANARY"
        elif drift == "unknown_category":
            summary["http_errors"]["PRIVATE_CANARY"] = 0
        elif drift == "bad_metric":
            summary["latency_ms"]["PRIVATE_CANARY"] = {"count": 0, "median": None, "p95": None}
        elif drift == "bad_count":
            summary["dispatches"] = 1
        elif drift == "wrong_cohort":
            summary["cohort"] = "archived_live"
        path.write_text(json.dumps(doc))
    dashboard = read_dashboard(tmp_path)
    assert dashboard["cohorts"]["mock"] == {"status": "invalid"}
    assert dashboard["cohorts"]["archived_live"]["status"] == "available"
    assert "PRIVATE_CANARY" not in json.dumps(dashboard)


def test_invalid_publication_keeps_previous_snapshot(tmp_path, capsys, monkeypatch):
    publish = analytics_snapshot.publish_snapshot
    monkeypatch.setattr(analytics_snapshot, "publish_snapshot",
                        lambda *args, **kwargs: publish(*args, **kwargs, directory=tmp_path))
    traces = tmp_path / "traces.jsonl"
    traces.write_text(json.dumps(event(trace_summary.HTTP_EVENT, http_ms=55)) + "\n")
    args = ["--cohort", "local_operational", "--trace-jsonl", str(traces)]
    assert analytics_snapshot.main(args) == 0
    path = tmp_path / "local_operational.json"
    old = path.read_bytes()
    assert analytics_snapshot.main([*args, "--window", "2026-12-10T09:00:00Z", "2026-12-10T08:00:00Z"]) == 1
    assert path.read_bytes() == old
    assert json.loads(capsys.readouterr().out.splitlines()[-1]) == {"error": "invalid_analytics_capture"}


def test_dashboard_uses_local_api_boundary_without_advisor_worker(tmp_path, deny_network):
    def failed_startup():
        raise RuntimeError("no Advisor resources")

    app = create_app(resource_loader=failed_startup, analytics_directory=tmp_path)
    with TestClient(app, base_url="http://127.0.0.1:8000", client=("127.0.0.1", 50000)) as client:
        assert client.get("/ready").status_code == 503
        path = "/api/v1/analytics"
        response = client.get(path)
        assert response.status_code == 200 and response.headers["cache-control"] == "no-store"
        assert all(cohort["status"] == "missing" for cohort in response.json()["cohorts"].values())
        assert client.post(path, json={}).status_code == 405
        for headers in ({"Host": "example.org"}, {"Origin": "https://example.org"},
                        {"Sec-Fetch-Site": "cross-site"}):
            rejected = client.get(path, headers=headers)
            assert rejected.status_code == 403
            assert "cohorts" not in rejected.json()
