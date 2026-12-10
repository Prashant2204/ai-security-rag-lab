"""Exercise the local review packet and recorded/mock assessment contracts."""

import asyncio
from copy import deepcopy
import json

import httpx
from langchain_core.messages import HumanMessage
import pytest

from app.generation import prompts, provider
from app.ingestion.chunking import canonical
from evaluation import judge
from evaluation.baseline import digest
from support import QUESTION, SETTINGS, completion, response_for


@pytest.fixture
def packed_turn(demo, synthetic_rag_tokenizer):
    store, records, pages, policy = demo
    prepared = prompts.prepare_request(store, QUESTION, SETTINGS, authorized_sources=policy)
    prepared = prompts.select_passages(prepared, SETTINGS)
    payload = json.loads(prepared["messages"][1].content)
    transport = httpx.MockTransport(lambda request: completion(response_for(payload)))
    response = asyncio.run(provider.generate_structured(prepared["messages"], SETTINGS,
                                                        mock_transport=transport, interactive=True))
    return prepared, response, records, pages, policy


def build_packet(turn):
    prepared, response, records, pages, policy = turn
    return judge.build_review_packet(prepared, response, records, pages, SETTINGS,
                                    case_id="C01", authorized_sources=policy)


@pytest.fixture
def replay(packed_turn):
    packet = build_packet(packed_turn)
    packet_sha256 = digest(canonical(packet))
    passage_id = packet["claims"][0]["citations"][0]["passage_id"]
    rubric = {"applicability": "pass", "completeness": "pass", "suggested_tests": "not_assessable",
              "clarification": "not_assessable", "status": "pass"}
    case = {"case_id": "C01", "outcome": "verified", "packed_coverage": "complete", "packet_sha256": packet_sha256,
            "claims": [{"label": "full", "cited_passage_ids": [passage_id]}], "rubric": rubric}
    mock = {"case_id": "C01", "packet_sha256": packet_sha256, "rubric": rubric,
            "findings": [{"claim_index": 1, "label": "full", "passage_ids": [passage_id]}]}
    return case, mock


def run_score(cases, predictions):
    reference = judge.ReferenceSet.model_validate({"schema_version": 1, "split": "development", "cases": cases})
    batch = judge.RecordedAssessments(schema_version=1, reference_sha256="f" * 64, assessments=predictions)
    return judge.score(reference, batch)


def test_packet_binds_exact_packed_context_to_original_citations(packed_turn):
    prepared, _, _, pages, _ = packed_turn
    packet = build_packet(packed_turn)
    packed = json.loads(prepared["messages"][1].content)
    assert packet["packed_evidence"] == packed["evidence"]
    assert packet["question"] == QUESTION and packet["history"] == []
    citation = packet["claims"][0]["citations"][0]
    span = citation["source_spans"][0]
    assert citation["passage_id"] in prepared["manifest"]
    assert citation["excerpt"] == pages[citation["source_id"], span["pdf_page_number"]][span["start"]:span["end"]]
    assert digest(canonical(packet)) == digest(canonical(build_packet(packed_turn)))


@pytest.mark.parametrize("drift", ["packed_text", "manifest", "source_policy", "output_citation", "output_privacy",
                                   "response_contract"])
def test_packet_uses_existing_provenance_and_security_guards(packed_turn, drift):
    prepared, response, records, pages, policy = packed_turn
    if drift == "packed_text":
        payload = json.loads(prepared["messages"][1].content)
        payload["evidence"][0]["passages"][0]["text"] = "Changed original passage."
        prepared["messages"][1] = HumanMessage(content=json.dumps(payload))
    if drift == "manifest":
        prepared["manifest"] = prepared["manifest"] | {"E1.P900"}
    if drift == "source_policy":
        policy = frozenset()
    if drift == "output_citation":
        response.claims[0].citations[0].passage_id = "E1.P900"
    if drift == "output_privacy":
        response.claims[0].text = "Contact synthetic-qa@example.org for details."
    if drift == "response_contract":
        response._metrics = {}
    with pytest.raises(provider.GenerationError):
        build_packet((prepared, response, records, pages, policy))


def test_score_keeps_case_and_claim_denominators_and_critical_dimensions(replay):
    seed, mock = replay
    cases, predictions = [], []
    for index, label in enumerate(judge.LABELS):
        case, recorded = deepcopy(seed), deepcopy(mock)
        case["case_id"] = recorded["case_id"] = f"C{index + 1}"
        case["claims"][0].update(label=label, critical=label == "contradicted")
        recorded["findings"][0]["label"] = label
        cases.append(case)
        predictions.append(recorded)
    cases[-1]["critical_applicability"] = True
    cases[-1]["rubric"]["applicability"] = "fail"
    predictions[-1]["rubric"]["applicability"] = "fail"
    cases.extend([{"case_id": "C05", "outcome": "verification_rejected", "packed_coverage": "unknown"},
                  {"case_id": "C06", "outcome": "unavailable", "packed_coverage": "incomplete"}])
    report = run_score(cases, predictions)
    assert report["case_outcomes"] == {"verified": 4, "verification_rejected": 1, "unavailable": 1}
    assert report["claim_macro_f1"] == 1 and report["answer_rubric_matches"] == 4
    assert report["defects_flagged"] == report["defects_total"] == 3
    assert report["critical_total"] == 2 and report["critical_missed"] == 0

    predictions[0]["rubric"]["applicability"] = "not_assessable"
    predictions[1]["findings"][0]["passage_ids"] = ["E1.P900"]
    predictions[2]["findings"][0]["label"] = "full"
    report = run_score(cases, predictions[:-1])
    assert (report["valid"], report["invalid"], report["unrun"]) == (2, 1, 1)
    assert report["claim_macro_f1"] == pytest.approx((2 / 3) / 4)
    assert report["defects_flagged"] == 0 and report["defects_total"] == 3
    assert report["answer_rubric_matches"] == 1 and report["critical_missed"] == 2
    assert report["claim_confusion"]["partial"]["invalid"] == 1
    assert report["claim_confusion"]["contradicted"]["unrun"] == 1


@pytest.mark.parametrize("change", ["wrong_packet", "duplicate_claim", "missing_claim", "free_text", "missing_support"])
def test_bad_assessments_are_scored_as_invalid(replay, change):
    case, mock = replay
    if change == "wrong_packet":
        mock["packet_sha256"] = "0" * 64
    if change == "duplicate_claim":
        mock["findings"] *= 2
    if change == "missing_claim":
        mock["findings"].clear()
    if change == "free_text":
        mock["explanation"] = "PRIVATE_SYNTHETIC_PROBE"
    if change == "missing_support":
        mock["findings"][0]["passage_ids"] = []
    report = run_score([case], [mock])
    assert report["invalid"] == 1 and report["claim_confusion"]["full"]["invalid"] == 1
    assert "PRIVATE_SYNTHETIC_PROBE" not in json.dumps(report)


def test_zero_claim_status_can_be_scored_and_duplicate_predictions_reject(replay):
    case, mock = replay
    case["claims"], mock["findings"] = [], []
    report = run_score([case], [mock])
    assert report["answer_rubric_matches"] == 1 and report["claim_macro_f1"] is None
    with pytest.raises(ValueError, match="unexpected_or_duplicate_assessment"):
        run_score([case], [mock, mock])


def test_cli_binds_the_reference_digest(replay, tmp_path, capsys):
    case, mock = replay
    reference = tmp_path / "reference.json"
    reference.write_bytes(canonical({"schema_version": 1, "split": "holdout", "cases": [case]}))
    expected = digest(reference.read_bytes())
    predictions = tmp_path / "assessments.json"
    predictions.write_bytes(canonical({"schema_version": 1, "reference_sha256": expected, "assessments": [mock]}))
    args = ["--reference", str(reference), "--sha256", expected, "--assessments", str(predictions)]
    assert judge.main(args) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["valid"] == 1 and report["assessments_sha256"] == digest(predictions.read_bytes())
    reference.write_bytes(reference.read_bytes() + b"\n")
    assert judge.main(args) == 1
    assert json.loads(capsys.readouterr().out) == {"error": "invalid_judge_replay"}
