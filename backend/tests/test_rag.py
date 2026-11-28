"""Mock-only complete RAG, original page mapping, all-or-nothing answers and CLI."""

import asyncio
from copy import deepcopy
import json
import socket

import httpx
from pydantic import SecretStr
import pytest

from app.generation import __main__ as cli, prompts, provider, rag
from test_embeddings import real_model
from test_retrieval import QueryModel

SETTINGS = provider.GroqSettings(api_key=SecretStr("synthetic-rag-test-credential"))
QUESTION = "Which security controls should I apply?"


class DemoEmbeddings(QueryModel):
    def __init__(self):
        super().__init__()
        self.document_calls = 0

    def embed_documents(self, texts):
        self.document_calls += 1
        return [[1., 0.] + [0.] * 382 for _ in texts]


@pytest.fixture(autouse=True)
def deny_network(monkeypatch):
    def deny(*args, **kwargs):
        pytest.fail("RAG tests must not access the network")
    monkeypatch.setattr(socket.socket, "connect", deny)
    monkeypatch.setattr(socket.socket, "connect_ex", deny)
    monkeypatch.setattr(socket, "getaddrinfo", deny)


@pytest.fixture
def demo():
    return cli.build_demo(DemoEmbeddings())


def evidence_text(row):
    return (row["context_before"] + "".join(p["context_before"] + p["text"]
            for p in row["passages"]) + row["context_after"])


def response_for(data):
    first = data["evidence"][0]["passages"][0]
    return {"status": "answered", "claims": [{"text": first["text"], "citations": [
        {"passage_id": first["id"]}]}], "gaps": []}


def invoke(demo, response_factory=response_for, *, question=QUESTION, authorized=True, transport=True):
    store, records, pages, policy = demo
    calls = []
    def handler(request):
        calls.append(json.loads(request.content))
        data = json.loads(calls[-1]["messages"][1]["content"])
        answer = response_factory(data)
        return httpx.Response(200, json={"id": "synthetic", "object": "chat.completion", "created": 0,
            "model": "openai/gpt-oss-120b", "choices": [{"index": 0, "finish_reason": "stop",
                "message": {"role": "assistant", "content": json.dumps(answer)}}]})
    result = asyncio.run(rag.answer_question(
        store, question, SETTINGS, records, pages,
        authorized_sources=policy if authorized else frozenset(),
        mock_transport=httpx.MockTransport(handler) if transport else None))
    return result, calls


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


def mapped_response(demo, body, spans, page_texts):
    store, records, pages, _ = demo
    prepared = prompts.prepare_request(store, QUESTION, SETTINGS, authorized_sources=demo[3])
    first = prepared["citations"]["E1"]
    ref = records[first["chunk_id"]]
    # Isolate these synthetic page maps from the other four evidence documents.
    ref["source"]["source_id"] = "synthetic-mapped-demo"
    source_id = ref["source"]["source_id"]
    ref.update(body=body, text=body, source_spans=spans, pdf_pages=sorted(page_texts),
               page_labels={str(n): f"label-{n}" for n in page_texts})
    for n, text in page_texts.items():
        pages[source_id, n] = text
    first.update(text=body, metadata={**deepcopy(ref), "embedding": first["metadata"]["embedding"]})
    return prepared["citations"], ref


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
    from test_chunking import fixture_snapshot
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
