"""Real SQL retrieval and mocked RAG, using disposable synthetic corpus databases."""

from copy import deepcopy

import httpx
from pgvector import Vector
import psycopg
from psycopg.rows import dict_row
import pytest

from app.embeddings.assets import EmbeddingError
from app.embeddings.generation import generate_corpus
from app.embeddings.indexing import build_index
from app.embeddings.local import prepare_input
from app.embeddings.retrieval import retrieve
from app.generation import provider, rag
from app.ingestion.chunking import chunk_document
from app.storage.corpus import import_corpus
from app.storage.retrieval import PostgresRetriever
from support import RetrievalModel
from support import fixture_snapshot
from support import unit_vector
from support import QUESTION, invoke, response_for
from support import importer, load_corpus as load


@pytest.fixture
def pg(db, corpus):
    model = RetrievalModel()
    load(db, model, corpus)
    db.execute("SET ROLE rag_reader")
    try:
        source, chunks, _, _, root = corpus
        yield PostgresRetriever(db, model, [source], root, expected_chunks=len(chunks))
    finally:
        db.execute("RESET ROLE")


def test_default_manifest_count_retriever_checks_independent_source_count(pg, corpus):
    source, chunks, _, _, root = corpus
    retriever = PostgresRetriever(pg.connection, pg.embedding, [source], root)
    retriever.check_ready()
    assert len(retriever._entries) == len(chunks)
    with pytest.raises(EmbeddingError, match="^invalid_retrieval_corpus$"):
        PostgresRetriever(pg.connection, pg.embedding, [source], root, expected_chunks=len(chunks) + 1)


def test_exact_cosine_matches_memory_and_preserves_original_evidence(pg, corpus):
    source, chunks, _, _, root = corpus
    before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
    # Independent baseline uses the original, unmodified in-memory generation path.
    generated = generate_corpus(pg.embedding, [source], root, expected_chunks=len(chunks))
    memory, _ = build_index(pg.embedding, generated, [source], root, expected_chunks=len(chunks))
    pg.embedding.queries.clear()
    document_calls = len(pg.embedding.calls)
    for k in (1, 5, 20):
        expected = retrieve(memory, "How can I enforce\nsecurity boundaries?", k=k)
        actual = retrieve(pg, "How can I enforce\nsecurity boundaries?", k=k)
        assert [r["chunk_id"] for r in actual["results"]] == [r["chunk_id"] for r in expected["results"]]
        assert [r["score"] for r in actual["results"]] == pytest.approx([r["score"] for r in expected["results"]], abs=1e-6)
        for left, right in zip(actual["results"], expected["results"], strict=True):
            assert {k: v for k, v in left.items() if k != "score"} == {k: v for k, v in right.items() if k != "score"}
        assert actual["query_tokens"] == expected["query_tokens"]
    assert len(pg.embedding.calls) == document_calls
    assert pg.embedding.queries == [prepare_input("How can I enforce\nsecurity boundaries?", query=True)] * 6
    actual["results"][0]["metadata"]["source"]["title"] = "Changed caller copy"
    assert retrieve(pg, "How can I enforce\nsecurity boundaries?")["results"][0]["metadata"]["source"]["title"] != "Changed caller copy"
    assert all("vector" not in entry and "embedding" not in entry for entry in pg._entries.values())
    assert before == {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}


def test_invalid_k_query_overflow_and_configuration_drift_fail_before_inference(pg):
    for k in (True, 0, 21):
        with pytest.raises(EmbeddingError, match="^invalid_retrieval_k$"):
            retrieve(pg, "A question", k=k)
    for question in (None, " ", "a" * 65537):
        with pytest.raises(EmbeddingError, match="^invalid_embedding_input$"):
            retrieve(pg, question)
    with pytest.raises(EmbeddingError, match="^embedding_token_limit$"):
        retrieve(pg, "security " * 512)
    pg.embedding.configuration["changed"] = True
    with pytest.raises(EmbeddingError, match="^embedding_configuration_changed$"):
        retrieve(pg, "A question")
    assert not pg.embedding.queries


def test_query_embedding_cache_preserves_results_and_clears_on_model_drift(pg, corpus):
    source, _, _, _, root = corpus
    cached = PostgresRetriever(pg.connection, pg.embedding, [source], root, cache_queries=True)
    expected = pg.retrieve(QUESTION)
    assert cached.retrieve(QUESTION)["results"] == expected["results"]
    hit = cached.retrieve(QUESTION)
    assert hit["results"] == expected["results"] and hit["query_tokens"] == expected["query_tokens"]
    assert len(pg.embedding.queries) == 2  # Uncached reference and the initial miss.
    pg.embedding.configuration["revision"] = "different-model-revision"
    with pytest.raises(EmbeddingError, match="^embedding_configuration_changed$"):
        cached.retrieve(QUESTION)
    assert len(pg.embedding.queries) == 2
    del pg.embedding.configuration["revision"]
    assert cached.retrieve(QUESTION)["results"] == expected["results"]
    assert len(pg.embedding.queries) == 3


@pytest.mark.parametrize("cache_queries", [False, True])
@pytest.mark.parametrize("kind", ["provenance", "vector", "missing", "header"])
def test_database_changes_after_initial_validation_fail_without_partial_results(pg, db, corpus, kind, cache_queries):
    if cache_queries:
        source, _, _, _, root = corpus
        pg = PostgresRetriever(pg.connection, pg.embedding, [source], root, cache_queries=True)
    chosen = retrieve(pg, QUESTION)["results"][0]["chunk_id"]
    db.execute("RESET ROLE")
    if kind == "provenance":
        db.execute("""UPDATE knowledge.chunks SET record = jsonb_set(record, '{source,canonical_url}',
                      '"https://example.invalid/altered"') WHERE chunk_id = %s""", (chosen,))
    elif kind == "vector":
        vector = unit_vector(prepare_input(QUESTION, query=True))
        # Even a recomputed DB hash cannot replace the startup-validated vector binding.
        from app.storage.corpus import vector_hash
        db.execute("UPDATE knowledge.embeddings SET embedding = %s, vector_sha256 = %s WHERE chunk_id = %s",
                   (Vector(vector), vector_hash(vector), chosen))
    elif kind == "missing":
        db.execute("DELETE FROM knowledge.embeddings WHERE chunk_id = %s", (chosen,))
    else:
        db.execute("UPDATE knowledge.corpora SET association_sha256 = %s", ("f" * 64,))
    db.execute("SET ROLE rag_reader")
    # The replacement vector is identical to the query, so it must enter the top five.
    expected = "invalid_retrieval_result" if kind in {"provenance", "vector"} else "retrieval_corpus_changed"
    with pytest.raises(EmbeddingError, match="^" + expected + "$"):
        retrieve(pg, QUESTION)
    assert len(pg.embedding.queries) == (1 if cache_queries else 2)


def test_added_lexical_candidate_is_verified_before_release(pg, db, monkeypatch):
    response = retrieve(pg, QUESTION, k=20)
    dense = {r["chunk_id"] for r in response["results"]}
    extra = next(cid for cid in pg._entries if cid not in dense)
    monkeypatch.setattr(pg._lexical, "candidates", lambda question: ([extra], set()))
    db.execute("RESET ROLE")
    db.execute("UPDATE knowledge.chunks SET record = jsonb_set(record, '{source,canonical_url}', "
               "'\"https://example.invalid/tampered\"') WHERE chunk_id = %s", (extra,))
    db.execute("SET ROLE rag_reader")
    with pytest.raises(EmbeddingError, match="^invalid_retrieval_result$"):
        retrieve(pg, QUESTION)


def test_corpus_is_pinned_until_explicit_reopen(pg, db, corpus):
    before = retrieve(pg, QUESTION)
    db.execute("RESET ROLE")
    changed = RetrievalModel()
    changed.configuration["new_version"] = True
    result = load(db, changed, corpus)
    assert result["corpus_id"] != pg.corpus_id
    db.execute("SET ROLE rag_reader")
    after = retrieve(pg, QUESTION)
    assert after["results"] == before["results"]
    source, chunks, _, _, root = corpus
    with pytest.raises(EmbeddingError, match="^embedding_configuration_changed$"):
        PostgresRetriever(db, pg.embedding, [source], root, expected_chunks=len(chunks))


def test_invalid_original_snapshot_and_closed_database_fail_safely(pg, db, corpus, database_parameters):
    source, chunks, _, _, root = corpus
    with psycopg.connect(**database_parameters, autocommit=True, row_factory=dict_row) as fresh:
        fresh.execute("SET ROLE rag_reader")
        disconnected = PostgresRetriever(fresh, pg.embedding, [source], root, expected_chunks=len(chunks))
    with pytest.raises(EmbeddingError, match="^(retrieval_failed|invalid_retrieval_connection)$"):
        retrieve(disconnected, QUESTION)
    pointer = root / source.source_id / source.version / "chunking/current.json"
    pointer.write_text('{"private":"invalid snapshot"}')
    with pytest.raises(EmbeddingError, match="^invalid_chunk_snapshot$"):
        PostgresRetriever(db, pg.embedding, [source], root, expected_chunks=len(chunks))


def test_database_rag_single_mock_call_and_unchanged_security_boundaries(db, tmp_path, monkeypatch):
    source, _ = fixture_snapshot(tmp_path, [
        f"LLM{i:02}:2025 Test\nDescription\nCheck {i}."
        for i in range(1, 6)])
    chunk_document(source, tmp_path)
    records, pages = rag.load_references([source], tmp_path)
    assert len(records) == 5
    model = RetrievalModel()
    with importer(db):
        import_corpus(db, model, [source], tmp_path, expected_chunks=5)
    db.execute("SET ROLE rag_reader")
    try:
        backend = PostgresRetriever(db, model, [source], tmp_path, expected_chunks=5)
        demo = (backend, records, pages, frozenset({(source.source_id, source.version, source.sha256)}))
        def deny_live(*args, **kwargs):
            pytest.fail("database RAG must never dispatch a live HTTP request")
        monkeypatch.setattr(httpx.AsyncHTTPTransport, "handle_async_request", deny_live)
        monkeypatch.setattr(httpx.HTTPTransport, "handle_request", deny_live)
        result, calls = invoke(demo)
        assert len(calls) == 1 and result["status"] == "answered"
        citation = result["claims"][0]["citations"][0]
        for span in citation["source_spans"]:
            original = pages[citation["source_id"], span["pdf_page_number"]]
            assert original[span["start"]:span["end"]] == citation["excerpt"][span["excerpt_start"]:span["excerpt_end"]]
        with monkeypatch.context() as blocked:
            blocked.setattr(provider, "generate_structured", deny_live)
            model.queries.clear()
            with pytest.raises(provider.GenerationError, match="^outbound_sensitive_data$"):
                invoke(demo, question='{"password":"synthetic-private-value"}')
            assert not model.queries  # Privacy rejection still precedes retrieval.
            with pytest.raises(provider.GenerationError, match="^source_transmission_not_authorized$"):
                invoke(demo, authorized=False)
            corrupted = deepcopy(records)
            next(iter(corrupted.values()))["source_spans"][0]["start"] += 1
            with pytest.raises(provider.GenerationError, match="^invalid_evidence_provenance$"):
                invoke((backend, corrupted, pages, demo[3]))
        with pytest.raises(provider.GenerationError, match="^external_transmission_not_approved$"):
            invoke(demo, transport=False)
        def unknown_passage(data):
            return {"status": "answered", "claims": [{"text": "Synthetic claim", "citations": [
                {"passage_id": "E999.P1"}]}], "gaps": []}
        with pytest.raises(provider.GenerationError, match="^invalid_citation$"):
            invoke(demo, unknown_passage)
        def private_output(data):
            response = response_for(data)
            response["claims"][0]["text"] = 'password="synthetic-private-value"'
            return response
        with pytest.raises(provider.GenerationError, match="^unsafe_generation_output$"):
            invoke(demo, private_output)
    finally:
        db.execute("RESET ROLE")


def test_database_import_and_retrieval_do_not_construct_a_memory_store(db, corpus, monkeypatch):
    from langchain_core.vectorstores import InMemoryVectorStore

    def deny(*args, **kwargs):
        pytest.fail("database validation constructed a memory search store")

    monkeypatch.setattr(InMemoryVectorStore, "__init__", deny)
    model = RetrievalModel()
    result = load(db, model, corpus)
    document_calls = len(model.calls)
    assert load(db, model, corpus) == {**result, "reused": True}
    db.execute("SET ROLE rag_reader")
    try:
        source, chunks, _, _, root = corpus
        retriever = PostgresRetriever(db, model, [source], root, expected_chunks=len(chunks))
        assert len(retriever.retrieve("How can I restrict permissions?")["results"]) == 5
        assert len(model.calls) == document_calls
    finally:
        db.execute("RESET ROLE")



def test_source_scope_precedes_all_candidates_and_preserves_full_corpus(db, tmp_path, monkeypatch):
    allowed, _ = fixture_snapshot(tmp_path, [
        f"LLM{i:02}:2025 Test\nDescription\nCheck approved security boundary {i}." for i in range(1, 6)])
    local, _ = fixture_snapshot(tmp_path, [
        f"MEASURE 2.7: Synthetic controls\nAction ID Suggested Action GAI Risks\n"
        f"MS-2.7-{i:03} specialneedle local-only control." for i in range(7, 12)],
        source_id="nist-genai-profile")
    sources = [allowed, local]
    for source in sources:
        chunk_document(source, tmp_path)
    model = RetrievalModel()
    with importer(db):
        import_corpus(db, model, sources, tmp_path)
    db.execute("SET ROLE rag_reader")
    try:
        full = PostgresRetriever(db, model, sources, tmp_path)
        scope = frozenset({(allowed.source_id, allowed.version, allowed.sha256)})
        scoped = PostgresRetriever(db, model, sources, tmp_path, source_scope=scope)
        assert scoped._entries == full._entries and scoped.corpus_id == full.corpus_id
        scoped.check_ready()  # Reference/readiness checks still bind the entire corpus.
        local_id = next(cid for cid, entry in full._entries.items()
                        if "MS-2.7-007" in entry["metadata"]["control_ids"])
        vector = db.execute("SELECT embedding FROM knowledge.embeddings WHERE chunk_id = %s",
                            (local_id,)).fetchone()["embedding"].to_list()
        monkeypatch.setattr(model, "embed_query", lambda question: vector)
        assert full._lexical.candidates("specialneedle")[0]
        assert local_id in full._lexical.candidates("MS-2.7-007")[1]
        assert scoped._lexical.candidates("specialneedle") == ([], set())
        assert scoped._lexical.candidates("MS-2.7-007")[1] == set()
        for question in ("zzzzzz", "specialneedle", "MS-2.7-007"):
            # Excluded document wins dense, lexical and exact-ID searches offline.
            assert retrieve(full, question)["results"][0]["chunk_id"] == local_id
            results = retrieve(scoped, question)["results"]
            assert len(results) == 5
            assert all(r["metadata"]["source"]["source_id"] == allowed.source_id for r in results)
        filtered = PostgresRetriever(db, model, sources, tmp_path, excluded_chunks=frozenset({local_id}))
        assert local_id not in filtered._lexical.candidates("MS-2.7-007")[1]
        assert local_id not in filtered._lexical.candidates("specialneedle")[0]
        for question in ("zzzzzz", "specialneedle", "MS-2.7-007"):
            assert local_id not in {r["chunk_id"] for r in retrieve(filtered, question)["results"]}
        assert len(retrieve(full, "zzzzzz", k=20)["results"]) == len(full._entries)
        records, pages = rag.load_references(sources, tmp_path)
        def insufficient(data):
            return {"status": "insufficient_evidence", "claims": [], "clarifications": [],
                    "gaps": ["No supporting evidence."]}
        demo = (scoped, records, pages, scope)
        result, calls = invoke(demo, insufficient, question="How can I make an apple pie?", interactive=True)
        assert len(calls) == 1 and result["status"] == "insufficient_evidence" and result["notice"]
        # Retrieval scope never substitutes for the independent transmission check.
        with pytest.raises(provider.GenerationError, match="^source_transmission_not_authorized$"):
            invoke(demo, authorized=False)
        for denied in (frozenset(), frozenset({(allowed.source_id, "wrong-edition", allowed.sha256)}),
                       frozenset({(allowed.source_id, allowed.version, "b" * 64)})):
            with pytest.raises(EmbeddingError, match="^empty_index$"):
                PostgresRetriever(db, model, sources, tmp_path, source_scope=denied)
        # A scoped view does not hide corruption/deletion in the complete corpus.
        db.execute("RESET ROLE")
        db.execute("DELETE FROM knowledge.embeddings WHERE chunk_id = %s", (local_id,))
        db.execute("SET ROLE rag_reader")
        with pytest.raises(EmbeddingError, match="^retrieval_corpus_changed$"):
            scoped.check_ready()
    finally:
        db.execute("RESET ROLE")
