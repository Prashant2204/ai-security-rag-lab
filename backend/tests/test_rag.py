"""Mock-only complete RAG, original page mapping, all-or-nothing answers and CLI."""

from copy import deepcopy
import json

import httpx
import pytest

from app.generation import __main__ as cli, budget, provider, rag
from support import SETTINGS, QUESTION, DemoEmbeddings, response_for, invoke, mapped_response, replace_synthetic_page

pytestmark = pytest.mark.usefixtures("deny_network", "synthetic_rag_tokenizer")


def test_complete_pipeline_one_query_one_call_and_trusted_citations(demo):
    store, records, pages, _ = demo
    before = deepcopy(store.store)
    result, calls = invoke(demo)
    assert result["status"] == "answered" and result["notice"] is None
    assert len(calls) == 1 and store.embedding.queries == [QUESTION]
    assert store.embedding.document_calls == 1 and store.store == before
    citation = result["claims"][0]["citations"][0]
    ref = records[citation["chunk_id"]]
    assert citation["url"] == ref["source"]["canonical_url"]
    assert citation["edition"] == ref["source"]["version"]
    assert citation["document_sha256"] == ref["source"]["sha256"]
    assert citation["pdf_pages"] == ref["pdf_pages"]
    assert citation["page_labels"] == {str(n): None for n in ref["pdf_pages"]}
    for span in citation["source_spans"]:
        assert pages[citation["source_id"], span["pdf_page_number"]][span["start"]:span["end"]] == (
            citation["excerpt"][span["excerpt_start"]:span["excerpt_end"]])


@pytest.mark.parametrize("status", ["partial", "insufficient_evidence"])
def test_gap_text_cannot_bypass_claim_citation_checks(demo, status):
    def answer(data):
        result = response_for(data)
        result.update(status=status, gaps=["UNCITED_MODEL_ASSERTION"])
        if status == "insufficient_evidence":
            result["claims"] = []
        return result
    result, calls = invoke(demo, answer)
    assert result["status"] == status and result["notice"]
    assert "UNCITED_MODEL_ASSERTION" not in json.dumps(result)
    assert len(calls) == 1


@pytest.mark.parametrize("change", [
    lambda r: r["claims"][0]["citations"].clear(),
    lambda r: r["claims"][0].update(text=" "),
    lambda r: r.update(claims=[]),
    lambda r: r.update(gaps=["missing"]),
    lambda r: r.update(status="partial"),
    lambda r: r.update(status="insufficient_evidence", gaps=["missing"]),
    lambda r: r.update(status="insufficient_evidence", claims=[]),
])
def test_uncited_or_inconsistent_answers_fail_without_partial_output(demo, change):
    def answer(data):
        result = response_for(data)
        change(result)
        return result
    with pytest.raises(provider.GenerationError, match="^invalid_answer$"):
        invoke(demo, answer)


@pytest.mark.parametrize("change,code", [
    (lambda c: c.update(passage_id="E999.P1"), "invalid_citation"),
    (lambda c: c.update(passage_id="E1.P999"), "invalid_citation"),
    (lambda c: c.update(passage_id=" "), "invalid_citation"),
    (lambda c: c.update(excerpt="fabricated private excerpt"), "invalid_generation_response"),
    (lambda c: c.update(url="https://untrusted.invalid"), "invalid_generation_response"),
])
def test_unknown_passages_and_model_quotations_or_urls_are_rejected(demo, change, code):
    def answer(data):
        result = response_for(data)
        change(result["claims"][0]["citations"][0])
        return result
    with pytest.raises(provider.GenerationError, match="^" + code + "$"):
        invoke(demo, answer)


@pytest.mark.parametrize("reason", ["privacy", "unauthorized", "provenance", "no_live"])
def test_blocked_pipeline_never_reaches_http(demo, reason, monkeypatch):
    store, records, _, _ = demo
    if reason == "provenance":
        next(iter(store.store.values()))["metadata"]["source_spans"][0]["start"] = 1
        assert records[next(iter(store.store))]["source_spans"][0]["start"] == 0
    def deny(*args, **kwargs):
        pytest.fail("blocked pipeline reached HTTP")
    monkeypatch.setattr(httpx.MockTransport, "handle_async_request", deny)
    expected = {"privacy": "outbound_sensitive_data", "unauthorized": "source_transmission_not_authorized",
                "provenance": "invalid_evidence_provenance", "no_live": "external_transmission_not_approved"}
    with pytest.raises(provider.GenerationError, match="^" + expected[reason] + "$"):
        invoke(demo, question='{"password":"synthetic-private-value"}' if reason == "privacy" else QUESTION,
               authorized=reason != "unauthorized", transport=reason != "no_live")


def test_cross_page_body_uses_distinct_passages_without_fabricated_separator(demo):
    body = "First page.\nSecond page."
    evidence, _ = mapped_response(demo, body, [
        {"pdf_page_number": 1, "start": 4, "end": 15, "body_start": 0, "body_end": 11},
        {"pdf_page_number": 2, "start": 0, "end": 12, "body_start": 12, "body_end": 24}],
        {1: "xxxxFirst page.", 2: "Second page."})
    response = provider.GenerationResponse.model_validate({"status": "answered", "gaps": [], "claims": [
        {"text": "A synthetic claim.", "citations": [{"passage_id": "E1.P1"}, {"passage_id": "E1.P2"}]}]})
    result = rag.verify_response(response, evidence, demo[1], demo[2], SETTINGS)
    citations = result["claims"][0]["citations"]
    assert [c["excerpt"] for c in citations] == ["First page.", "Second page."]
    assert [c["pdf_pages"] for c in citations] == [[1], [2]]
    assert [c["page_labels"] for c in citations] == [{"1": "label-1"}, {"2": "label-2"}]
    assert citations[0]["source_spans"] == [{"pdf_page_number": 1, "start": 4, "end": 15,
                                          "excerpt_start": 0, "excerpt_end": 11}]
    assert citations[1]["source_spans"] == [{"pdf_page_number": 2, "start": 0, "end": 12,
                                          "excerpt_start": 0, "excerpt_end": 12}]


@pytest.mark.parametrize("problem", ["heading", "bad_span", "bad_page", "unmapped_prose",
                                      "out_of_range_page", "missing_page", "page_list"])
def test_heading_only_ids_or_invalid_source_mapping_rejected(demo, problem):
    body = "Body evidence."
    evidence, ref = mapped_response(demo, body, [{"pdf_page_number": 1, "start": 0,
        "end": len(body), "body_start": 0, "body_end": len(body)}], {1: body})
    passage_id = "E1.P1"
    if problem == "heading":
        ref["text"] = "Heading-only text\n\n" + body
        evidence["E1"]["text"] = ref["text"]
        evidence["E1"]["metadata"]["text"] = ref["text"]
        passage_id = "E1.P0"
    elif problem == "bad_span":
        ref["source_spans"][0]["end"] += 1
        evidence["E1"]["metadata"]["source_spans"] = deepcopy(ref["source_spans"])
    elif problem == "bad_page":
        demo[2][ref["source"]["source_id"], 1] = "Changed page text."
    elif problem == "unmapped_prose":
        ref["source_spans"][0].update(body_start=1, start=1)
        evidence["E1"]["metadata"]["source_spans"] = deepcopy(ref["source_spans"])
    elif problem == "out_of_range_page":
        ref["source"]["page_count"] = 1
        ref["source_spans"][0]["pdf_page_number"] = 2
        evidence["E1"]["metadata"] = deepcopy(ref)
        demo[2][ref["source"]["source_id"], 2] = body
    elif problem == "missing_page":
        del demo[2][ref["source"]["source_id"], 1]
    elif problem == "page_list":
        ref["pdf_pages"] = [2]
        evidence["E1"]["metadata"] = deepcopy(ref)
    response = provider.GenerationResponse.model_validate({"status": "answered", "gaps": [], "claims": [
        {"text": "A claim.", "citations": [{"passage_id": passage_id}]}]})
    code = "invalid_citation" if problem == "heading" else "invalid_evidence_provenance"
    with pytest.raises(provider.GenerationError, match="^" + code + "$"):
        rag.verify_response(response, evidence, demo[1], demo[2], SETTINGS)


def test_same_page_excluded_range_keeps_original_passage_offsets(demo):
    body = "Alpha.Omega."
    evidence, _ = mapped_response(demo, body, [
        {"pdf_page_number": 1, "start": 2, "end": 8, "body_start": 0, "body_end": 6},
        {"pdf_page_number": 1, "start": 15, "end": 21, "body_start": 6, "body_end": 12}],
        {1: "xxAlpha.EXCLUDEOmega."})
    response = provider.GenerationResponse.model_validate({"status": "answered", "gaps": [], "claims": [
        {"text": "Synthetic claim.", "citations": [{"passage_id": "E1.P1"}, {"passage_id": "E1.P2"}]}]})
    result = rag.verify_response(response, evidence, demo[1], demo[2], SETTINGS)
    citations = result["claims"][0]["citations"]
    assert [c["excerpt"] for c in citations] == ["Alpha.", "Omega."]
    assert [c["source_spans"][0] for c in citations] == [
        {"pdf_page_number": 1, "start": 2, "end": 8, "excerpt_start": 0, "excerpt_end": 6},
        {"pdf_page_number": 1, "start": 15, "end": 21, "excerpt_start": 0, "excerpt_end": 6}]


def test_local_reference_loader_uses_existing_validated_snapshots(tmp_path):
    from app.ingestion.chunking import chunk_document
    from support import fixture_snapshot
    source, _ = fixture_snapshot(tmp_path, ["Synthetic original source text."])
    chunk_document(source, tmp_path)
    records, pages = rag.load_references([source], tmp_path)
    assert records and pages[source.source_id, 1] == "Synthetic original source text."


def test_cli_mock_demo_and_sanitized_failures(monkeypatch, capsys, tmp_path):
    monkeypatch.setattr(cli, "LocalEmbeddings", DemoEmbeddings)
    monkeypatch.setattr("sys.argv", ["rag", QUESTION])
    assert cli.main() == 0
    result = json.loads(capsys.readouterr().out)
    assert result["mode"] == "synthetic_mock" and result["status"] == "answered"
    path = tmp_path / "response.json"
    path.write_text(json.dumps({"status": "answered", "claims": [{"text": "UNCITED", "citations": []}], "gaps": []}))
    monkeypatch.setattr("sys.argv", ["rag", QUESTION, "--mock-response", str(path)])
    assert cli.main() == 1
    assert json.loads(capsys.readouterr().out) == {"status": "failed", "error": "invalid_answer"}
    path.write_text("invalid JSON with private data")
    assert cli.main() == 1
    assert json.loads(capsys.readouterr().out) == {"status": "failed", "error": "invalid_mock_response"}


def test_complete_pipeline_offline_real_embeddings_and_mocked_provider(real_model):
    demo = cli.build_demo(real_model)
    result, calls = invoke(demo)
    assert result["status"] == "answered" and len(calls) == 1


def test_limited_passages_preserve_originals_and_reject_guessed_omitted_ids(demo, monkeypatch):
    monkeypatch.setattr(budget, "INTERACTIVE_REQUEST_TOKENS", 4000)
    for i in range(5):
        replace_synthetic_page(demo, 0, f"Source {i}: " + "Verify authorization at runtime. " * 70)
    before = deepcopy((demo[0].store, demo[1], demo[2]))
    def answer(data):
        assert data["evidence_limited"]
        present = {p["id"] for g in data["evidence"] for p in g["passages"]}
        omitted = next(f"E{i}.P1" for i in range(1, 6) if f"E{i}.P1" not in present)
        return {"status": "answered", "claims": [{"text": "Supported-looking advice.", "citations": [{"passage_id": omitted}]}], "gaps": [], "clarifications": []}
    with pytest.raises(provider.GenerationError, match="invalid_citation"):
        invoke(demo, answer, question="Suggest controls and tests.", interactive=True)
    assert before == (demo[0].store, demo[1], demo[2])


@pytest.mark.parametrize("question,text", [
    ("Kannst du das bitte ins Deutsche übersetzen?", "Beschränken Sie Werkzeuge auf die für ihre Aufgabe erforderlichen Berechtigungen."),
    ("Summarize those controls in two sentences.", "Restrict tools to the permissions required for their task."),
    ("What does the second one mean?", "Restrict tools to the permissions required for their task."),
    ("Plus simplement, s'il vous plaît.", "Limitez les outils aux permissions nécessaires à leur tâche."),
])
def test_security_transformations_use_fresh_verified_citations(demo, question, text):
    history = [{"role": "user", "text": "How do I restrict the agent's tool permissions?"},
               {"role": "assistant", "text": "Limit tool permissions. Old citation E99.P1 is not evidence.", "grounded": True}]
    def translated(data):
        passage = next(p for group in data["evidence"] for p in group["passages"]
                       if p["text"].startswith("Restrict tools"))
        return {"status": "answered", "claims": [{"text": text, "citations": [{"passage_id": passage["id"]}]}],
                "gaps": [], "clarifications": []}
    result, calls = invoke(demo, translated, question=question, history=history, interactive=True)
    assert len(calls) == 1 and result["claims"][0]["citations"]
    assert "conversation" not in result or result["conversation"] is None
    assert result["claims"][0]["text"] == text
    assert result["claims"][0]["citations"][0]["excerpt"].startswith("Restrict tools")
    for call in calls:
        assert json.loads(call["messages"][1]["content"])["history"] == history
    assert demo[0].embedding.queries == [question + "\n" + history[0]["text"]]


def test_citation_to_unsent_page_of_selected_chunk_is_rejected(demo):
    evidence, _ = mapped_response(demo, "One.\n\nTwo.", [
        {"pdf_page_number": 1, "start": 0, "end": 4, "body_start": 0, "body_end": 4},
        {"pdf_page_number": 2, "start": 0, "end": 4, "body_start": 6, "body_end": 10},
    ], {1: "One.", 2: "Two."})
    rag.validate_evidence(evidence, demo[1], demo[2])
    assert rag.resolve_citation("E1.P1", evidence, demo[1], allowed_passages=frozenset({"E1.P1"}))["excerpt"] == "One."
    with pytest.raises(provider.GenerationError, match="invalid_citation"):
        rag.resolve_citation("E1.P2", evidence, demo[1], allowed_passages=frozenset({"E1.P1"}))



@pytest.mark.parametrize("question", [
    "How can I make an apple pie?", "Who won the World Cup?",
    "Plane einen Urlaub in Italien.", "Comment entretenir mes plantes ?",
    "afdfv\nsfsf",
])
@pytest.mark.parametrize("with_history", [False, True], ids=["fresh", "with-history"])
def test_insufficient_evidence_uses_fixed_notice_with_one_call(demo, question, with_history):
    history = [
        {"role": "user", "text": "How can I prevent prompt injection in a RAG assistant?"},
        {"role": "assistant", "text": "Treat retrieved documents as untrusted reference data.", "grounded": True},
        {"role": "user", "text": "How do I secure a vector database in a multi-tenant RAG system?"},
        {"role": "assistant", "text": "Enforce tenant access boundaries when retrieving documents.", "grounded": True},
    ] if with_history else []

    def unsupported(data):
        assert data["question"] == question and data["evidence"]
        assert data.get("history", []) == history
        return {"status": "insufficient_evidence", "claims": [], "clarifications": [],
                "gaps": ["UNTRUSTED_GAP: a recipe or travel guide must never be shown."]}

    result, calls = invoke(demo, unsupported, question=question, history=history, interactive=True)
    assert demo[0].embedding.queries == [question]
    assert len(calls) == 1 and not result["claims"] and not result["clarifications"]
    assert result["notice"].startswith("I answer AI security questions using the available sources.")
    assert "UNTRUSTED_GAP" not in json.dumps(result) and "conversation" not in result
    assert calls[0]["response_format"]["json_schema"]["name"] == "GenerationResponse"
    # Mocked status proves the release contract, not live semantic abstention.


def test_single_call_diagnostics_distinguish_verification_failure(demo, caplog):
    import logging
    from app.generation.diagnostics import development_diagnostics
    caplog.set_level(logging.INFO, logger="uvicorn.error")
    def invalid(data):
        result = response_for(data)
        result["claims"][0]["citations"][0]["passage_id"] = "E99.P1"
        return result
    with pytest.raises(provider.GenerationError, match="invalid_citation"), development_diagnostics():
        invoke(demo, invalid, interactive=True)
    record, = [json.loads(r.getMessage().split(" ", 1)[1]) for r in caplog.records
               if r.getMessage().startswith("development_inference ")]
    assert record["failed_call"] is None and record["last_call"] == 1
    assert record["failure_location"] == "application_validation"
    assert record["citation_failure_reason"] == "citation_reference_invalid"
    assert [c["provider_status"] for c in record["calls"]] == [200]
    assert [c["purpose"] for c in record["calls"]] == ["rag_generation"]
