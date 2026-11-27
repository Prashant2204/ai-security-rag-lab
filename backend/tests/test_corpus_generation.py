"""Corpus cardinality, vector association, all-or-nothing failures and offline inference."""

from dataclasses import FrozenInstanceError
import hashlib
import json
import logging
import math
import random
from types import SimpleNamespace

import pytest

from app.embeddings import generation, local
from app.embeddings.assets import EmbeddingError
from app.embeddings.generation import generate_corpus
from app.embeddings.preflight import load_chunks
from app.embeddings.preprocessing import prepare_chunk_input, text_hash
from app.ingestion import chunking
from test_chunking import fixture_snapshot
from test_embeddings import real_model


def unit_vector(text):
    values = [random.Random(text_hash(text) + str(i)).uniform(-1, 1) for i in range(384)]
    norm = math.sqrt(math.fsum(x*x for x in values))
    return [x/norm for x in values]


class FakeModel:
    def __init__(self):
        self.configuration = {"test_configuration": "stable"}
        self.calls = []

    @property
    def configuration_fingerprint(self):
        return hashlib.sha256(chunking.canonical(self.configuration)).hexdigest()

    def token_count(self, text):
        return 42

    def embed_documents(self, texts):
        self.calls.append(list(texts))
        return [unit_vector(t) for t in texts]


@pytest.fixture
def corpus(tmp_path):
    text = "LLM01:2025 Synthetic Risk\nDescription\n" + "\n\n".join(
        f"Synthetic requirement {i}: " + "Validate a bounded security input. " * 30
        for i in range(24))
    source, _ = fixture_snapshot(tmp_path, [text])
    chunking.chunk_document(source, tmp_path)
    chunks, snapshot, pages = load_chunks(source, tmp_path)
    assert len(chunks) > 8
    return source, chunks, snapshot, pages, tmp_path


def run(model, corpus, **kwargs):
    source, chunks, _, _, root = corpus
    return generate_corpus(model, [source], root,
                           expected_chunks=kwargs.get("expected_chunks", len(chunks)))


def test_one_vector_per_chunk_association_and_no_persistence(corpus):
    source, chunks, snapshot, pages, root = corpus
    before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
    model = FakeModel()
    result = run(model, corpus)
    assert len(result.records) == len(chunks)
    assert all(0 < len(batch) <= 8 for batch in model.calls)
    assert len(model.calls) == math.ceil(len(chunks)/8)
    assert [r.chunk_id for r in result.records] == [c.chunk_id for c in chunks]
    for record, chunk in zip(result.records, chunks, strict=True):
        view = prepare_chunk_input(chunk, pages)
        assert record.vector == pytest.approx(unit_vector(view.text))
        assert record.configuration_fingerprint == model.configuration_fingerprint
        assert record.chunks_sha256 == snapshot["chunks_sha256"]
        assert record.source_id == source.source_id and record.source_version == source.version
        assert record.original_text_sha256 == text_hash(chunk.text)
        assert record.embedding_text_sha256 == text_hash(view.text)
        assert record.prepared_input_sha256 == text_hash(local.prepare_input(view.text))
        assert len(record.vector) == 384 and all(math.isfinite(x) for x in record.vector)
        assert math.isclose(math.sqrt(math.fsum(x*x for x in record.vector)), 1, abs_tol=1e-5)
    summary = result.summary()
    assert summary["vector_count"] == len(chunks)
    assert summary["vector_statistics"]["zero_vectors"] == 0
    assert summary["vector_statistics"]["components"] == 384*len(chunks)
    assert "records" not in summary and "vectors" not in summary
    assert before == {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
    with pytest.raises(FrozenInstanceError):
        result.records[0].chunk_id = "0" * 64


@pytest.mark.parametrize("offset", [-1, 1])
def test_wrong_corpus_size_rejected_before_inference(corpus, offset):
    model = FakeModel()
    with pytest.raises(EmbeddingError, match="^corpus_count_mismatch$"):
        run(model, corpus, expected_chunks=len(corpus[1])+offset)
    assert not model.calls


def test_later_invalid_snapshot_prevents_all_inference(corpus):
    source, chunks, _, _, root = corpus
    model = FakeModel()
    missing = source.model_copy(update={"source_id": "missing-source"})
    with pytest.raises(EmbeddingError, match="^invalid_chunk_snapshot$"):
        generate_corpus(model, [source, missing], root, expected_chunks=len(chunks)+1)
    assert not model.calls


def test_duplicate_chunk_ids_rejected_before_inference(corpus, monkeypatch):
    source, chunks, snapshot, pages, root = corpus
    monkeypatch.setattr(generation, "load_chunks", lambda *args: (chunks+[chunks[0]], snapshot, pages))
    model = FakeModel()
    with pytest.raises(EmbeddingError, match="^duplicate_chunk_id$"):
        generate_corpus(model, [source], root, expected_chunks=len(chunks)+1)
    assert not model.calls


def test_overflow_rejected_before_inference(corpus):
    model = FakeModel()
    model.token_count = lambda text: 513
    with pytest.raises(EmbeddingError, match="^embedding_token_limit$"):
        run(model, corpus)
    assert not model.calls


@pytest.mark.parametrize("kind", ["short_count", "long_count", "dimensions", "nan", "inf", "zero", "unnormalized", "boolean", "text", "not_batch"])
def test_invalid_model_vectors_fail_without_result(corpus, kind):
    model = FakeModel()
    normal = model.embed_documents

    def invalid(texts):
        vectors = normal(texts)
        if kind == "short_count": return vectors[:-1]
        if kind == "long_count": return vectors + [vectors[0]]
        if kind == "not_batch": return None
        if kind == "dimensions": vectors[0] = vectors[0][:-1]
        elif kind == "nan": vectors[0][0] = float('nan')
        elif kind == "inf": vectors[0][0] = float('inf')
        elif kind == "zero": vectors[0] = [0.0]*384
        elif kind == "unnormalized": vectors[0] = [2*x for x in vectors[0]]
        elif kind == "boolean": vectors[0][0] = True
        elif kind == "text": vectors[0][0] = "sensitive text"
        return vectors

    model.embed_documents = invalid
    result = None
    with pytest.raises(EmbeddingError, match="^invalid_embedding_vectors$"):
        result = run(model, corpus)
    assert result is None


def test_mid_generation_failure_is_sanitized_and_exposes_no_partial_result(corpus, capsys):
    model = FakeModel()
    normal = model.embed_documents

    def fail_second(texts):
        if model.calls:
            raise RuntimeError("sensitive document excerpt and private path")
        return normal(texts)

    model.embed_documents = fail_second
    result = None
    with pytest.raises(EmbeddingError, match="^corpus_generation_failed$"):
        result = run(model, corpus)
    assert result is None and len(model.calls) == 1
    assert not capsys.readouterr().out


def test_configuration_drift_discards_completed_batches(corpus):
    model = FakeModel()
    normal = model.embed_documents

    def drift(texts):
        vectors = normal(texts)
        model.configuration = {"changed": True}
        return vectors

    model.embed_documents = drift
    with pytest.raises(EmbeddingError, match="^embedding_configuration_changed$"):
        run(model, corpus)


@pytest.mark.parametrize("failure", [False, True])
def test_generation_cli_outputs_only_complete_summary_or_sanitized_failure(monkeypatch, capsys, failure):
    from app.embeddings import __main__ as cli

    monkeypatch.setattr("sys.argv", ["embeddings", "generate"])
    monkeypatch.setattr(local, "LocalEmbeddings", FakeModel)
    monkeypatch.setattr(cli, "load_sources", lambda path: [])

    def generate(*args, **kwargs):
        if failure:
            raise EmbeddingError("corpus_generation_failed")
        return SimpleNamespace(summary=lambda: {"status": "complete", "vector_count": 388})

    monkeypatch.setattr(generation, "generate_corpus", generate)
    previous_disable = logging.root.manager.disable
    try:
        status = cli.main()
    finally:
        # CLI logging policy is process-wide; do not leak it into unrelated tests.
        logging.disable(previous_disable)
    assert status == (1 if failure else 0)
    output = json.loads(capsys.readouterr().out)
    if failure:
        assert output == {"status": "failed", "error": "corpus_generation_failed"}
    else:
        assert output["status"] == "complete" and output["vector_count"] == 388
        assert "records" not in output and "vectors" not in output


def test_real_offline_generation_preserves_vector_order_and_inputs(tmp_path, real_model):
    paragraphs = [f"Synthetic {name}: " + phrase*90 for name, phrase in [
        ("alpha", "Validate input. "), ("beta", "Enforce access. "), ("gamma", "Check evidence. ")]]
    source, _ = fixture_snapshot(tmp_path, ["\n\n".join(paragraphs)])
    chunking.chunk_document(source, tmp_path)
    chunks, _, pages = load_chunks(source, tmp_path)
    before = [c.model_dump(mode="json") for c in chunks]
    result = generate_corpus(real_model, [source], tmp_path, expected_chunks=len(chunks))
    assert len(result.records) == len(chunks)
    for record, chunk in zip(result.records, chunks, strict=True):
        view = prepare_chunk_input(chunk, pages)
        alone = real_model.embed_documents([view.text])[0]
        assert record.vector == pytest.approx(alone, abs=1e-6)
        assert record.tokens == real_model.token_count(view.text) <= 512
        assert record.configuration_fingerprint == real_model.configuration_fingerprint
    assert before == [c.model_dump(mode="json") for c in chunks]
