"""Rehearse matched repeated Judge evaluations using frozen offline scripts."""

import argparse
import asyncio
from collections import Counter
import json
from pathlib import Path
import socket
from typing import Annotated, Literal
from unittest.mock import patch

from pydantic import Field, model_validator

from app.api.common_schemas import StrictModel, Usage
from app.generation.budget import INTERACTIVE_REQUEST_TOKENS
from app.ingestion.chunking import canonical
from app.ingestion.pdf import ExtractionError, read_bounded
from evaluation import judge
from evaluation.baseline import digest


ARMS = ("baseline", "candidate")
MAX_REPETITIONS = 8
MAX_ATTEMPTS = 64
MAX_RUN_TOKENS = 48_000
MAX_DEADLINE_MS = 30_000


class PlanError(ValueError):
    """Fixed reason for refusing a plan before any attempt."""


class Stop(RuntimeError):
    """Fixed reason for stopping a scheduled run."""


class Limits(StrictModel):
    repetitions: int = Field(default=1, ge=1, le=MAX_REPETITIONS)
    max_attempts: int = Field(default=MAX_ATTEMPTS, ge=1, le=MAX_ATTEMPTS)
    max_reserved_tokens: int = Field(default=MAX_RUN_TOKENS, ge=0, le=MAX_RUN_TOKENS)
    max_reported_tokens: int = Field(default=MAX_RUN_TOKENS, ge=0, le=MAX_RUN_TOKENS)
    deadline_ms: int = Field(default=10_000, ge=1, le=MAX_DEADLINE_MS)


class Step(StrictModel):
    assessment: dict | None = None
    mock_failure: Literal["provider_rate_limited", "provider_failure"] | None = None
    mock_reserved_tokens: int = Field(default=0, ge=0, le=INTERACTIVE_REQUEST_TOKENS)
    mock_usage: Usage | None = None
    delay_ms: int = Field(default=0, ge=0, le=MAX_DEADLINE_MS)

    @model_validator(mode="after")
    def valid_step(self):
        if ((self.assessment is None) == (self.mock_failure is None)
                or not self.mock_reserved_tokens and (self.mock_failure is not None or self.mock_usage is not None)):
            raise ValueError("invalid_script_step")
        return self


Steps = Annotated[list[Step], Field(min_length=1, max_length=MAX_REPETITIONS)]
Arm = Annotated[dict[judge.CaseId, Steps], Field(max_length=judge.MAX_CASES)]


class Script(StrictModel):
    schema_version: Literal[1]
    reference_sha256: judge.Hash
    baseline: Arm
    candidate: Arm


def _schedule(reference: judge.ReferenceSet, reference_sha: str, script: Script, limits: Limits):
    eligible = {case.case_id: case for case in reference.cases if case.outcome == "verified"}
    arms = {name: getattr(script, name) for name in ARMS}
    if script.reference_sha256 != reference_sha:
        raise PlanError("reference_digest_mismatch")
    if any(arm.keys() != eligible.keys() for arm in arms.values()):
        raise PlanError("unmatched_cases")
    if len(eligible) * limits.repetitions * len(ARMS) > limits.max_attempts:
        raise PlanError("attempt_budget_exceeded")
    for arm in arms.values():
        for case_id, steps in arm.items():
            if len(steps) != 1 and len(steps) < limits.repetitions:
                raise PlanError("insufficient_script_steps")
            for step in steps:
                row = step.assessment
                if row is not None and (row.get("case_id") != case_id
                                        or row.get("packet_sha256") != eligible[case_id].packet_sha256):
                    raise PlanError("packet_binding_mismatch")
    schedule = []
    for repeat in range(limits.repetitions):
        order = ARMS if repeat % 2 == 0 else ARMS[::-1]
        for case_id, case in eligible.items():
            for arm in order:
                steps = arms[arm][case_id]
                schedule.append((case, repeat, arm, steps[0] if len(steps) == 1 else steps[repeat]))
    if sum(step.mock_reserved_tokens for _, _, _, step in schedule) > limits.max_reserved_tokens:
        raise PlanError("reservation_budget_exceeded")
    return schedule


async def _replay(step: Step) -> None:
    if step.delay_ms:
        await asyncio.sleep(step.delay_ms / 1000)


def _usage_lower_bound(usage: Usage | None) -> int:
    if usage is None:
        return 0
    parents = (usage.prompt_tokens, usage.completion_tokens)
    subsets = (usage.cached_tokens or 0, usage.reasoning_tokens or 0)
    if any(parent is not None and subset > parent for parent, subset in zip(parents, subsets, strict=True)):
        raise Stop("invalid_mock_usage")
    known = sum(parent if parent is not None else subset for parent, subset in zip(parents, subsets, strict=True))
    if usage.total_tokens is None:
        return known
    if (usage.total_tokens < known or None not in parents
            and usage.total_tokens != known):
        raise Stop("invalid_mock_usage")
    return usage.total_tokens


def _grade(case_reference, reference_sha, row):
    case = case_reference.cases[0]
    rubric, findings = judge._checked_assessment(case, row)
    assessment = {"rubric": rubric.model_dump(), "findings": [
        {"claim_index": index, "label": finding.label, "passage_ids": sorted(finding.passage_ids)}
        for index, finding in sorted(findings.items())]}
    recorded = judge.RecordedAssessments(schema_version=1, reference_sha256=reference_sha, assessments=[row])
    score = judge.score(case_reference, recorded)
    return {"rubric": assessment["rubric"],
            "assessment_sha256": digest(canonical(assessment)),
            "claim_matches": sum(score["claim_confusion"][label][label] for label in judge.LABELS),
            "claims": len(case.claims),
            "rubric_matches": score["rubric_dimensions"], "critical_missed": score["critical_missed"]}


def _case_report(case, runs, stop_reason):
    outcomes = {}
    disagreements = []
    compared = 0
    for arm in ARMS:
        rows = [run[arm] for run in runs]
        for row in rows:
            if row["state"] == "unexecuted":
                row["reason"] = stop_reason
        counts = Counter(row["state"] for row in rows)
        valid = [row["assessment_sha256"] for row in rows if row["state"] == "valid"]
        outcomes[arm] = {"valid": counts["valid"], "failed": counts["failed"], "unexecuted": counts["unexecuted"],
                         "distinct_valid_outcomes": len(set(valid)),
                         "consistent": len(set(valid)) == 1 if len(valid) >= 2 else None}
    for run in runs:
        left, right = (run[arm] for arm in ARMS)
        if left["state"] == right["state"] == "valid":
            compared += 1
            if left["assessment_sha256"] != right["assessment_sha256"]:
                disagreements.append(run["repetition"])
    return {"case_id": case.case_id, "reference_outcome": case.outcome, "arms": outcomes, "runs": runs,
            "matched_valid_pairs": compared, "disagreement_repetitions": disagreements,
            "uncompared_pairs": len(runs) - compared}


async def compare(reference: judge.ReferenceSet, reference_sha: str, script: Script, limits: Limits) -> dict:
    schedule = _schedule(reference, reference_sha, script, limits)
    cases = {case.case_id: [
        {"repetition": i + 1, **{arm: {"state": "unexecuted"} for arm in ARMS}}
        for i in range(limits.repetitions)] for case in reference.cases if case.outcome == "verified"}
    single_cases = {case.case_id: reference.model_copy(update={"cases": [case]})
                    for case in reference.cases if case.case_id in cases}
    attempts = failures = mock_dispatches = reserved = reported = usage_observations = network_attempts = 0
    stop_reason = None
    clock = asyncio.get_running_loop().time
    deadline = clock() + limits.deadline_ms / 1000

    def deny_network(*args, **kwargs):
        nonlocal network_attempts
        network_attempts += 1
        raise Stop("network_blocked")

    with (patch.object(socket.socket, "connect", deny_network), patch.object(socket.socket, "connect_ex", deny_network),
          patch.object(socket.socket, "sendto", deny_network), patch.object(socket, "getaddrinfo", deny_network)):
        for case, repeat, arm, step in schedule:
            started = clock()
            if started >= deadline:
                stop_reason = "deadline"
                break
            if reported + step.mock_reserved_tokens > limits.max_reported_tokens:
                stop_reason = "reported_budget_exhausted"
                break
            attempts += 1
            mock_dispatches += int(step.mock_reserved_tokens > 0)
            reserved += step.mock_reserved_tokens
            row = cases[case.case_id][repeat][arm]
            row.update(ordinal=attempts, mock_reserved_tokens=step.mock_reserved_tokens or None,
                       mock_usage=None)
            try:
                async with asyncio.timeout_at(deadline):
                    await _replay(step)
                if network_attempts:
                    raise Stop("network_blocked")
                if clock() >= deadline:
                    raise Stop("deadline")
                usage = _usage_lower_bound(step.mock_usage)
                reported += usage
                if step.mock_usage is not None:
                    usage_fields = step.mock_usage.model_dump()
                    row["mock_usage"] = usage_fields
                    if any(count is not None for count in usage_fields.values()):
                        usage_observations += 1
                if usage > step.mock_reserved_tokens or reported > limits.max_reported_tokens:
                    raise Stop("reported_budget_violation")
                if step.mock_failure:
                    raise Stop(step.mock_failure)
                result = _grade(single_cases[case.case_id], reference_sha, step.assessment)
                if clock() >= deadline:
                    raise Stop("deadline")
                row.update(state="valid", **result)
            except TimeoutError:
                stop_reason = "deadline"
            except Stop as error:
                stop_reason = str(error)
            except ValueError:
                stop_reason = "invalid_assessment"
            except Exception:
                stop_reason = "execution_failed"
            finally:
                row["latency_ms"] = round((clock() - started) * 1000, 3)
            if stop_reason:
                failures += 1
                row.update(state="failed", reason=stop_reason)
                break

    reports = [_case_report(case, cases.get(case.case_id, []), stop_reason) for case in reference.cases]
    return {"schema_version": 1, "mode": "offline_scripted_judge", "status": "stopped" if stop_reason else "complete",
            "stop_reason": stop_reason, "reference_sha256": reference_sha, "limits": limits.model_dump(),
            "scheduled_attempts": len(schedule), "attempts": attempts, "valid_attempts": attempts - failures,
            "failed_attempts": failures,
            "unexecuted_attempts": len(schedule) - attempts, "ineligible_cases": len(reference.cases) - len(cases),
            "provider_calls": 0, "network_attempts": network_attempts, "mock_dispatches": mock_dispatches,
            "mock_reserved_tokens": reserved, "mock_reported_tokens_lower_bound": reported,
            "mock_usage_observations": usage_observations, "cases": reports}


def _unique_json_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise PlanError("duplicate_json_key")
    return obj


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", required=True, type=Path)
    parser.add_argument("--sha256", required=True, help="frozen Judge reference file digest")
    parser.add_argument("--script", required=True, type=Path)
    parser.add_argument("--script-sha256", required=True)
    for name in Limits.model_fields:
        parser.add_argument("--" + name.replace("_", "-"), type=int, default=argparse.SUPPRESS)
    args = vars(parser.parse_args(argv))
    try:
        reference = read_bounded(args.pop("reference"), judge.MAX_FILE_BYTES)
        script = read_bounded(args.pop("script"), judge.MAX_FILE_BYTES)
        reference_sha, script_sha = args.pop("sha256"), args.pop("script_sha256")
        if digest(reference) != reference_sha or digest(script) != script_sha:
            raise PlanError("input_digest_mismatch")
        reference_data = json.loads(reference.decode("utf-8"), object_pairs_hook=_unique_json_object)
        script_data = json.loads(script.decode("utf-8"), object_pairs_hook=_unique_json_object)
        result = asyncio.run(compare(judge.ReferenceSet.model_validate(reference_data), reference_sha,
                                     Script.model_validate(script_data), Limits.model_validate(args)))
    except PlanError as error:
        print(json.dumps({"error": str(error)}))
        return 1
    except (OSError, ExtractionError, ValueError, RecursionError):
        print('{"error":"invalid_paired_replay"}')
        return 1
    print(json.dumps({**result, "script_sha256": script_sha}, allow_nan=False, sort_keys=True))
    return int(result["status"] == "stopped")


if __name__ == "__main__":
    raise SystemExit(main())
