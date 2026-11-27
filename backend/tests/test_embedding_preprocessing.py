"""Synthetic source-bound TOC preprocessing and real forward-input regressions."""

from copy import deepcopy
import hashlib
import json

import pytest

from app.embeddings import preprocessing
from app.embeddings.assets import EmbeddingError
from app.embeddings.local import LocalEmbeddings, prepare_input
from app.embeddings.preflight import preflight
from app.embeddings.preprocessing import prepare_chunk_input, text_hash
from app.ingestion import chunking
from test_chunking import fixture_snapshot
from test_embeddings import real_model


@pytest.fixture
def toc_snapshot(tmp_path, monkeypatch):
    first = "C2.1 Synthetic controls " + "." * 1000 + " 16"
    second = "C2.2 Other controls " + "." * 16 + " 17"
    toc = ("Table of Contents\n" + first + "\n"
           "Keep ellipses ..., 1.2.3 and 192.0.2.1.\n"
           "Technical literal ........suffix without a page target.\n" + second)
    texts = ["Synthetic cover", toc + "\nOutside verified range ........ 7",
             "About the synthetic standard.\nRetain ..., 1.2.3, 192.0.2.1 and https://example.org/a.b.\n"
             "Prose example ........ 7\nCopyright and license information."]
    source, _ = fixture_snapshot(tmp_path, texts, source_id="owasp-aisvs")
    chunking.chunk_document(source, tmp_path)
    metadata, pages = chunking.load_snapshot(source, tmp_path)
    chunks, _ = chunking.make_chunks(source, metadata, pages, chunking.ChunkConfig())
    policy = deepcopy(preprocessing.load_policy())
    policy.update({"source_id": source.source_id, "source_version": source.version,
                   "document_sha256": source.sha256,
                   "extraction_sha256": metadata["extraction"]["pages_sha256"],
                   "pages": {"2": {"start": toc.index(first), "end": len(toc),
                                    "text_sha256": text_hash(pages[1].text)}}})
    # Production policy stays pinned; synthetic fixtures explicitly substitute its scope.
    monkeypatch.setattr(preprocessing, "load_policy", lambda: deepcopy(policy))
    return source, pages, chunks, policy, tmp_path


def test_production_policy_is_pinned_to_reviewed_edition_and_ranges():
    policy = preprocessing.load_policy()
    assert policy["version"] == "aisvs-1.01-toc-leaders-v1"
    assert policy["source_id"] == "owasp-aisvs"
    assert policy["source_version"] == "1.01"
    assert policy["document_sha256"] == "4fe4d0189e2603f29fb0edfb4889aca9636134398abf1aa57b587fb630fcce43"
    assert set(policy["pages"]) == {"2", "3", "4", "5"}
    assert all(len(p["text_sha256"]) == 64 for p in policy["pages"].values())


def test_mixed_toc_prose_punctuation_and_provenance_are_preserved(toc_snapshot):
    _, pages, chunks, _, _ = toc_snapshot
    before = [c.model_dump(mode="json") for c in chunks]
    page_before = [p.model_dump(mode="json") for p in pages]
    views = [prepare_chunk_input(c, pages) for c in chunks]
    assert sum(len(v.replacements) for v in views) == 2
    assert any(2 in c.pdf_pages and 3 in c.pdf_pages for c in chunks)
    for c, view in zip(chunks, views, strict=True):
        expected = c.text.replace("." * 1000, " ").replace("." * 16, " ")
        assert view.text == expected
        assert view.original_text_sha256 == text_hash(c.text)
        assert view.embedding_text_sha256 == text_hash(expected)
        for left, right, page, start, end in view.replacements:
            assert page == 2
            assert c.text[left:right] == pages[page-1].text[start:end]
            assert set(c.text[left:right]) == {"."}
    combined = "\n".join(v.text for v in views)
    for retained in ("...", "1.2.3", "192.0.2.1", "https://example.org/a.b.",
                     "Prose example ........ 7", "Outside verified range ........ 7",
                     "Copyright and license information."):
        assert retained in combined
    assert [c.model_dump(mode="json") for c in chunks] == before
    assert [p.model_dump(mode="json") for p in pages] == page_before


@pytest.mark.parametrize("field,value", [
    ("source_id", "owasp-llm-top10"), ("source_id", "owasp-agentic-top10"),
    ("version", "other"), ("sha256", "b" * 64),
])
def test_unrelated_sources_editions_and_documents_are_unchanged(toc_snapshot, field, value):
    _, pages, chunks, _, _ = toc_snapshot
    for c in chunks:
        other = c.model_copy(deep=True)
        other.source = other.source.model_copy(update={field: value})
        view = prepare_chunk_input(other, pages)
        assert view.text == other.text
        assert not view.replacements


def test_other_extraction_is_not_preprocessed(toc_snapshot):
    _, pages, chunks, _, _ = toc_snapshot
    c = chunks[0].model_copy(update={"extraction_sha256": "b" * 64})
    assert prepare_chunk_input(c, pages).text == c.text


@pytest.mark.parametrize("corruption", ["page_hash", "missing_page", "chunk_id", "span", "body"])
def test_scope_provenance_corruption_fails_closed(toc_snapshot, corruption):
    _, pages, chunks, _, _ = toc_snapshot
    c = next(c for c in chunks if 2 in c.pdf_pages).model_copy(deep=True)
    pages = [p.model_copy(deep=True) for p in pages]
    if corruption == "page_hash":
        pages[1].text += "corruption"
    elif corruption == "missing_page":
        pages = [p for p in pages if p.pdf_page_number != 2]
    elif corruption == "chunk_id":
        c.chunk_id = "0" * 64
    elif corruption == "body":
        c.body += "corruption"
    else:
        index = next(i for i,s in enumerate(c.source_spans) if s.pdf_page_number == 2)
        span = c.source_spans[index]
        c.source_spans[index] = span.model_copy(update={"start": span.start + 1, "end": span.end + 1})
        c.chunk_id = hashlib.sha256(chunking.canonical(c.model_dump(mode="json", exclude={"chunk_id"}))).hexdigest()
    with pytest.raises(EmbeddingError, match="^invalid_toc_provenance$"):
        prepare_chunk_input(c, pages)


def test_policy_version_and_scope_change_configuration_fingerprint(toc_snapshot):
    _, _, _, policy, _ = toc_snapshot
    model = LocalEmbeddings.__new__(LocalEmbeddings)
    model.artifacts = {"sha256": {"model.safetensors": "a" * 64}}
    first = model.configuration_fingerprint
    assert model.configuration_fingerprint == first
    assert model.configuration["document_preprocessing"]["scope"]["version"] == policy["version"]
    policy["version"] = "aisvs-1.01-toc-leaders-v2"
    assert model.configuration_fingerprint != first
    policy["version"] = "aisvs-1.01-toc-leaders-v1"
    assert model.configuration_fingerprint == first
    policy["pages"]["2"]["start"] += 1
    assert model.configuration_fingerprint != first
    assert "/Users/" not in json.dumps(model.configuration)


def test_preflight_hashes_transformed_inputs_separately_and_does_not_write(toc_snapshot):
    source, pages, _, _, root = toc_snapshot
    before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}

    class Counter:
        configuration = {"policy": "synthetic"}
        configuration_fingerprint = "synthetic"

        def token_count(self, text):
            return len(text)

    report = preflight(Counter(), [source], root)
    assert report["transformed_chunks"] > 0
    for row in report["chunks"]:
        if row["replacements"]:
            assert row["original_text_sha256"] != row["embedding_text_sha256"]
            assert row["prepared_input_sha256"] != row["embedding_text_sha256"]
            assert row["original_tokens"] > row["tokens"]
    assert before == {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}


def test_real_transformed_text_matches_langchain_and_transformer_input(toc_snapshot, real_model, monkeypatch):
    _, pages, chunks, _, _ = toc_snapshot
    originals = [c.model_dump(mode="json") for c in chunks]
    views = [prepare_chunk_input(c, pages) for c in chunks]
    assert any(real_model.token_count(c.text) > 512 for c in chunks)
    assert all(real_model.token_count(v.text) <= 512 for v in views)
    expected_texts = [prepare_input(v.text) for v in views]
    expected_ids = [real_model._token_ids(t) for t in expected_texts]
    captured_texts, captured_ids = [], []
    original_embed = type(real_model._hf).embed_documents

    def spy(instance, texts):
        captured_texts.extend(texts)
        return original_embed(instance, texts)

    def capture(module, args, kwargs):
        captured_ids.extend(row[mask.bool()].tolist() for row, mask in
                            zip(kwargs["input_ids"], kwargs["attention_mask"], strict=True))

    monkeypatch.setattr(type(real_model._hf), "embed_documents", spy)
    handle = real_model._transformer.auto_model.register_forward_pre_hook(capture, with_kwargs=True)
    try:
        vectors = real_model.embed_chunks(chunks, pages)
    finally:
        handle.remove()
    assert len(vectors) == len(chunks)
    assert captured_texts == expected_texts
    assert sorted(captured_ids) == sorted(expected_ids)
    assert originals == [c.model_dump(mode="json") for c in chunks]


def test_real_unrelated_input_and_query_still_reject_overflow(toc_snapshot, real_model):
    _, pages, chunks, _, _ = toc_snapshot
    c = next(c for c in chunks if real_model.token_count(c.text) > 512).model_copy(deep=True)
    c.source = c.source.model_copy(update={"source_id": "owasp-llm-top10"})
    with pytest.raises(EmbeddingError, match="^embedding_token_limit$"):
        real_model.embed_chunks([c], pages)
    with pytest.raises(EmbeddingError, match="^embedding_token_limit$"):
        real_model.embed_query(c.text)
