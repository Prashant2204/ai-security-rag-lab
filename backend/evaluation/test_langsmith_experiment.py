import json

from langsmith import utils
import pytest
import requests

from evaluation import langsmith_experiment as experiment


@pytest.fixture
def config(tmp_path):
    path = tmp_path / ".env.langsmith"
    path.write_text("".join(f"{key}={value}\n" for key, value in experiment.DESTINATION.items()))
    return path


def test_synthetic_trace_rehearsal(config, monkeypatch):
    monkeypatch.setenv("LANGSMITH_TRACING", "true")
    monkeypatch.setenv("LANGSMITH_API_KEY", "unused-canary")
    monkeypatch.setenv("LANGSMITH_RUNS_ENDPOINTS", '{"https://example.invalid":"unused-canary"}')
    monkeypatch.setenv("LANGCHAIN_PROJECT", "unused-project")

    report = experiment.rehearse(config)

    assert (report["trace_count"], report["run_count"], report["network_attempts"]) == (12, 56, 0)
    assert not report["exported"]
    assert report["json_bytes"] <= experiment.MAX_JSON_BYTES
    assert report["max_record_bytes"] <= experiment.MAX_RECORD_BYTES
    runs = report["runs"]
    roots = [run for run in runs if "parent_run_id" not in run]
    assert len(roots) == 12
    assert len({run["id"] for run in runs}) == len(runs)
    assert all(run["inputs"] == {} and "extra" not in run and "session_name" not in run for run in runs)
    assert all(run["address"] == "lrn:agents/ai-security-rag-lab-experiment/environments/local"
               for run in runs)
    assert "unused-" not in json.dumps(report)
    failure_nodes = {"caller_cancelled": "assessment", "deadline_during_mock": "assessment",
                     "invalid_citation": "validation", "rate_limit": "assessment"}
    for root in roots:
        assert root["id"] == root["trace_id"]
        nodes = [run for run in runs if run.get("parent_run_id") == root["id"]]
        assert [node["outputs"]["sequence"] for node in nodes] == list(range(1, len(nodes) + 1))
        assert all(node["trace_id"] == root["id"] for node in nodes)
        assert all(node["dotted_order"].startswith(root["dotted_order"] + ".") for node in nodes)
        fixture = root["outputs"]["fixture"]
        if fixture in failure_nodes:
            assert [node["name"] for node in nodes
                    if node["outputs"]["outcome"] == root["outputs"]["outcome"]] == [failure_nodes[fixture]]
        if fixture == "caller_cancelled":
            assert [node["name"] for node in nodes] == ["eligibility", "assessment"]
            assert root["outputs"]["dispatches"] == 1


def test_unapproved_destination_fails_before_capture(config):
    config.write_text(config.read_text().replace("eu.api.smith.langchain.com", "example.invalid"))
    with pytest.raises(ValueError, match="Expected the Phase 12.4 EU agent settings"):
        experiment.rehearse(config)


def test_transport_rejects_added_fields():
    endpoint = experiment.DESTINATION["LANGSMITH_ENDPOINT"]
    with experiment.LocalTransport(endpoint) as session:
        session.expected = {"inputs": {}}
        request = requests.Request("POST", session.url, data=b'{"inputs":{},"extra":{"canary":true}}',
                                   headers={"x-api-key": experiment.LOCAL_KEY}).prepare()
        with pytest.raises(ValueError, match="permitted projection"):
            session.send(request)
        assert not session.records


@pytest.mark.parametrize(("fault", "error"), [
    ("timeout", requests.ReadTimeout), ("429", utils.LangSmithRateLimitError),
])
def test_serialization_stops_on_first_simulated_failure(config, monkeypatch, fault, error):
    async def capture():
        traces = []
        for _ in range(experiment.MAX_TRACES):
            root = experiment.Span("phase12_4_workflow")
            root.finish("completed")
            traces.append((root,))
        return traces

    attempts = 0
    checked_send = experiment.LocalTransport.send

    def failed_send(self, request, **kwargs):
        nonlocal attempts
        attempts += 1
        response = checked_send(self, request, **kwargs)
        if fault == "timeout":
            raise requests.ReadTimeout("simulated offline timeout")
        response.status_code = 429
        return response

    monkeypatch.setattr(experiment, "_capture", capture)
    monkeypatch.setattr(experiment.LocalTransport, "send", failed_send)
    with pytest.raises(error):
        experiment.rehearse(config)
    assert attempts == 1
