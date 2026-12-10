"""Score recorded judge assessments offline against a frozen reviewer reference."""

import argparse
from collections import Counter
import json
from pathlib import Path
from typing import Annotated, Literal, get_args

from pydantic import Field, TypeAdapter, ValidationError, model_validator

from app.api.schemas import Hash, QuestionResponse, StrictModel
from app.generation import prompts, provider, rag
from app.ingestion.pdf import ExtractionError, read_bounded
from evaluation.baseline import digest


CaseId = Annotated[str, Field(pattern=r"^[A-Za-z0-9_-]{1,32}$")]
PassageId = Annotated[str, Field(pattern=r"^E[1-5]\.P[1-9][0-9]{0,3}$")]
Passages = Annotated[list[PassageId], Field(max_length=128)]
Support = Literal["full", "partial", "unsupported", "contradicted"]
Grade = Literal["pass", "partial", "fail", "not_assessable"]
LABELS = get_args(Support)
DEFECTS = LABELS[1:]
MAX_FILE_BYTES = 1024 * 1024
MAX_CASES = 128


class Rubric(StrictModel):
    applicability: Grade
    completeness: Grade
    suggested_tests: Grade
    clarification: Grade
    status: Grade


class ClaimReference(StrictModel):
    label: Support
    cited_passage_ids: Passages = Field(min_length=1)
    critical: bool = False


class ReviewCase(StrictModel):
    case_id: CaseId
    outcome: Literal["verified", "verification_rejected", "operational_failure", "unavailable"]
    packed_coverage: Literal["complete", "incomplete", "unknown"]
    packet_sha256: Hash | None = None
    claims: list[ClaimReference] = Field(default_factory=list, max_length=128)
    rubric: Rubric | None = None
    critical_applicability: bool = False

    @model_validator(mode="after")
    def reviewable(self):
        if self.outcome == "verified":
            if self.packet_sha256 is None or self.rubric is None:
                raise ValueError("missing_review_reference")
            if all(grade == "not_assessable" for grade in self.rubric.model_dump().values()):
                raise ValueError("missing_applicable_rubric")
            if self.critical_applicability and self.rubric.applicability != "fail":
                raise ValueError("invalid_critical_applicability")
        elif self.packet_sha256 is not None or self.rubric is not None or self.claims or self.critical_applicability:
            raise ValueError("unexpected_review_reference")
        if any((claim.critical and claim.label == "full") or
               len(set(claim.cited_passage_ids)) != len(claim.cited_passage_ids) for claim in self.claims):
            raise ValueError("invalid_claim_reference")
        return self


class ReferenceSet(StrictModel):
    schema_version: Literal[1]
    split: Literal["development", "holdout"]
    cases: list[ReviewCase] = Field(min_length=1, max_length=MAX_CASES)

    @model_validator(mode="after")
    def unique_cases(self):
        if len({case.case_id for case in self.cases}) != len(self.cases):
            raise ValueError("duplicate_reference_case")
        return self


class Finding(StrictModel):
    claim_index: int = Field(ge=1, le=128)
    label: Support
    passage_ids: Passages


class Assessment(StrictModel):
    case_id: CaseId
    packet_sha256: Hash
    findings: list[Finding] = Field(max_length=128)
    rubric: Rubric


class RecordedAssessments(StrictModel):
    schema_version: Literal[1]
    reference_sha256: Hash
    assessments: list[dict] = Field(max_length=MAX_CASES)


def build_review_packet(prepared, response, records, pages, settings, *, case_id,
                        authorized_sources=prompts.AUTHORIZED_GROQ_SOURCES) -> dict:
    """Use a captured packed turn and the existing verifier to prepare a private packet."""
    TypeAdapter(CaseId).validate_python(case_id, strict=True)
    payload = json.loads(prepared["messages"][1].content)
    manifest = prepared["manifest"]
    prompts.validate_conversation(payload["question"], payload.get("history"), settings)
    prompts.validate_outbound_text(prepared["messages"][1].content, settings, check_instructions=False)
    prompts.validate_source_policy(authorized_sources)
    rag.validate_evidence(prepared["citations"], records, pages, interactive=True)
    packed, seen, original_count = [], set(), 0
    for label, result in prepared["citations"].items():
        source = records[result["chunk_id"]]["source"]
        if (source["source_id"], source["version"], source["sha256"]) not in authorized_sources:
            raise provider.GenerationError("source_transmission_not_authorized")
        prompts.validate_evidence_text(result, settings)
        group = prompts.passage_evidence(label, result)
        original_count += len(group["passages"])
        group["passages"] = [passage for passage in group["passages"] if passage["id"] in manifest]
        if group["passages"]:
            packed.append(group)
            seen.update(passage["id"] for passage in group["passages"])
    limited = len(seen) < original_count
    if (not seen or seen != manifest or packed != payload["evidence"]
            or prepared["evidence_limited"] is not limited or payload["evidence_limited"] is not limited):
        raise provider.GenerationError("invalid_evidence_provenance")

    answer = rag.verify_response(response, prepared["citations"], records, pages, settings,
                                 allowed_passages=manifest)
    try:
        released = QuestionResponse.model_validate({**answer, "generation": response.metrics, "evidence_limited": limited})
    except ValidationError:
        raise provider.GenerationError("invalid_answer") from None
    return {"schema_version": 1, "case_id": case_id, "question": payload["question"],
            "history": payload.get("history", []), "packed_evidence": packed,
            **released.model_dump(exclude={"generation", "notice"})}


def _checked_assessment(case, row):
    assessment = Assessment.model_validate(row)
    findings = {finding.claim_index: finding for finding in assessment.findings}
    if (assessment.packet_sha256 != case.packet_sha256 or len(findings) != len(assessment.findings)
            or set(findings) != set(range(1, len(case.claims) + 1))):
        raise ValueError("assessment_does_not_match_case")
    for index, reference in enumerate(case.claims, 1):
        finding = findings[index]
        ids = set(finding.passage_ids)
        if (len(ids) != len(finding.passage_ids) or not ids <= set(reference.cited_passage_ids)
                or not ids and finding.label != "unsupported"):
            raise ValueError("invalid_assessment_citations")
    return assessment.rubric, findings


def score(reference: ReferenceSet, recorded: RecordedAssessments) -> dict:
    """Keep every verified case and claim in the denominator, even after an invalid result."""
    eligible = {case.case_id: case for case in reference.cases if case.outcome == "verified"}
    predictions = {}
    for row in recorded.assessments:
        case_id = row.get("case_id")
        if not isinstance(case_id, str) or case_id not in eligible or case_id in predictions:
            raise ValueError("unexpected_or_duplicate_assessment")
        predictions[case_id] = row

    counts = Counter()
    confusion = {label: Counter() for label in LABELS}
    dimensions = {name: Counter() for name in Rubric.model_fields}
    critical_missed = critical_total = 0
    for case_id, case in eligible.items():
        rubric, findings = None, {}
        state = "unrun"
        if case_id in predictions:
            try:
                rubric, findings = _checked_assessment(case, predictions[case_id])
                state = "valid"
            except ValueError:
                state = "invalid"
        counts[state] += 1
        applicable = {name: grade for name, grade in case.rubric.model_dump().items() if grade != "not_assessable"}
        observed_grades = {name: getattr(rubric, name) if rubric is not None else "not_assessable"
                           for name in applicable}
        gold_pass = set(applicable.values()) == {"pass"}
        judge_grades = set(observed_grades.values())
        counts["answer_matches"] += "not_assessable" not in judge_grades and (judge_grades == {"pass"}) == gold_pass
        for name, gold in applicable.items():
            dimensions[name]["assessable"] += 1
            dimensions[name]["matches"] += observed_grades[name] == gold
        if case.critical_applicability:
            critical_total += 1
            critical_missed += rubric is None or rubric.applicability != "fail"
        for index, gold in enumerate(case.claims, 1):
            finding = findings.get(index)
            observed = finding.label if finding is not None else state
            confusion[gold.label][observed] += 1
            if gold.critical:
                critical_total += 1
                critical_missed += observed != gold.label

    f1 = {}
    for label, row in confusion.items():
        actual = sum(row.values())
        predicted = sum(other[label] for other in confusion.values())
        f1[label] = 2 * row[label] / (actual + predicted) if actual else None
    return {"schema_version": 1, "reference_sha256": recorded.reference_sha256, "split": reference.split,
            "case_outcomes": dict(Counter(case.outcome for case in reference.cases)),
            "packed_coverage": dict(Counter(case.packed_coverage for case in reference.cases)),
            "verified_cases": len(eligible), "valid": counts["valid"], "invalid": counts["invalid"],
            "unrun": counts["unrun"], "answer_rubric_matches": counts["answer_matches"],
            "rubric_dimensions": {name: {"matches": row["matches"], "assessable": row["assessable"]}
                                  for name, row in dimensions.items()},
            "claim_confusion": {label: {result: row[result] for result in (*LABELS, "invalid", "unrun")}
                                for label, row in confusion.items()},
            "claim_macro_f1": sum(f1.values()) / len(LABELS) if all(v is not None for v in f1.values()) else None,
            "defects_flagged": sum(confusion[gold][result] for gold in DEFECTS for result in DEFECTS),
            "defects_total": sum(sum(confusion[gold].values()) for gold in DEFECTS),
            "full_claims_flagged": sum(confusion["full"][label] for label in DEFECTS),
            "full_claims_total": sum(confusion["full"].values()),
            "critical_missed": critical_missed, "critical_total": critical_total}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--sha256", required=True, help="frozen reference file digest")
    parser.add_argument("--assessments", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        content = read_bounded(args.reference, MAX_FILE_BYTES)
        assessment_bytes = read_bounded(args.assessments, MAX_FILE_BYTES)
        recorded = RecordedAssessments.model_validate_json(assessment_bytes)
        if digest(content) != args.sha256 or args.sha256 != recorded.reference_sha256:
            raise ValueError("reference_digest_mismatch")
        report = score(ReferenceSet.model_validate_json(content), recorded)
    except (OSError, ExtractionError, ValueError, RecursionError):
        print('{"error":"invalid_judge_replay"}')
        return 1
    report["assessments_sha256"] = digest(assessment_bytes)
    print(json.dumps(report, allow_nan=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
