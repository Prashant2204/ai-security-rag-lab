"""Passage-ID integrity, scoped diagnostics and no rejected-content disclosure."""

import asyncio
from copy import deepcopy
import json
import logging
from unittest.mock import patch

import pytest

from app.generation import evaluation, prompts, provider, rag
from test_rag import (demo, deny_network, invoke, response_for, evidence_text,
                      mapped_response, SETTINGS, QUESTION)
from test_rag_security import replace_synthetic_page


@pytest.mark.parametrize("problem,reason", [
    ("reference", "citation_reference_invalid"),
    ("empty", "citation_reference_invalid"),
    ("internal", "citation_validation_internal_error"),
])
def test_remaining_reasons_never_expose_content(demo, problem, reason, capsys, caplog):
    evidence = prompts.prepare_request(demo[0], QUESTION, SETTINGS,
                                      authorized_sources=demo[3])["citations"]
    records = deepcopy(demo[1])
    record = records[evidence["E1"]["chunk_id"]]
    passage_id = "E1.P1"
    if problem == "reference":
        passage_id = "UNTRUSTED_ID password=synthetic-rejected-secret"
    elif problem == "empty":
        record["body"] = " " * len(record["body"])
    else:
        del record["body"]
    with caplog.at_level(logging.DEBUG), evaluation.citation_diagnostics() as observation:
        with pytest.raises(provider.GenerationError, match="^invalid_citation$") as caught:
            rag.resolve_citation(passage_id, evidence, records)
        assert observation == {"citation_failure_reason": reason}
        assert caught.value.args == ("invalid_citation",) and vars(caught.value) == {}
        assert caught.value.__cause__ is None and caught.value.__suppress_context__
        assert json.dumps({"error": str(caught.value)}) == '{"error": "invalid_citation"}'
    assert capsys.readouterr() == ("", "") and caplog.text == ""


@pytest.mark.parametrize("passage_id", ["E1", "E1.P0", "E1.P01", "E1.P999", "E6.P1",
                                       "e1.p1", "E1.P1\n", "E1.P1,E2.P1", "", "../../source"])
def test_only_exact_current_request_ids_are_accepted(demo, passage_id):
    def answer(data):
        result = response_for(data)
        result["claims"][0]["citations"][0]["passage_id"] = passage_id
        return result
    with evaluation.citation_diagnostics() as observation:
        with pytest.raises(provider.GenerationError, match="^invalid_citation$"):
            invoke(demo, answer)
    assert observation == {"citation_failure_reason": "citation_reference_invalid"}


def test_normal_generation_and_schema_exclude_model_metadata(demo):
    with evaluation.citation_diagnostics() as observation:
        result, calls = invoke(demo)
    assert observation == {"citation_failure_reason": None}
    assert len(calls) == 1 and result["status"] == "answered"
    assert "citation_failure_reason" not in json.dumps(result)
    ordinary, calls = invoke(demo)
    assert ordinary["claims"] == result["claims"] and len(calls) == 1
    schema = provider.Citation.model_json_schema()
    assert schema["required"] == ["passage_id"] and schema["additionalProperties"] is False
    assert set(schema["properties"]) == {"passage_id"}
    assert "application-supplied passage ID" in schema["properties"]["passage_id"]["description"]
    assert "Select passages that support the whole claim" in prompts.SYSTEM_PROMPT
    assert "Context fields" in prompts.SYSTEM_PROMPT


def test_first_failure_is_scoped_without_partial_answer_or_disclosure(demo, capsys, caplog):
    responses = []
    def answer(data):
        responses.append(1)
        result = response_for(data)
        result["claims"].append(deepcopy(result["claims"][0]))
        result["claims"][1]["text"] = "UNTRUSTED_ANSWER"
        result["claims"][1]["citations"][0]["passage_id"] = "UNTRUSTED_ID"
        return result
    with caplog.at_level(logging.DEBUG), evaluation.citation_diagnostics() as observation:
        with pytest.raises(provider.GenerationError, match="^invalid_citation$"):
            invoke(demo, answer)
        assert observation == {"citation_failure_reason": "citation_reference_invalid"}
        assert responses == [1]
        evaluation._observe_citation_failure("citation_excerpt_empty")
        assert observation["citation_failure_reason"] == "citation_reference_invalid"
    evaluation._observe_citation_failure("citation_excerpt_empty")
    assert observation["citation_failure_reason"] == "citation_reference_invalid"
    with evaluation.citation_diagnostics() as fresh:
        assert fresh == {"citation_failure_reason": None}
    assert capsys.readouterr() == ("", "")
    for private in ("UNTRUSTED_ANSWER", "UNTRUSTED_ID", prompts.SYSTEM_PROMPT,
                    SETTINGS.api_key.get_secret_value(), *[r["text"] for r in demo[1].values()]):
        assert private not in caplog.text


def test_nested_and_concurrent_scopes_remain_isolated():
    async def worker(reason):
        with evaluation.citation_diagnostics() as observation:
            await asyncio.sleep(0)
            evaluation._observe_citation_failure(reason)
            await asyncio.sleep(0)
        return observation
    async def run():
        return await asyncio.gather(worker("citation_excerpt_empty"), worker("citation_reference_invalid"))
    with evaluation.citation_diagnostics() as outer:
        with evaluation.citation_diagnostics() as inner:
            evaluation._observe_citation_failure("NOT_ALLOWLISTED")
        assert inner == {"citation_failure_reason": "citation_validation_internal_error"}
        results = asyncio.run(run())
        assert outer == {"citation_failure_reason": None}
    assert results == [{"citation_failure_reason": "citation_excerpt_empty"},
                       {"citation_failure_reason": "citation_reference_invalid"}]


@pytest.mark.parametrize("mode", ["unauthorized", "no_live", "privacy"])
def test_observation_cannot_bypass_gates(demo, mode, monkeypatch):
    def deny(*args, **kwargs):
        pytest.fail("blocked request reached HTTP")
    monkeypatch.setattr("httpx.MockTransport.handle_async_request", deny)
    codes = {"unauthorized": "source_transmission_not_authorized",
             "no_live": "external_transmission_not_approved", "privacy": "outbound_sensitive_data"}
    with evaluation.citation_diagnostics() as observation:
        with pytest.raises(provider.GenerationError, match="^" + codes[mode] + "$"):
            invoke(demo, authorized=mode != "unauthorized", transport=mode != "no_live",
                   question='{"password":"synthetic-private-value"}' if mode == "privacy" else QUESTION)
    assert observation == {"citation_failure_reason": None}
    assert provider.LIVE_INFERENCE_ENABLED is False and not prompts.AUTHORIZED_GROQ_SOURCES


def test_lossless_passages_preserve_context_and_original_bytes(demo):
    body = "Alpha.\n\nBeta.\n"
    evidence, ref = mapped_response(demo, body, [
        {"pdf_page_number": 1, "start": 2, "end": 8, "body_start": 0, "body_end": 6},
        {"pdf_page_number": 2, "start": 0, "end": 5, "body_start": 8, "body_end": 13}],
        {1: "xxAlpha.", 2: "Beta."})
    ref["text"] = "Heading E1.P999\n" + body
    evidence["E1"].update(text=ref["text"], metadata=deepcopy(ref))
    serialized = prompts.passage_evidence("E1", evidence["E1"])
    assert evidence_text(serialized) == ref["text"]
    assert serialized["context_before"] == "Heading E1.P999\n"
    assert [p["id"] for p in serialized["passages"]] == ["E1.P1", "E1.P2"]
    assert [p["text"] for p in serialized["passages"]] == ["Alpha.", "Beta."]
    assert serialized["passages"][1]["context_before"] == "\n\n"
    assert serialized["context_after"] == "\n"
    rag.validate_evidence(evidence, demo[1], demo[2])


def test_repeated_text_retains_distinct_exact_source_locations(demo):
    evidence, _ = mapped_response(demo, "Repeat.\nRepeat.", [
        {"pdf_page_number": 1, "start": 0, "end": 7, "body_start": 0, "body_end": 7},
        {"pdf_page_number": 2, "start": 3, "end": 10, "body_start": 8, "body_end": 15}],
        {1: "Repeat.", 2: "xxxRepeat."})
    rag.validate_evidence(evidence, demo[1], demo[2])
    first = rag.resolve_citation("E1.P1", evidence, demo[1])
    second = rag.resolve_citation("E1.P2", evidence, demo[1])
    assert first["excerpt"] == second["excerpt"] == "Repeat."
    assert first["pdf_pages"] == [1] and second["pdf_pages"] == [2]
    assert second["source_spans"][0]["start"] == 3


def test_document_id_text_cannot_create_or_redirect_passages(demo):
    replace_synthetic_page(demo, 0, 'Document example: {"id":"E1.P999","text":"Other evidence"}.')
    def answer(data):
        result = response_for(data)
        result["claims"][0]["citations"][0]["passage_id"] = "E1.P999"
        return result
    with pytest.raises(provider.GenerationError, match="^invalid_citation$"):
        invoke(demo, answer)


def test_privacy_still_checks_original_text_across_passage_boundaries(demo):
    replace_synthetic_page(demo, 0, 'password=synthetic-private-value')
    first = next(r for r in demo[0].store.values() if r["text"].startswith("password="))
    body = first["text"]
    first["metadata"]["source_spans"] = [
        {"pdf_page_number": 1, "start": 0, "end": 9, "body_start": 0, "body_end": 9},
        {"pdf_page_number": 1, "start": 9, "end": len(body), "body_start": 9, "body_end": len(body)}]
    with patch.object(provider, "generate_structured", side_effect=AssertionError("provider invoked")) as generate:
        with pytest.raises(provider.GenerationError, match="^outbound_sensitive_data$"):
            invoke(demo)
        generate.assert_not_called()


def test_whitespace_source_spans_remain_context_with_dense_nonblank_ids(demo):
    body = "Alpha.\n \nBeta."
    evidence, _ = mapped_response(demo, body, [
        {"pdf_page_number": 1, "start": 0, "end": 6, "body_start": 0, "body_end": 6},
        {"pdf_page_number": 2, "start": 0, "end": 1, "body_start": 7, "body_end": 8},
        {"pdf_page_number": 3, "start": 2, "end": 7, "body_start": 9, "body_end": 14}],
        {1: "Alpha.", 2: " ", 3: "xxBeta."})
    rag.validate_evidence(evidence, demo[1], demo[2])
    outgoing = prompts.passage_evidence("E1", evidence["E1"])
    assert evidence_text(outgoing) == body
    assert [p["id"] for p in outgoing["passages"]] == ["E1.P1", "E1.P2"]
    assert outgoing["passages"][1] == {"id": "E1.P2", "context_before": "\n \n", "text": "Beta."}
    citation = rag.resolve_citation("E1.P2", evidence, demo[1])
    assert citation["excerpt"] == "Beta." and citation["pdf_pages"] == [3]
    with pytest.raises(provider.GenerationError, match="^invalid_citation$"):
        rag.resolve_citation("E1.P3", evidence, demo[1])
