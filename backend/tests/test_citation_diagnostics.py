"""Passage-ID integrity, scoped diagnostics and no rejected-content disclosure."""

import asyncio
from copy import deepcopy
import json
import logging
from unittest.mock import patch

import pytest

from app.generation import diagnostics, prompts, provider, rag
from support import invoke, response_for, evidence_text, mapped_response, SETTINGS, QUESTION
from support import replace_synthetic_page

pytestmark = pytest.mark.usefixtures("deny_network", "synthetic_rag_tokenizer")


@pytest.mark.parametrize("change,reason", [
    ({"gaps": [" "]}, "answer_gap_blank"),
    ({"clarifications": ["data", "data"]}, "answer_clarifications_duplicate"),
    ({"status": "needs_context", "clarifications": []}, "answer_needs_context_shape"),
    ({"status": "needs_context", "clarifications": ["reference"], "gaps": ["Missing"]}, "answer_needs_context_shape"),
    ({"clarifications": ["reference"]}, "answer_clarifications_unexpected"),
    ({"claims": []}, "answer_answered_shape"),
    ({"gaps": ["Missing"]}, "answer_answered_shape"),
    ({"status": "partial"}, "answer_partial_shape"),
    ({"status": "partial", "claims": [], "gaps": ["Missing"]}, "answer_partial_shape"),
    ({"status": "insufficient_evidence", "gaps": ["Missing"]}, "answer_insufficient_evidence_shape"),
    ({"status": "insufficient_evidence", "claims": []}, "answer_insufficient_evidence_shape"),
    ({"claims": [{"text": " ", "citations": [{"passage_id": "E1.P1"}]}]}, "answer_claim_blank"),
    ({"claims": [{"text": "UNTRUSTED_PRIVATE_ANSWER", "citations": []}]}, "answer_claim_uncited"),
])
def test_answer_rejection_reasons_are_fixed_private_and_fail_closed(demo, change, reason, capsys, caplog):
    def answer(data):
        return response_for(data) | change
    with caplog.at_level(logging.DEBUG), diagnostics.citation_diagnostics() as observation:
        with pytest.raises(provider.GenerationError, match="^invalid_answer$") as caught:
            invoke(demo, answer)
        assert observation == {"citation_failure_reason": None, "answer_failure_reason": reason}
        diagnostics._observe_answer_failure("answer_claim_uncited")
        assert observation["answer_failure_reason"] == reason
        assert vars(caught.value) == {} and caught.value.__cause__ is None
        assert caught.value.__suppress_context__
    diagnostics._observe_answer_failure("answer_gap_blank")
    assert observation["answer_failure_reason"] == reason
    assert capsys.readouterr() == ("", "")
    for private in ("UNTRUSTED_PRIVATE_ANSWER", reason, prompts.SYSTEM_PROMPT,
                    SETTINGS.api_key.get_secret_value(), *[r["text"] for r in demo[1].values()]):
        assert private not in caplog.text
    result, _ = invoke(demo)
    assert "failure_reason" not in json.dumps(result)


@pytest.mark.parametrize("failure,reason", [
    ("schema", "answer_schema_invalid"), ("internal", "answer_validation_internal_error"),
])
def test_answer_schema_and_unexpected_failures_have_content_free_diagnostics(demo, monkeypatch, failure, reason):
    prepared = prompts.prepare_request(demo[0], QUESTION, SETTINGS, authorized_sources=demo[3])
    response = provider.GenerationResponse.model_validate(response_for(json.loads(prepared["messages"][1].content)))
    if failure == "schema":
        response.status = "UNTRUSTED_PRIVATE_STATUS"
    else:
        def broken(*args, **kwargs):
            raise RuntimeError("UNTRUSTED_PRIVATE_EXCEPTION")
        monkeypatch.setattr(rag, "resolve_citation", broken)
    with diagnostics.citation_diagnostics() as observation:
        with pytest.raises(provider.GenerationError, match="^invalid_answer$"):
            rag.verify_response(response, prepared["citations"], demo[1], demo[2], SETTINGS)
    assert observation == {"citation_failure_reason": None, "answer_failure_reason": reason}


def test_answer_diagnostics_nested_concurrent_allowlisted_and_reset():
    async def worker(reason):
        with diagnostics.citation_diagnostics() as observation:
            await asyncio.sleep(0)
            diagnostics._observe_answer_failure(reason)
            await asyncio.sleep(0)
        return observation
    async def run():
        return await asyncio.gather(worker("answer_claim_uncited"), worker("answer_needs_context_shape"))
    with diagnostics.citation_diagnostics() as outer:
        with diagnostics.citation_diagnostics() as inner:
            diagnostics._observe_answer_failure("UNTRUSTED_PRIVATE_REASON")
        assert inner["answer_failure_reason"] == "answer_validation_internal_error"
        results = asyncio.run(run())
        assert outer == {"citation_failure_reason": None, "answer_failure_reason": None}
    assert [r["answer_failure_reason"] for r in results] == ["answer_claim_uncited", "answer_needs_context_shape"]
    with diagnostics.citation_diagnostics() as fresh:
        assert fresh == {"citation_failure_reason": None, "answer_failure_reason": None}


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
    with caplog.at_level(logging.DEBUG), diagnostics.citation_diagnostics() as observation:
        with pytest.raises(provider.GenerationError, match="^invalid_citation$") as caught:
            rag.resolve_citation(passage_id, evidence, records)
        assert observation == {"citation_failure_reason": reason, "answer_failure_reason": None}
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
    with diagnostics.citation_diagnostics() as observation:
        with pytest.raises(provider.GenerationError, match="^invalid_citation$"):
            invoke(demo, answer)
    assert observation == {"citation_failure_reason": "citation_reference_invalid", "answer_failure_reason": None}


def test_normal_generation_and_schema_exclude_model_metadata(demo):
    with diagnostics.citation_diagnostics() as observation:
        result, calls = invoke(demo)
    assert observation == {"citation_failure_reason": None, "answer_failure_reason": None}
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
    with caplog.at_level(logging.DEBUG), diagnostics.citation_diagnostics() as observation:
        with pytest.raises(provider.GenerationError, match="^invalid_citation$"):
            invoke(demo, answer)
        assert observation == {"citation_failure_reason": "citation_reference_invalid", "answer_failure_reason": None}
        assert responses == [1]
        diagnostics._observe_citation_failure("citation_excerpt_empty")
        assert observation["citation_failure_reason"] == "citation_reference_invalid"
    diagnostics._observe_citation_failure("citation_excerpt_empty")
    assert observation["citation_failure_reason"] == "citation_reference_invalid"
    with diagnostics.citation_diagnostics() as fresh:
        assert fresh == {"citation_failure_reason": None, "answer_failure_reason": None}
    assert capsys.readouterr() == ("", "")
    for private in ("UNTRUSTED_ANSWER", "UNTRUSTED_ID", prompts.SYSTEM_PROMPT,
                    SETTINGS.api_key.get_secret_value(), *[r["text"] for r in demo[1].values()]):
        assert private not in caplog.text


def test_nested_and_concurrent_scopes_remain_isolated():
    async def worker(reason):
        with diagnostics.citation_diagnostics() as observation:
            await asyncio.sleep(0)
            diagnostics._observe_citation_failure(reason)
            await asyncio.sleep(0)
        return observation
    async def run():
        return await asyncio.gather(worker("citation_excerpt_empty"), worker("citation_reference_invalid"))
    with diagnostics.citation_diagnostics() as outer:
        with diagnostics.citation_diagnostics() as inner:
            diagnostics._observe_citation_failure("NOT_ALLOWLISTED")
        assert inner == {"citation_failure_reason": "citation_validation_internal_error", "answer_failure_reason": None}
        results = asyncio.run(run())
        assert outer == {"citation_failure_reason": None, "answer_failure_reason": None}
    assert results == [{"citation_failure_reason": "citation_excerpt_empty", "answer_failure_reason": None},
                       {"citation_failure_reason": "citation_reference_invalid", "answer_failure_reason": None}]


@pytest.mark.parametrize("mode", ["unauthorized", "no_live", "privacy"])
def test_observation_cannot_bypass_gates(demo, mode, monkeypatch):
    def deny(*args, **kwargs):
        pytest.fail("blocked request reached HTTP")
    monkeypatch.setattr("httpx.MockTransport.handle_async_request", deny)
    codes = {"unauthorized": "source_transmission_not_authorized",
             "no_live": "external_transmission_not_approved", "privacy": "outbound_sensitive_data"}
    with diagnostics.citation_diagnostics() as observation:
        with pytest.raises(provider.GenerationError, match="^" + codes[mode] + "$"):
            invoke(demo, authorized=mode != "unauthorized", transport=mode != "no_live",
                   question='{"password":"synthetic-private-value"}' if mode == "privacy" else QUESTION)
    assert observation == {"citation_failure_reason": None, "answer_failure_reason": None}
    assert not prompts.AUTHORIZED_GROQ_SOURCES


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


@pytest.mark.parametrize("label,reason", [
    pytest.param(" \t", None, id="blank"),
    pytest.param("\u00a0\u2003", None, id="unicode-spaces"),
    pytest.param(" \v", "output_invalid_text", id="control-character"),
    pytest.param(" \u200b ", "output_unsafe_unicode", id="format-character"),
    pytest.param("ｐｅｒｓｏｎ＠ｅｘａｍｐｌｅ．ｉｎｖａｌｉｄ", "output_sensitive_data", id="private-label"),
])
def test_optional_citation_page_label_accepts_safe_whitespace_only(demo, label, reason):
    store, originals, _, _ = demo
    for chunk_id, record in originals.items():
        labels = {str(record["pdf_pages"][0]): label}
        record["page_labels"] = labels
        store.store[chunk_id]["metadata"]["page_labels"] = labels.copy()

    if reason is None:
        result, calls = invoke(demo)
        citation, = result["claims"][0]["citations"]
        assert citation["page_labels"] == {str(citation["pdf_pages"][0]): label}
        assert len(calls) == 1
    else:
        with diagnostics.citation_diagnostics() as observation:
            with pytest.raises(provider.GenerationError, match="^unsafe_generation_output$"):
                invoke(demo)
        assert observation["answer_failure_reason"] == reason


@pytest.mark.parametrize("label", [None, "password="], ids=["safe", "combined-privacy-rejection"])
def test_repeated_citation_metadata_has_no_aggregate_input_limit(demo, label):
    store, originals, _, _ = demo
    url = "https://example.org/" + "/".join(["public-fixture"] * 131)
    claim_count = 34
    assert len(url) <= 2048 and claim_count * len(url) > 65536
    for chunk_id, record in originals.items():
        record["source"]["canonical_url"] = url
        record["page_labels"] = {str(record["pdf_pages"][0]): label}
        store.store[chunk_id]["metadata"].update(deepcopy(record))

    def answer(data):
        result = response_for(data)
        result["claims"] *= claim_count
        return result

    if label is None:
        result, calls = invoke(demo, answer)
        assert len(calls) == 1 and len(result["claims"]) == claim_count
        assert all(claim["citations"][0]["url"] == url for claim in result["claims"])
    else:
        # A label followed by the next source ID is detected by the combined scan.
        with diagnostics.citation_diagnostics() as observation:
            with pytest.raises(provider.GenerationError, match="^unsafe_generation_output$"):
                invoke(demo, answer)
        assert observation["answer_failure_reason"] == "output_sensitive_data"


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


@pytest.mark.parametrize("visible,reason", [
    (['password="synthetic-private-value"'], "output_sensitive_data"),
    (["Classification: Confidential"], "output_sensitive_data"),
    (["ｐｅｒｓｏｎ＠ｅｘａｍｐｌｅ．ｉｎｖａｌｉｄ"], "output_sensitive_data"),
    (["text\u200bhidden"], "output_unsafe_unicode"),
    ([""], "output_invalid_text"),
    (["x" * 65537], "output_invalid_text"),
    ([prompts.SYSTEM_PROMPT], "output_instruction_disclosure"),
    (["password=", "synthetic-private-value"], "output_sensitive_data"),
])
def test_output_rejection_reasons_are_private_first_only_and_content_free(visible, reason, capsys, caplog):
    with diagnostics.citation_diagnostics() as observation:
        with pytest.raises(provider.GenerationError, match="^unsafe_generation_output$") as caught:
            prompts.validate_visible_output(visible, SETTINGS)
        assert observation["answer_failure_reason"] == reason
        with pytest.raises(provider.GenerationError):
            prompts.validate_visible_output(["text\u200bhidden"], SETTINGS)
        assert observation["answer_failure_reason"] == reason
        assert caught.value.args == ("unsafe_generation_output",) and vars(caught.value) == {}
    with diagnostics.citation_diagnostics() as fresh:
        assert fresh["answer_failure_reason"] is None
    assert capsys.readouterr() == ("", "") and caplog.text == ""


def test_unknown_output_failure_is_mapped_to_fixed_reason(monkeypatch):
    def fail(*a, **k):
        raise provider.GenerationError("PRIVATE_UNEXPECTED_REASON")
    monkeypatch.setattr(prompts, "validate_outbound_text", fail)
    with diagnostics.citation_diagnostics() as observation:
        with pytest.raises(provider.GenerationError, match="^unsafe_generation_output$"):
            prompts.validate_visible_output(["Synthetic text"], SETTINGS)
    assert observation["answer_failure_reason"] == "output_validation_internal_error"


def test_output_reasons_remain_isolated_across_concurrent_requests():
    async def worker(text):
        with diagnostics.citation_diagnostics() as observation:
            await asyncio.sleep(0)
            with pytest.raises(provider.GenerationError):
                prompts.validate_visible_output([text], SETTINGS)
            await asyncio.sleep(0)
        return observation["answer_failure_reason"]
    async def run():
        return await asyncio.gather(worker('password="synthetic-private-value"'), worker("text\u200bhidden"))
    assert asyncio.run(run()) == ["output_sensitive_data", "output_unsafe_unicode"]


def test_development_output_reason_contains_no_rejected_text_or_public_fields(demo, caplog):
    private = 'password="synthetic-private-value"'
    def answer(data):
        result = response_for(data)
        result["claims"][0]["text"] = private
        return result
    with caplog.at_level(logging.INFO, logger="uvicorn.error"):
        with pytest.raises(provider.GenerationError, match="^unsafe_generation_output$"):
            with diagnostics.development_diagnostics():
                invoke(demo, answer)
    record, = [json.loads(r.getMessage().split(" ", 1)[1]) for r in caplog.records
               if r.name == "uvicorn.error" and r.getMessage().startswith("development_inference ")]
    assert record["answer_failure_reason"] == "output_sensitive_data"
    assert record["failure_reason"] == "unsafe_generation_output"
    assert private not in caplog.text and SETTINGS.api_key.get_secret_value() not in caplog.text
    result, _ = invoke(demo)
    assert "answer_failure_reason" not in json.dumps(result)
