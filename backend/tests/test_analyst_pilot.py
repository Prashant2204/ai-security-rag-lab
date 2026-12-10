"""Verify the frozen Analyst experiment without any provider network path."""

import asyncio
import json

import httpx
import pytest

from app.api.analyst_explanation import apply_explanation, explanation_request
from app.generation import provider
from evaluation import analyst_pilot as pilot
from evaluation.analyst_pilot_cases import holdout


def test_frozen_plan_replays_and_keeps_stop_results(tmp_path, deny_network, synthetic_rag_tokenizer):
    digest = pilot._freeze(tmp_path)
    plan = pilot._load(tmp_path, digest)
    result = asyncio.run(pilot._rehearse(plan, tmp_path))
    assert result["passed"] and result["attempts"] == result["valid_pairs"] == 8
    assert result["local_controls"] == 4 and result["holdout_cases"] == 12
    assert result["grades"]["candidate"]["factual"] == 12
    assert result["grades"]["candidate"]["missing_data"] == result["missing_data_cases"] == 3
    assert result["usefulness"]["improved"] > 0 and result["usefulness"]["regressed"] == 0
    assert result["stop_controls"]["wire_drift"]["attempts"] == 1
    assert result["stop_controls"]["rate_limit"]["attempts"] == 2
    assert result["stop_controls"]["reported_budget"]["stop"] == "reported_budget_violation"


def test_refuses_changed_lock_and_baseline(tmp_path, deny_network, synthetic_rag_tokenizer):
    digest = pilot._freeze(tmp_path)
    with pytest.raises(pilot.Stop, match="approval_lock_mismatch"):
        pilot._load(tmp_path, "0" * 64)
    with pytest.raises(pilot.Stop, match="frozen_holdout_exists"):
        pilot._freeze(tmp_path)
    baseline = tmp_path / "frozen-v1/baseline.json"
    baseline.write_bytes(baseline.read_bytes() + b" ")
    with pytest.raises(pilot.Stop, match="baseline_drift"):
        pilot._load(tmp_path, digest)


@pytest.mark.parametrize(("fault", "error"), [
    ("pacing", "pacing_violation"), ("attempts", "run_budget_exhausted"),
    ("reserved", "run_budget_exhausted"), ("reported", "run_budget_exhausted"),
])
def test_admission_guards_stop_before_dispatch(fault, error, deny_network, synthetic_rag_tokenizer):
    data = holdout()
    prepared, _ = pilot._prepare(data)["A01"]
    wire = explanation_request(prepared)
    request = httpx.Request("POST", provider.CHAT_COMPLETIONS_URL,
                            headers={"Accept-Encoding": "identity"}, content=json.dumps(wire).encode())
    state = {"attempts": 0, "reserved": 0, "reported": {"total_tokens": 0}}
    if fault == "attempts":
        state["attempts"] = 12
    elif fault == "reserved":
        state["reserved"] = pilot.LIMITS["run_reserved"]
    elif fault == "reported":
        state["reported"]["total_tokens"] = pilot.LIMITS["run_reported"]

    def forbidden(*args):
        pytest.fail("unadmitted request reached dispatch or journal")

    guarded = pilot.LockedTransport(httpx.MockTransport(forbidden), state, lambda: 74.999, forbidden)
    guarded.last_start = 0 if fault == "pacing" else None
    guarded.row = {"state": "planned"}
    guarded.wire = wire
    guarded.expected = pilot._measure(request, wire)
    with pytest.raises(pilot.Stop, match=error):
        asyncio.run(guarded.handle_async_request(request))
    assert guarded.row["state"] == "planned"


def test_factual_but_weak_priorities_do_not_get_usefulness_credit(deny_network):
    data = holdout()
    case = next(row for row in data["cases"] if row["case_id"] == "A02")
    prepared, _ = pilot._prepare(data)["A02"]
    weak = apply_explanation(prepared, '{"checks":["profile_tail","profile_packing"],"comparison":null}')
    grade = pilot._grade(case, prepared, weak)
    assert grade["factual"]
    assert not grade["contextual"] and not grade["priority_match"] and grade["usefulness"] == 0
