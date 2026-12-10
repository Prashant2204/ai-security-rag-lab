"""Rehearse LangSmith trace serialization for the isolated synthetic graph."""

import asyncio
from contextlib import suppress
from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import socket
from time import perf_counter_ns
from unittest.mock import patch
from uuid import uuid4

from dotenv import dotenv_values
from langsmith import Client, agent_address, tracing_context
import requests
from urllib3.util.retry import Retry

from evaluation.langgraph_experiment import FIXTURES, _check_fixture, _graph, direct


CONFIG = Path(__file__).resolve().parents[2] / "data/evaluation/phase12-4-langgraph/.env.langsmith"
DESTINATION = {
    "LANGSMITH_ENDPOINT": "https://eu.api.smith.langchain.com",
    "LANGSMITH_AGENT_ID": "ai-security-rag-lab-experiment",
    "LANGSMITH_AGENT_ENVIRONMENT": "local",
}
LOCAL_KEY = "offline-rehearsal"
MAX_TRACES = 12
MAX_RECORDS = 72
MAX_RECORD_BYTES = 2 * 1024
MAX_JSON_BYTES = 144 * 1024


def _destination(path: Path) -> dict:
    if not path.is_file() or dotenv_values(path, interpolate=False) != DESTINATION:
        raise ValueError("Expected the Phase 12.4 EU agent settings in .env.langsmith")
    return DESTINATION


@dataclass
class Span:
    name: str
    id: str = field(default_factory=lambda: str(uuid4()))
    start_time: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    started_ns: int = field(default_factory=perf_counter_ns)
    outputs: dict = field(default_factory=dict)

    def finish(self, outcome: str, **counters):
        self.outputs = {
            "outcome": outcome, "duration_us": (perf_counter_ns() - self.started_ns) // 1_000,
            **counters,
        }

    def record(self, root, address: str) -> dict:
        segment = self.start_time.strftime("%Y%m%dT%H%M%S%fZ") + self.id
        end_time = self.start_time + timedelta(microseconds=self.outputs["duration_us"])
        if root is self:
            hierarchy = {"dotted_order": segment}
        else:
            root_segment = root.start_time.strftime("%Y%m%dT%H%M%S%fZ") + root.id
            hierarchy = {"dotted_order": f"{root_segment}.{segment}", "parent_run_id": root.id}
        return {
            "id": self.id, "trace_id": root.id, "name": self.name, "run_type": "chain",
            "address": address, "inputs": {}, "outputs": self.outputs,
            "start_time": self.start_time.isoformat(), "end_time": end_time.isoformat(), **hierarchy,
        }


async def _cancel_at_assessment(run, fixture, entered: asyncio.Event):
    task = asyncio.create_task(run(fixture))
    try:
        await asyncio.wait_for(entered.wait(), timeout=1.0)
    finally:
        task.cancel()
        with suppress(asyncio.CancelledError):
            await task
    if not task.cancelled():
        raise AssertionError("Synthetic cancellation did not propagate")


async def _capture() -> list:
    fixtures = [fixture for fixture in FIXTURES if fixture.name != "unavailable_case"]
    blocked = next(fixture for fixture in fixtures if fixture.name == "deadline_during_mock")
    cancelled = replace(blocked, name="caller_cancelled", deadline=2.0)
    traces = []
    children = []
    entered = asyncio.Event()

    def wrap(node):
        async def traced(state):
            span = Span(node.__name__)
            children.append(span)
            sequence = len(children)
            if node.__name__ == "assessment" and state["fixture"] is cancelled:
                entered.set()
            try:
                update = await node(state)
            except asyncio.CancelledError:
                span.finish("caller_cancelled", sequence=sequence, dispatches=1)
                raise
            span.finish(
                update.get("stop") or "completed", sequence=sequence,
                dispatches=update.get("dispatches", state["dispatches"]),
            )
            return update
        return traced

    run = _graph(wrap)
    for fixture in (*fixtures, cancelled):
        children = []
        root = Span("phase12_4_workflow")
        if fixture is cancelled:
            await _cancel_at_assessment(run, fixture, entered)
            root.finish("caller_cancelled", fixture=fixture.name, dispatches=1, sequence=0)
            if ([span.name for span in children] != ["eligibility", "assessment"]
                    or children[-1].outputs["outcome"] != "caller_cancelled"):
                raise AssertionError("Cancellation trace did not stop at assessment")
        else:
            state = await run(fixture)
            counts = {key: state["score"][key] for key in ("valid", "invalid", "unrun")}
            root.finish(state["stop"] or "completed", fixture=fixture.name, sequence=0,
                        dispatches=state["dispatches"], **counts)
            _check_fixture(fixture, state)
            baseline = await direct(fixture)
            comparable = ("path", "stop", "dispatches", "row", "score")
            if any(state[key] != baseline[key] for key in comparable):
                raise AssertionError("Tracing changed the fixture result")
            if tuple(span.name for span in children) != state["path"]:
                raise AssertionError("Recorded node order differs from workflow path")
        traces.append((root, *children))
    return traces


class LocalTransport(requests.Session):
    """Validate prepared SDK writes and keep their JSON bodies in memory."""

    def __init__(self, endpoint: str):
        super().__init__()
        self.trust_env = False
        self.url = f"{endpoint}/runs"
        self.expected = None
        self.records = []
        self.total_bytes = 0
        self.max_record_bytes = 0

    def send(self, request, **kwargs):
        if (request.method != "POST" or request.url != self.url
                or request.headers.get("x-api-key") != LOCAL_KEY
                or any(name in request.headers for name in ("authorization", "cookie", "x-tenant-id"))):
            raise ValueError("Unexpected trace request destination or authentication")
        body = request.body
        if (not isinstance(body, bytes) or len(body) > MAX_RECORD_BYTES
                or len(self.records) >= MAX_RECORDS or self.total_bytes + len(body) > MAX_JSON_BYTES):
            raise ValueError("Trace rehearsal exceeded its serialized budget")
        record = json.loads(body)
        if self.expected is None or record != self.expected:
            raise ValueError("Serialized trace does not match the permitted projection")
        self.expected = None
        self.records.append(record)
        self.total_bytes += len(body)
        self.max_record_bytes = max(self.max_record_bytes, len(body))
        response = requests.Response()
        response.status_code = 201
        response.request = request
        response._content = b"{}"
        return response


def _serialize(traces, settings, session: LocalTransport):
    if len(traces) != MAX_TRACES or sum(map(len, traces)) > MAX_RECORDS:
        raise ValueError("Unexpected number of synthetic traces or runs")
    agent_id, environment = (settings["LANGSMITH_AGENT_ID"], settings["LANGSMITH_AGENT_ENVIRONMENT"])
    address = agent_address(agent_id, environment)
    client = Client(api_url=settings["LANGSMITH_ENDPOINT"], api_key=LOCAL_KEY,
                    session=session, auto_batch_tracing=False, omit_traced_runtime_info=True,
                    info={"version": "0.0.0"}, retry_config=Retry(total=0),
                    tracing_mode="langsmith", tracing_sampling_rate=1.0,
                    profile_config_path=os.devnull)
    for root, *children in traces:
        for span in (root, *children):
            record = span.record(root, f"lrn:agents/{agent_id}/environments/{environment}")
            session.expected = record
            client.create_run(**{**record, "address": address})
            if session.expected is not None:
                raise AssertionError("SDK did not write the prepared record to the local transport")


def rehearse(config: Path = CONFIG) -> dict:
    settings = _destination(config)
    attempts = 0

    def deny(*args, **kwargs):
        nonlocal attempts
        attempts += 1
        raise RuntimeError("network_disabled_for_offline_experiment")

    env = {key: value for key, value in os.environ.items()
           if key != "GROQ_API_KEY" and not key.startswith(("LANGSMITH_", "LANGCHAIN_", "OTEL_"))}
    env.update(settings, LANGSMITH_TRACING="false", LANGCHAIN_TRACING_V2="false",
               LANGSMITH_CONFIG_FILE=os.devnull, LOCAL_LIVE_INFERENCE_ENABLED="false")
    with (patch.dict(os.environ, env, clear=True), patch.object(socket.socket, "connect", deny),
          patch.object(socket.socket, "connect_ex", deny), patch.object(socket, "getaddrinfo", deny),
          tracing_context(enabled=False), LocalTransport(settings["LANGSMITH_ENDPOINT"]) as session):
        traces = asyncio.run(_capture())
        _serialize(traces, settings, session)
    if attempts:
        raise AssertionError("Network attempt in offline tracing rehearsal")
    return {
        "destination": settings, "exported": False, "network_attempts": attempts,
        "trace_count": len(traces), "run_count": len(session.records),
        "json_bytes": session.total_bytes, "max_record_bytes": session.max_record_bytes,
        "runs": session.records,
    }


if __name__ == "__main__":
    print(json.dumps(rehearse(), allow_nan=False, sort_keys=True))
