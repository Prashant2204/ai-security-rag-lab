"""Built-in cosine ranking, query validation, provenance and session reuse."""

import json
import logging

import pytest
from langchain_core.vectorstores import InMemoryVectorStore

from app.embeddings import generation, indexing, local
from app.embeddings.assets import EmbeddingError
from app.embeddings.local import QUERY_PREFIX
from app.embeddings.retrieval import retrieve, query_session
from support import QueryModel, entry


@pytest.fixture
def store():
    model = QueryModel()
    store = InMemoryVectorStore(model)
    for name, vector in [("first", [1., 0.]), ("second", [.6, .8]),
                         ("third", [0., 1.]), ("fourth", [-1., 0.])]:
        store.store[name] = entry(name, "Original evidence " + name, vector+[0.]*382,
                                  model.configuration_fingerprint)
    return store


def test_builtin_cosine_ranking_default_and_original_provenance(store):
    response = retrieve(store, "How do I protect an AI application?")
    assert response["k"] == 5 and response["query_seconds"] >= 0
    assert [r["chunk_id"] for r in response["results"]] == ["first", "second", "third", "fourth"]
    assert [r["score"] for r in response["results"]] == pytest.approx([1., .6, 0., -1.])
    assert [r["rank"] for r in response["results"]] == [1, 2, 3, 4]
    for result in response["results"]:
        original = store.store[result["chunk_id"]]
        assert result["text"] == original["text"]
        assert result["metadata"] == original["metadata"]
    assert store.embedding.queries == ["How do I protect an AI application?"]
    response["results"][0]["metadata"]["source"]["canonical_url"] = "changed"
    assert store.store["first"]["metadata"]["source"]["canonical_url"] == "https://example.org/security"


@pytest.mark.parametrize("prefix", ["Mappings & References:\n", "References\n"])
def test_actual_guidance_precedes_reference_lists_without_discarding_originals(store, prefix):
    for cid, text, vector in [
        ("references", prefix + "MS-2.7-007 security testing", [1., 0.]),
        ("guidance", "MS-2.7-007 Verify security testing before deployment. References may inform tests.", [.6, .8]),
    ]:
        item = entry(cid, text, vector + [0.]*382, store.embedding.configuration_fingerprint)
        item["metadata"]["control_ids"] = ["MS-2.7-007"]
        store.store[cid] = item
    result = retrieve(store, "Explain MS-2.7-007 security testing", k=2)
    assert [r["chunk_id"] for r in result["results"]] == ["guidance", "references"]
    for r in result["results"]:
        assert r["text"] == store.store[r["chunk_id"]]["text"]
        assert r["metadata"] == store.store[r["chunk_id"]]["metadata"]
    assert len(store.embedding.queries) == 1


@pytest.mark.parametrize(("title", "body", "heading_page"), [
    ("Reference Links", "Reference Links\n1. Security testing handbook", 2),
    ("Appendix B. References", "An earlier security testing publication.", 1),
    ("Supporters", "Supporters\nSecurity testing organization", 2),
])
def test_reference_sections_are_demoted_even_without_lexical_matches(store, title, body, heading_page):
    guidance = "Validate security testing at deployment."
    store.store.clear()
    for cid, text, vector in [("references", body, [1., 0.]), ("guidance", guidance, [.6, .8])]:
        store.store[cid] = entry(cid, text, vector + [0.]*382, store.embedding.configuration_fingerprint)
        store.store[cid]["metadata"]["control_ids"] = []
    reference = store.store["references"]["metadata"]
    reference["headings"] = [{"text": title, "source_spans": [
        {"pdf_page_number": heading_page, "start": 0, "end": len(title)}]}]

    dense_only = retrieve(store, "unmatchabletoken")["results"]
    assert dense_only[0]["chunk_id"] == "guidance"
    assert next(row for row in dense_only if row["chunk_id"] == "references")["metadata"] == reference
    requested = retrieve(store, "Which references cover security testing?")["results"]
    assert requested[0]["chunk_id"] == "references"


def test_mixed_chunk_starting_before_reference_heading_keeps_its_rank(store):
    body = "Scope access by user.\nReference Links\n1. Security guidance"
    item = entry("mixed", body, [1., 0.] + [0.]*382, store.embedding.configuration_fingerprint)
    item["metadata"]["headings"] = [{"text": "Reference Links", "source_spans": [
        {"pdf_page_number": 2, "start": 22, "end": 37}]}]
    item["metadata"]["control_ids"] = []
    store.store = {"mixed": item, "second": store.store["second"]}

    assert retrieve(store, "unmatchabletoken", k=1)["results"][0]["text"] == body


@pytest.mark.parametrize("k", [1, 5, 20])
def test_supported_k_values(store, k):
    for i in range(20):
        name = f"extra-{i}"
        store.store[name] = entry(name, name, [0., 1.]+[0.]*382, store.embedding.configuration_fingerprint)
    result = retrieve(store, "A question", k=k)
    assert len(result["results"]) == k
    scores = [r["score"] for r in result["results"]]
    assert scores == sorted(scores, reverse=True)


@pytest.mark.parametrize("k", [0, 21, -1, True, 1.5, "5", None])
def test_invalid_k_rejected_without_embedding(store, k):
    with pytest.raises(EmbeddingError, match="^invalid_retrieval_k$"):
        retrieve(store, "A question", k=k)
    assert not store.embedding.queries


@pytest.mark.parametrize("question", [None, 123, [], "", " \n\t", "a"*65537])
def test_invalid_queries_rejected_without_embedding(store, question):
    with pytest.raises(EmbeddingError, match="^invalid_embedding_input$"):
        retrieve(store, question)
    assert not store.embedding.queries


def test_query_token_overflow_rejected_before_search(store):
    store.embedding.token_count = lambda *args, **kwargs: 513
    with pytest.raises(EmbeddingError, match="^embedding_token_limit$"):
        retrieve(store, "oversized query")
    assert not store.embedding.queries


def test_empty_or_incompatible_index_rejected_without_embedding(store):
    store.store["first"]["metadata"]["embedding"]["configuration_fingerprint"] = "other"
    with pytest.raises(EmbeddingError, match="^embedding_configuration_changed$"):
        retrieve(store, "A question")
    store.store.clear()
    with pytest.raises(EmbeddingError, match="^empty_index$"):
        retrieve(store, "A question")
    assert not store.embedding.queries


def test_backend_failure_is_sanitized_without_partial_results(store, monkeypatch):
    def fail(*args, **kwargs):
        raise RuntimeError("private query and document text")
    monkeypatch.setattr(store, "similarity_search_with_score_by_vector", fail)
    with pytest.raises(EmbeddingError, match="^retrieval_failed$"):
        retrieve(store, "A question")


def test_configuration_change_during_query_discards_results(store):
    original = store.embedding.embed_query
    def changed(text):
        vector = original(text)
        store.embedding.configuration_fingerprint = "changed-during-query"
        return vector
    store.embedding.embed_query = changed
    with pytest.raises(EmbeddingError, match="^embedding_configuration_changed$"):
        retrieve(store, "A question")


@pytest.mark.parametrize("kind", ["nan", "wrong_id", "missing"])
def test_malformed_results_rejected(store, monkeypatch, kind):
    document = store.get_by_ids(["first"])[0]
    if kind == "wrong_id": document.id = "missing"
    matches = [] if kind == "missing" else [(document, float('nan') if kind == "nan" else 1.0)]
    monkeypatch.setattr(store, "similarity_search_with_score_by_vector", lambda *args, **kwargs: matches)
    with pytest.raises(EmbeddingError, match="^invalid_retrieval_result$"):
        retrieve(store, "A question", k=1)


def test_exact_identifier_uses_metadata_not_prose_and_can_reach_beyond_dense_pool(store):
    for i in range(25):
        cid = f"distractor-{i}"
        store.store[cid] = entry(cid, "A general security overview. MS-2.7-005 appears in prose.",
                                 [1., 0.] + [0.]*382, store.embedding.configuration_fingerprint)
        store.store[cid]["metadata"]["control_ids"] = []
    target = entry("target", "The original action and its conditions.", [-1., 0.] + [0.]*382,
                   store.embedding.configuration_fingerprint)
    target["metadata"]["control_ids"] = ["MS-2.7-005"]
    store.store["target"] = target
    result = retrieve(store, "Explain MS-2.7-005.")
    assert result["results"][0]["chunk_id"] == "target"
    assert result["results"][0]["score"] == -1  # Original cosine, not the fusion score.
    assert result["results"][0]["text"] == target["text"]
    assert result["results"][0]["metadata"] == target["metadata"]
    assert len(result["results"]) == 5 and len(store.embedding.queries) == 1
    _, exact = store._lexical.candidates("Explain MS-2.7-999 and xMS-2.7-005.")
    assert not exact


def test_lexical_evidence_outside_dense_pool_is_fused_without_another_embedding(store):
    for i in range(25):
        cid = f"general-{i}"
        store.store[cid] = entry(cid, "General security overview.", [1., 0.] + [0.]*382,
                                 store.embedding.configuration_fingerprint)
    text = "Use certiﬁcate pinning when authenticating remote services."
    store.store["rare"] = entry("rare", text, [-1., 0.] + [0.]*382, store.embedding.configuration_fingerprint)
    result = retrieve(store, "Explain certificate pinning.")
    assert any(r["chunk_id"] == "rare" and r["text"] == text for r in result["results"])
    assert [r["rank"] for r in result["results"]] == [1, 2, 3, 4, 5]
    assert len(store.embedding.queries) == 1


def test_cli_builds_once_and_reuses_index_after_invalid_query(store, monkeypatch, capsys):
    from app.embeddings import __main__ as cli
    calls = {"model": 0, "generation": 0, "index": 0}
    def model():
        calls["model"] += 1
        return store.embedding
    def generate(*args):
        calls["generation"] += 1
        return object()
    def build(*args):
        calls["index"] += 1
        return store, {"document_count": 4}
    questions = iter(["first question", " ", "second question", "/exit"])
    monkeypatch.setattr("sys.argv", ["embeddings", "query", "--k", "2"])
    monkeypatch.setattr(local, "LocalEmbeddings", model)
    monkeypatch.setattr(cli, "load_sources", lambda *args: [])
    monkeypatch.setattr(generation, "generate_corpus", generate)
    monkeypatch.setattr(indexing, "build_index", build)
    monkeypatch.setattr("builtins.input", lambda *args: next(questions))
    previous = logging.root.manager.disable
    try:
        assert cli.main() == 0
    finally:
        logging.disable(previous)
    output = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    assert [r["status"] for r in output] == ["ready", "ok", "failed", "ok"]
    assert output[2]["error"] == "invalid_embedding_input"
    assert all(len(r["results"]) == 2 for r in (output[1], output[3]))
    assert calls == {"model": 1, "generation": 1, "index": 1}
    assert store.embedding.queries == ["first question", "second question"]


def test_invalid_cli_k_is_rejected_before_model_load(monkeypatch):
    from app.embeddings import __main__ as cli
    monkeypatch.setattr("sys.argv", ["embeddings", "query", "--k", "21"])
    monkeypatch.setattr(local, "LocalEmbeddings", lambda: pytest.fail("model loaded for invalid k"))
    with pytest.raises(SystemExit) as error:
        cli.main()
    assert error.value.code == 2


def test_session_eof_is_clean(store, monkeypatch):
    def eof(*args): raise EOFError()
    monkeypatch.setattr("builtins.input", eof)
    assert query_session(store) == 0
    assert not store.embedding.queries


def test_real_query_uses_existing_preparation_once_and_returns_original_evidence(real_model, monkeypatch):
    texts = ["Restrict tool permissions and enforce least privilege.",
             "Record model training dataset versions."]
    vectors = real_model.embed_documents(texts)
    store = InMemoryVectorStore(real_model)
    for i, (text, vector) in enumerate(zip(texts, vectors, strict=True)):
        store.store[str(i)] = entry(str(i), text, vector, real_model.configuration_fingerprint)
    captured = []
    original = type(real_model._hf).embed_query
    def capture(instance, text):
        captured.append(text)
        return original(instance, text)
    monkeypatch.setattr(type(real_model._hf), "embed_query", capture)
    question = "How do I restrict\ntool permissions?"
    result = retrieve(store, question, k=1)
    assert captured == [QUERY_PREFIX + question.replace("\n", " ")]
    assert result["results"][0]["chunk_id"] == "0"
    assert result["results"][0]["text"] == texts[0]
    assert result["query_tokens"] == real_model.token_count(question, query=True)
    with pytest.raises(EmbeddingError, match="^embedding_token_limit$"):
        retrieve(store, "security "*510)
    assert len(captured) == 1
