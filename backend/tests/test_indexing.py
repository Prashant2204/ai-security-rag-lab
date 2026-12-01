"""Built-in in-memory storage of existing vectors and canonical citation records."""

from copy import deepcopy
from dataclasses import replace
import json
import logging
from types import SimpleNamespace

import pytest
from langchain_core.vectorstores import InMemoryVectorStore

from app.embeddings import generation, indexing, local
from app.embeddings.assets import EmbeddingError
from app.embeddings.indexing import build_index
from support import FakeModel, run_corpus as run


@pytest.fixture
def generated(corpus):
    model = FakeModel()
    result = run(model, corpus)
    return model, result, corpus


def build(generated, result=None):
    model, original, data = generated
    source, chunks, _, _, root = data
    return build_index(model, original if result is None else result, [source], root,
                       expected_chunks=len(chunks))


def test_builtin_store_preserves_vectors_full_records_and_fingerprint_without_embedding(generated):
    model, result, data = generated
    _, chunks, _, _, root = data
    before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
    calls = len(model.calls)

    def forbidden(*args):
        pytest.fail("index construction must never generate embeddings")

    model.embed_documents = forbidden
    model.embed_query = forbidden
    store, metrics = build(generated)
    assert type(store) is InMemoryVectorStore
    assert store.embedding is model
    assert len(store.store) == len(chunks) == metrics["document_count"] == metrics["vector_count"]
    assert len(model.calls) == calls
    assert metrics["configuration_fingerprint"] == model.configuration_fingerprint
    assert metrics["association_sha256"] == result.metrics["association_sha256"]
    assert metrics["precomputed_vectors"] is True and metrics["index_seconds"] > 0
    documents = store.get_by_ids([c.chunk_id for c in chunks])
    for document, chunk, record in zip(documents, chunks, result.records, strict=True):
        assert document.id == chunk.chunk_id == record.chunk_id
        assert document.page_content == chunk.text
        for key, value in chunk.model_dump(mode="json").items():
            assert document.metadata[key] == value
        assert document.metadata["embedding"]["configuration_fingerprint"] == record.configuration_fingerprint
        assert document.metadata["embedding"]["prepared_input_sha256"] == record.prepared_input_sha256
        assert store.store[document.id]["vector"] == list(record.vector)
    assert before == {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}


@pytest.mark.parametrize("kind", ["missing", "duplicate"])
def test_index_rejects_incomplete_or_duplicate_records(generated, kind):
    _, result, _ = generated
    records = result.records[:-1] if kind == "missing" else result.records[:-1] + (result.records[0],)
    with pytest.raises(EmbeddingError, match="^invalid_index_cardinality$"):
        build(generated, replace(result, records=records))


@pytest.mark.parametrize("field", ["chunk_id", "source_id", "source_version", "chunks_sha256", "configuration_fingerprint", "original_text_sha256", "embedding_text_sha256", "prepared_input_sha256"])
def test_index_rejects_wrong_document_association(generated, field):
    _, result, _ = generated
    changed = replace(result.records[0], **{field: "f" * 64})
    with pytest.raises(EmbeddingError, match="^invalid_index_association$"):
        build(generated, replace(result, records=(changed,) + result.records[1:]))


def test_swapped_valid_vectors_are_rejected_by_association_digest(generated):
    _, result, _ = generated
    first, second = result.records[:2]
    assert first.vector != second.vector
    records = (replace(first, vector=second.vector), replace(second, vector=first.vector)) + result.records[2:]
    with pytest.raises(EmbeddingError, match="^invalid_index_association$"):
        build(generated, replace(result, records=records))


def test_mixed_toc_document_stores_original_text_and_provenance(toc_snapshot):
    source, pages, chunks, _, root = toc_snapshot
    before = [c.model_dump(mode="json") for c in chunks]
    model = FakeModel()
    result = generation.generate_corpus(model, [source], root, expected_chunks=len(chunks))
    assert any(r.original_text_sha256 != r.embedding_text_sha256 for r in result.records)
    store, _ = build_index(model, result, [source], root, expected_chunks=len(chunks))
    for document, chunk in zip(store.get_by_ids([c.chunk_id for c in chunks]), chunks, strict=True):
        assert document.page_content == chunk.text
        assert document.metadata["body"] == chunk.body
        assert document.metadata["source_spans"] == chunk.model_dump(mode="json")["source_spans"]
    assert [c.model_dump(mode="json") for c in chunks] == before


def test_stale_snapshot_and_wrong_configuration_rejected(generated):
    model, result, _ = generated
    snapshots = deepcopy(result.snapshots)
    snapshots[0]["chunks_sha256"] = "0" * 64
    with pytest.raises(EmbeddingError, match="^index_snapshot_mismatch$"):
        build(generated, replace(result, snapshots=snapshots))
    model.configuration = {"changed": True}
    with pytest.raises(EmbeddingError, match="^embedding_configuration_changed$"):
        build(generated)


def test_builtin_population_failure_is_sanitized_and_no_partial_store_returned(generated, monkeypatch, capsys):
    def fail(*args):
        raise RuntimeError("private document text")

    monkeypatch.setattr(InMemoryVectorStore, "get_by_ids", fail)
    result = None
    with pytest.raises(EmbeddingError, match="^index_construction_failed$"):
        result = build(generated)
    assert result is None and not capsys.readouterr().out


def test_incomplete_builtin_readback_is_rejected(generated, monkeypatch):
    monkeypatch.setattr(InMemoryVectorStore, "get_by_ids", lambda *args: [])
    with pytest.raises(EmbeddingError, match="^invalid_index_cardinality$"):
        build(generated)


def test_default_count_still_rejects_missing_vectors(generated):
    model, result, data = generated
    source, _, _, _, root = data
    with pytest.raises(EmbeddingError, match="^invalid_index_cardinality$"):
        build_index(model, replace(result, records=result.records[:-1]), [source], root)


def test_default_count_builds_complete_validated_index(generated):
    model, result, data = generated
    source, chunks, _, _, root = data
    _, metrics = build_index(model, result, [source], root)
    assert metrics["vector_count"] == len(chunks)


@pytest.mark.parametrize("failure", [False, True])
def test_index_cli_summary_or_failure_only(monkeypatch, capsys, failure):
    from app.embeddings import __main__ as cli

    monkeypatch.setattr("sys.argv", ["embeddings", "index"])
    monkeypatch.setattr(local, "LocalEmbeddings", FakeModel)
    monkeypatch.setattr(cli, "load_sources", lambda path: [])
    monkeypatch.setattr(generation, "generate_corpus", lambda *args: SimpleNamespace(metrics={"generation_seconds": 1.0}))

    def construct(*args):
        if failure:
            raise EmbeddingError("invalid_index_association")
        return InMemoryVectorStore(FakeModel()), {"document_count": 388, "vector_count": 388}

    monkeypatch.setattr(indexing, "build_index", construct)
    previous = logging.root.manager.disable
    try:
        code = cli.main()
    finally:
        logging.disable(previous)
    output = json.loads(capsys.readouterr().out)
    assert code == (1 if failure else 0)
    assert "documents" not in output and "vectors" not in output
    if failure:
        assert output == {"status": "failed", "error": "invalid_index_association"}
    else:
        assert output["status"] == "complete" and output["document_count"] == 388


def test_configuration_drift_after_validation_still_rejects_index(generated, monkeypatch):
    model, _, _ = generated
    original = indexing.validate_corpus

    def validate_then_change(*args, **kwargs):
        validated = original(*args, **kwargs)
        model.configuration = {"changed_after_validation": True}
        return validated

    monkeypatch.setattr(indexing, "validate_corpus", validate_then_change)
    with pytest.raises(EmbeddingError, match="^embedding_configuration_changed$"):
        build(generated)


def test_index_metrics_keep_verified_digest_after_store_readback(generated, monkeypatch):
    _, corpus, _ = generated
    digest = corpus.metrics["association_sha256"]
    original = InMemoryVectorStore.get_by_ids

    def read_then_change(store, ids):
        documents = original(store, ids)
        corpus.metrics["association_sha256"] = "0" * 64
        return documents

    monkeypatch.setattr(InMemoryVectorStore, "get_by_ids", read_then_change)
    _, metrics = build(generated)
    assert metrics["association_sha256"] == digest
