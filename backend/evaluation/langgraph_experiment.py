"""Compare direct Judge replay with a small, socket-denied StateGraph."""

import argparse
import asyncio
from dataclasses import dataclass
from hashlib import sha256
import json
import resource
import socket
import sys
from time import perf_counter
from typing import Literal, TypedDict
from unittest.mock import patch

from langsmith import tracing_context

from app.embeddings.preflight import length_statistics
from app.ingestion.chunking import canonical
from evaluation import judge


MAX_STEPS = 8
DEADLINE_SECONDS = 1.0
MAX_ADDED_P95_MS = 10.0
PACKET_SHA = "1" * 64
RUBRIC = {
    "applicability": "pass", "completeness": "pass", "suggested_tests": "not_assessable",
    "clarification": "not_assessable", "status": "pass",
}
REFERENCE = judge.ReferenceSet.model_validate({
    "schema_version": 1, "split": "development", "cases": [
        {"case_id": key, "outcome": "verified", "packed_coverage": "complete",
         "packet_sha256": PACKET_SHA, "rubric": RUBRIC,
         "claims": [{"label": "full", "cited_passage_ids": ["E1.P1"]}]}
        for key in ("C01", "C02")
    ] + [
        {"case_id": "C03", "outcome": "verification_rejected", "packed_coverage": "unknown"},
        {"case_id": "C04", "outcome": "unavailable", "packed_coverage": "unknown"},
    ],
})
REFERENCE_SHA = sha256(canonical(REFERENCE.model_dump())).hexdigest()
RECORD = {"case_id": "C01", "packet_sha256": PACKET_SHA, "rubric": RUBRIC,
          "findings": [{"claim_index": 1, "label": "full", "passage_ids": ["E1.P1"]}]}

StopReason = Literal[
    "unknown_case", "case_ineligible", "packet_mismatch", "assessment_missing",
    "provider_rate_limited", "deadline", "wrong_assessment_case", "invalid_assessment",
]


@dataclass(frozen=True)
class Fixture:
    name: str
    expected_stop: StopReason | None = None
    expected_dispatches: int = 0
    valid: int = 0
    invalid: int = 0
    case_id: str = "C01"
    packet_sha: str = PACKET_SHA
    source: Literal["recorded", "mock"] = "mock"
    reply: Literal["ok", "missing", "foreign_citation", "wrong_case", "rate_limit", "blocked"] = "ok"
    deadline: float = DEADLINE_SECONDS


FIXTURES = (
    Fixture("recorded_success", valid=1, source="recorded"),
    Fixture("mock_success", expected_dispatches=1, valid=1),
    Fixture("rejected_case", "case_ineligible", case_id="C03"),
    Fixture("unavailable_case", "case_ineligible", case_id="C04"),
    Fixture("unknown_case", "unknown_case", case_id="C99"),
    Fixture("packet_digest_drift", "packet_mismatch", packet_sha="0" * 64),
    Fixture("missing_record", "assessment_missing", source="recorded", reply="missing"),
    Fixture("invalid_citation", "invalid_assessment", expected_dispatches=1, invalid=1, reply="foreign_citation"),
    Fixture("wrong_assessment_case", "wrong_assessment_case", expected_dispatches=1, reply="wrong_case"),
    Fixture("rate_limit", "provider_rate_limited", expected_dispatches=1, reply="rate_limit"),
    Fixture("expired_at_admission", "deadline", deadline=0.0),
    Fixture("deadline_during_mock", "deadline", expected_dispatches=1, reply="blocked", deadline=0.1),
)


class State(TypedDict):
    fixture: Fixture
    deadline: float
    path: tuple[str, ...]
    dispatches: int
    stop: StopReason | None
    row: dict | None
    score: dict | None


def _initial(fixture: Fixture) -> State:
    return {"fixture": fixture, "deadline": asyncio.get_running_loop().time() + fixture.deadline,
            "path": (), "dispatches": 0, "stop": None, "row": None, "score": None}


def _expired(state: State) -> bool:
    return asyncio.get_running_loop().time() >= state["deadline"]


async def eligibility(state: State) -> dict:
    update = {"path": (*state["path"], "eligibility")}
    fixture = state["fixture"]
    if _expired(state):
        return {**update, "stop": "deadline"}
    case = next((case for case in REFERENCE.cases if case.case_id == fixture.case_id), None)
    if case is None:
        return {**update, "stop": "unknown_case"}
    if case.outcome != "verified":
        return {**update, "stop": "case_ineligible"}
    if fixture.packet_sha != case.packet_sha256:
        return {**update, "stop": "packet_mismatch"}
    return update


async def assessment(state: State) -> dict:
    update = {"path": (*state["path"], "assessment")}
    if _expired(state):
        return {**update, "stop": "deadline"}
    fixture = state["fixture"]
    update["dispatches"] = state["dispatches"] + int(fixture.source == "mock")
    if fixture.reply == "missing":
        return {**update, "stop": "assessment_missing"}
    if fixture.reply == "rate_limit":
        return {**update, "stop": "provider_rate_limited"}
    if fixture.reply == "blocked":
        try:
            async with asyncio.timeout_at(state["deadline"]):
                await asyncio.Future()
        except TimeoutError:
            return {**update, "stop": "deadline"}
    row = RECORD
    if fixture.reply == "foreign_citation":
        row = {**RECORD, "findings": [{**RECORD["findings"][0], "passage_ids": ["E2.P1"]}]}
    elif fixture.reply == "wrong_case":
        row = {**RECORD, "case_id": "C02"}
    return {**update, "row": row}


async def validation(state: State) -> dict:
    update = {"path": (*state["path"], "validation")}
    if _expired(state):
        return {**update, "stop": "deadline", "row": None}
    row = state["row"]
    if row["case_id"] != state["fixture"].case_id:
        return {**update, "stop": "wrong_assessment_case", "row": None}
    case = next(case for case in REFERENCE.cases if case.case_id == row["case_id"])
    try:
        judge._checked_assessment(case, row)
    except ValueError:
        # Keep a row bound to this case so the existing scorer counts it as invalid.
        return {**update, "stop": "invalid_assessment"}
    return update


async def stop(state: State) -> dict:
    return {"path": (*state["path"], "stop")}


async def report(state: State) -> dict:
    recorded = judge.RecordedAssessments(schema_version=1, reference_sha256=REFERENCE_SHA,
                                         assessments=[] if state["row"] is None else [state["row"]])
    return {"path": (*state["path"], "report"), "score": judge.score(REFERENCE, recorded)}


async def direct(fixture: Fixture) -> State:
    state = _initial(fixture)
    state.update(await eligibility(state))
    if state["stop"] is None:
        state.update(await assessment(state))
    if state["stop"] is None:
        state.update(await validation(state))
    if state["stop"] is not None:
        state.update(await stop(state))
    state.update(await report(state))
    return state


def _route(state: State) -> Literal["continue", "stop"]:
    return "stop" if state["stop"] is not None else "continue"


def _graph(wrap_node=None):
    from langgraph.graph import END, START, StateGraph

    builder = StateGraph(State)
    for node in (eligibility, assessment, validation, stop, report):
        builder.add_node(node.__name__, node if wrap_node is None else wrap_node(node))
    builder.add_edge(START, "eligibility")
    for node, successor in (("eligibility", "assessment"), ("assessment", "validation"), ("validation", "report")):
        builder.add_conditional_edges(node, _route, {"continue": successor, "stop": "stop"})
    builder.add_edge("stop", "report")
    builder.add_edge("report", END)
    compiled = builder.compile()

    async def run(fixture: Fixture) -> State:
        return await compiled.ainvoke(_initial(fixture), {"recursion_limit": MAX_STEPS})

    return run


async def _prove_cycle_stops() -> int:
    from langgraph.errors import GraphRecursionError
    from langgraph.graph import START, StateGraph

    class Counter(TypedDict):
        steps: int

    runs = 0

    async def tick(state: Counter) -> Counter:
        nonlocal runs
        runs += 1
        return {"steps": state["steps"] + 1}

    graph = StateGraph(Counter)
    graph.add_node("tick", tick)
    graph.add_edge(START, "tick")
    graph.add_edge("tick", "tick")
    try:
        await graph.compile().ainvoke({"steps": 0}, {"recursion_limit": MAX_STEPS})
    except GraphRecursionError:
        if runs != MAX_STEPS:
            raise AssertionError(f"cycle executed {runs} nodes")
        return runs
    raise AssertionError("cycle did not hit the graph limit")


def _check_fixture(fixture: Fixture, state: State) -> None:
    score = state["score"]
    expected = (fixture.expected_stop, fixture.expected_dispatches, fixture.valid, fixture.invalid,
                2 - fixture.valid - fixture.invalid)
    actual = (state["stop"], state["dispatches"], score["valid"], score["invalid"], score["unrun"])
    path = state["path"]
    if (actual != expected or not 1 <= len(path) <= MAX_STEPS or path[-1] != "report"
            or ("stop" in path) != (fixture.expected_stop is not None)
            or "assessment" not in path and fixture.expected_dispatches):
        raise AssertionError(f"{fixture.name}: wrong outcome, dispatch count or terminal path")


async def experiment(engine: str, repetitions: int) -> dict:
    runners = {"direct": direct} if engine != "graph" else {}
    if engine != "direct":
        started = perf_counter()
        runners["graph"] = _graph()
        setup_ms = (perf_counter() - started) * 1000
    else:
        setup_ms = None
    outcomes = {}
    for fixture in FIXTURES:
        states = [await run(fixture) for run in runners.values()]
        for state in states:
            _check_fixture(fixture, state)
        compared = ("path", "stop", "dispatches", "row", "score")
        if any(any(state[key] != states[0][key] for key in compared) for state in states):
            raise AssertionError(f"{fixture.name}: orchestration parity failed")
        state = states[0]
        outcomes[fixture.name] = {**{key: state[key] for key in ("path", "stop", "dispatches")},
                                  **{key: state["score"][key] for key in ("valid", "invalid", "unrun")}}

    timings = {name: [] for name in runners}
    for index in range(repetitions):
        # Alternate order to distribute scheduling and host-load variance.
        ordered = tuple(runners.items())[::1 if index % 2 == 0 else -1]
        for fixture in FIXTURES:
            if fixture.reply == "blocked":
                continue  # Exclude the deliberately awaited deadline from orchestration timing.
            for name, run in ordered:
                started = perf_counter()
                await run(fixture)
                timings[name].append((perf_counter() - started) * 1000)
    measured = {name: length_statistics(samples) for name, samples in timings.items()}
    peak_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024 ** (2 if sys.platform == "darwin" else 1))
    added_p95 = measured["graph"]["p95"] - measured["direct"]["p95"] if engine == "compare" else None
    return {"engine": engine, "outcomes": outcomes, "parity": True if engine == "compare" else None,
            "deadline_seconds": DEADLINE_SECONDS, "graph_step_limit": MAX_STEPS,
            "cycle_guard_steps": await _prove_cycle_stops() if "graph" in runners else None,
            "timing_ms": measured, "added_p95_ms": added_p95,
            "latency_gate_passed": added_p95 <= MAX_ADDED_P95_MS if added_p95 is not None else None,
            "graph_import_and_compile_ms": setup_ms, "peak_rss_mib": peak_rss}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine", choices=("compare", "direct", "graph"), default="compare")
    parser.add_argument("--repetitions", type=int, default=100)
    args = parser.parse_args(argv)
    if not 1 <= args.repetitions <= 1000:
        parser.error("--repetitions must be between 1 and 1000")
    attempts = 0

    def deny(*args, **kwargs):
        nonlocal attempts
        attempts += 1
        raise RuntimeError("network_disabled_for_offline_experiment")

    with (patch.object(socket.socket, "connect", deny), patch.object(socket.socket, "connect_ex", deny),
          patch.object(socket, "getaddrinfo", deny), tracing_context(enabled=False)):
        result = asyncio.run(experiment(args.engine, args.repetitions))
    if attempts:
        raise AssertionError("network attempt in offline experiment")
    print(json.dumps({**result, "network_attempts": attempts}, allow_nan=False, sort_keys=True))
    return int(result["latency_gate_passed"] is False)


if __name__ == "__main__":
    raise SystemExit(main())
