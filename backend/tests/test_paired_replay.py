"""Exercise the local matched schedule, Judge scoring and stop accounting."""

import asyncio
import json
from pathlib import Path
import socket

import pytest

from evaluation import judge, paired
from evaluation.baseline import digest


FIXTURES = Path(__file__).with_name("fixtures")
REFERENCE = FIXTURES / "paired-reference.json"
SCRIPT = FIXTURES / "paired-script.json"
REFERENCE_SHA = digest(REFERENCE.read_bytes())
SCRIPT_SHA = digest(SCRIPT.read_bytes())


def run(data=None, **limits):
    reference = judge.ReferenceSet.model_validate_json(REFERENCE.read_bytes())
    script = paired.Script.model_validate(data if data is not None else json.loads(SCRIPT.read_bytes()))
    return asyncio.run(paired.compare(reference, REFERENCE_SHA, script, paired.Limits(**limits)))


def cli_args():
    return ["--reference", str(REFERENCE), "--sha256", REFERENCE_SHA,
            "--script", str(SCRIPT), "--script-sha256", SCRIPT_SHA]


def test_default_cli_uses_one_attempt_per_arm(capsys, monkeypatch):
    monkeypatch.setenv("LOCAL_LIVE_INFERENCE_ENABLED", "true")
    monkeypatch.setenv("GROQ_API_KEY", "synthetic-key-must-never-be-read")
    assert paired.main(cli_args()) == 0
    output = capsys.readouterr().out
    report = json.loads(output)
    assert report["status"] == "complete" and report["limits"]["repetitions"] == 1
    assert report["scheduled_attempts"] == report["attempts"] == report["valid_attempts"] == 4
    assert report["provider_calls"] == report["network_attempts"] == report["unexecuted_attempts"] == 0
    assert report["mock_dispatches"] == 2 and report["mock_reported_tokens_lower_bound"] == 200
    stable, variable, unavailable = report["cases"]
    assert stable["arms"]["baseline"]["consistent"] is None
    assert stable["runs"][0]["baseline"]["mock_usage"] is None
    assert variable["runs"][0]["candidate"]["mock_usage"]["total_tokens"] == 100
    assert unavailable["reference_outcome"] == "unavailable" and unavailable["runs"] == []
    assert report["ineligible_cases"] == 1 and "synthetic-key-must-never-be-read" not in output


def test_cli_reports_all_ineligible_cases_without_attempts(tmp_path, capsys, monkeypatch):
    frozen_reference = json.loads(REFERENCE.read_bytes())
    frozen_reference["cases"] = [case for case in frozen_reference["cases"] if case["outcome"] != "verified"]
    reference = tmp_path / "reference.json"
    reference.write_text(json.dumps(frozen_reference))
    reference_sha = digest(reference.read_bytes())
    script = tmp_path / "script.json"
    script.write_text(json.dumps({"schema_version": 1, "reference_sha256": reference_sha,
                                  "baseline": {}, "candidate": {}}))

    def forbidden(*args):
        pytest.fail("ineligible reference started an attempt")

    monkeypatch.setattr(paired, "_replay", forbidden)
    assert paired.main(["--reference", str(reference), "--sha256", reference_sha,
                        "--script", str(script), "--script-sha256", digest(script.read_bytes())]) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["status"] == "complete" and report["ineligible_cases"] == 1
    assert report["attempts"] == report["scheduled_attempts"] == report["unexecuted_attempts"] == 0
    assert report["provider_calls"] == report["network_attempts"] == 0
    assert [(case["reference_outcome"], case["runs"]) for case in report["cases"]] == [("unavailable", [])]


def test_exact_attempt_and_token_admission_limits_can_be_used():
    report = run(max_attempts=4, max_reserved_tokens=512, max_reported_tokens=356)
    assert report["status"] == "complete"
    assert report["attempts"] == report["valid_attempts"] == 4
    assert report["mock_reserved_tokens"] == 512
    assert report["mock_reported_tokens_lower_bound"] == 200


def test_repeated_output_comparison_preserves_pair_order_and_unknown_usage():
    report = run(repetitions=3)
    stable, variable, _ = report["cases"]
    assert report["attempts"] == report["valid_attempts"] == 12
    assert stable["matched_valid_pairs"] == variable["matched_valid_pairs"] == 3
    assert stable["arms"]["baseline"]["consistent"] and stable["arms"]["candidate"]["consistent"]
    assert stable["disagreement_repetitions"] == []
    assert variable["arms"]["baseline"]["consistent"] and not variable["arms"]["candidate"]["consistent"]
    assert variable["disagreement_repetitions"] == [2] and variable["uncompared_pairs"] == 0
    second = variable["runs"][1]
    assert second["candidate"]["ordinal"] < second["baseline"]["ordinal"]
    assert second["candidate"]["claim_matches"] == 0 and second["baseline"]["claim_matches"] == 1
    assert all(row["baseline"]["latency_ms"] >= 0 for row in variable["runs"])
    assert variable["runs"][2]["candidate"]["mock_usage"] is None
    assert report["mock_usage_observations"] == 5 and report["mock_reported_tokens_lower_bound"] == 510
    assert report["mock_reserved_tokens"] == 1536


@pytest.mark.parametrize(("limits", "reason"), [
    ({"max_attempts": 3}, "attempt_budget_exceeded"),
    ({"max_reserved_tokens": 511}, "reservation_budget_exceeded"),
    ({"repetitions": 4}, "insufficient_script_steps"),
])
def test_rejects_unschedulable_plans_before_any_attempt(limits, reason, monkeypatch):
    def forbidden(*args):
        pytest.fail("rejected plan started an attempt")

    monkeypatch.setattr(paired, "_replay", forbidden)
    with pytest.raises(paired.PlanError, match=f"^{reason}$"):
        run(**limits)


@pytest.mark.parametrize(("field", "reason"), [
    ("missing", "unmatched_cases"), ("packet", "packet_binding_mismatch"),
    ("reference", "reference_digest_mismatch"),
])
def test_plan_requires_same_cases_and_packet_bindings(field, reason):
    data = json.loads(SCRIPT.read_bytes())
    if field == "missing":
        data["candidate"].pop("variable")
    elif field == "packet":
        data["candidate"]["variable"][0]["assessment"]["packet_sha256"] = "0" * 64
    else:
        data["reference_sha256"] = "0" * 64
    with pytest.raises(paired.PlanError, match=f"^{reason}$"):
        run(data)


@pytest.mark.parametrize(("fault", "reason"), [
    ("rate_limit", "provider_rate_limited"),
    ("invalid", "invalid_assessment"),
    ("invalid_usage", "invalid_mock_usage"),
    ("reservation_overrun", "reported_budget_violation"),
])
def test_failed_attempt_stops_both_arms_without_retry(fault, reason):
    data = json.loads(SCRIPT.read_bytes())
    step = data["candidate"]["variable"][0]
    if fault == "rate_limit":
        step.pop("assessment")
        step.pop("mock_usage")
        step["mock_failure"] = "provider_rate_limited"
    elif fault == "invalid":
        step["assessment"]["private_field"] = "PRIVATE_SYNTHETIC_PROBE"
    elif fault == "invalid_usage":
        step["mock_usage"]["reasoning_tokens"] = 21
    else:
        step["mock_usage"].update(prompt_tokens=270, total_tokens=290)
    report = run(data, repetitions=2)
    assert report["stop_reason"] == reason and report["attempts"] == 4
    assert report["failed_attempts"] == 1 and report["unexecuted_attempts"] == 4
    variable = report["cases"][1]
    assert variable["runs"][0]["candidate"]["state"] == "failed"
    assert variable["runs"][1]["baseline"] == {"state": "unexecuted", "reason": reason}
    assert variable["matched_valid_pairs"] == 0 and variable["disagreement_repetitions"] == []
    assert "PRIVATE_SYNTHETIC_PROBE" not in json.dumps(report)


def test_reported_budget_stops_admission_before_the_next_mock():
    report = run(max_reported_tokens=300)
    assert report["stop_reason"] == "reported_budget_exhausted"
    assert report["attempts"] == 3 and report["mock_dispatches"] == 1
    assert report["failed_attempts"] == 0 and report["unexecuted_attempts"] == 1
    assert report["mock_reported_tokens_lower_bound"] == 100


def test_partial_token_usage_preserves_unknowns_and_counts_known_subsets():
    data = json.loads(SCRIPT.read_bytes())
    data["baseline"]["variable"][0]["mock_usage"].update(prompt_tokens=None, total_tokens=None, cached_tokens=14)
    report = run(data)
    usage = report["cases"][1]["runs"][0]["baseline"]["mock_usage"]
    assert usage["prompt_tokens"] is None and usage["total_tokens"] is None
    assert report["mock_reported_tokens_lower_bound"] == 134


@pytest.mark.parametrize(("total_tokens", "observations"), [(None, 1), (0, 2)])
def test_usage_observations_require_at_least_one_reported_count(total_tokens, observations):
    data = json.loads(SCRIPT.read_bytes())
    step = data["baseline"]["variable"][0]
    usage = dict.fromkeys(step["mock_usage"])
    usage["total_tokens"] = total_tokens
    step["mock_usage"] = usage
    report = run(data)
    assert report["cases"][1]["runs"][0]["baseline"]["mock_usage"] == usage
    assert report["mock_usage_observations"] == observations
    assert report["mock_reported_tokens_lower_bound"] == 100


def test_run_deadline_stops_pending_script(monkeypatch):
    async def blocked(step):
        await asyncio.Future()

    monkeypatch.setattr(paired, "_replay", blocked)
    report = run(deadline_ms=50)
    assert report["stop_reason"] == "deadline" and report["attempts"] == 1
    assert report["failed_attempts"] == 1 and report["unexecuted_attempts"] == 3


def test_offline_network_guard_counts_even_a_swallowed_attempt(monkeypatch):
    async def probe(step):
        with socket.socket() as connection:
            with pytest.raises(RuntimeError, match="network_blocked"):
                connection.connect(("127.0.0.1", 1))

    monkeypatch.setattr(paired, "_replay", probe)
    report = run()
    assert report["stop_reason"] == "network_blocked"
    assert report["network_attempts"] == report["attempts"] == 1 and report["provider_calls"] == 0
    assert report["failed_attempts"] == 1 and report["unexecuted_attempts"] == 3


@pytest.mark.parametrize("flag", ["--sha256", "--script-sha256"])
def test_cli_refuses_digest_drift(flag, capsys):
    args = cli_args()
    args[args.index(flag) + 1] = "0" * 64
    assert paired.main(args) == 1
    assert json.loads(capsys.readouterr().out) == {"error": "input_digest_mismatch"}


@pytest.mark.parametrize(("flag", "digest_flag", "member", "duplicate"), [
    ("--reference", "--sha256", b'"schema_version": 1',
     b'"schema_version": 2, "schema_version": 1'),
    ("--script", "--script-sha256", b'"applicability": "pass"',
     rb'"applicability": "fail", "\u0061pplicability": "pass"'),
], ids=("reference-root", "script-nested-escaped"))
def test_cli_refuses_duplicate_json_keys(flag, digest_flag, member, duplicate, tmp_path, capsys, monkeypatch):
    args = cli_args()
    path_index = args.index(flag) + 1
    original = Path(args[path_index])
    content = original.read_bytes()
    assert member in content
    edited = content.replace(member, duplicate, 1)
    fixture = tmp_path / original.name
    fixture.write_bytes(edited)
    args[path_index] = str(fixture)
    args[args.index(digest_flag) + 1] = digest(edited)

    def forbidden(*args):
        pytest.fail("duplicate input key started a replay")

    monkeypatch.setattr(paired, "_replay", forbidden)
    assert paired.main(args) == 1
    assert json.loads(capsys.readouterr().out) == {"error": "duplicate_json_key"}


@pytest.mark.parametrize(("flag", "value"), [
    ("--repetitions", "9"), ("--max-attempts", "65"), ("--deadline-ms", "30001"),
])
def test_cli_hard_caps_cannot_be_raised(flag, value, capsys):
    assert paired.main([*cli_args(), flag, value]) == 1
    assert json.loads(capsys.readouterr().out) == {"error": "invalid_paired_replay"}
