"""Synthetic unit tests and explicitly enabled offline real-model integration tests."""

import hashlib
import json
import os
from pathlib import Path
import socket

import pytest

from app.embeddings import assets
from app.embeddings.assets import EmbeddingError
from app.embeddings.local import (
    BATCH_SIZE, DIMENSIONS, LocalEmbeddings, MAX_TOKENS, QUERY_PREFIX, prepare_input,
)
from app.embeddings.preflight import length_statistics, load_chunks, preflight
from app.ingestion import chunking
from test_chunking import fixture_snapshot


@pytest.fixture
def tiny_model(tmp_path, monkeypatch):
    root = tmp_path / "models"
    directory = root / assets.REVISION
    contents = {"config.json": b'{}', "model.safetensors": b"synthetic weights"}
    lock = {"model_id": assets.MODEL_ID, "revision": assets.REVISION,
            "files": {name: {"size": len(data), "sha256": hashlib.sha256(data).hexdigest()}
                      for name, data in contents.items()}}
    monkeypatch.setattr(assets, "MODEL_ROOT", root)
    monkeypatch.setattr(assets, "MODEL_DIR", directory)
    monkeypatch.setattr(assets, "model_lock", lambda: lock)
    return directory, contents


def write_model(directory, contents):
    directory.mkdir(parents=True)
    for name, content in contents.items():
        (directory / name).write_bytes(content)


def test_model_hashes_sizes_and_membership(tiny_model):
    directory, contents = tiny_model
    write_model(directory, contents)
    assert assets.verify_model(directory)["payload_bytes"] == sum(map(len, contents.values()))
    (directory / "config.json").write_bytes(b'[]')
    with pytest.raises(EmbeddingError, match="^invalid_local_model$"):
        assets.verify_model(directory)


@pytest.mark.parametrize("corruption", ["missing", "extra", "symlink", "oversize", "directory"])
def test_invalid_artifacts_fail_closed(tiny_model, corruption, tmp_path):
    directory, contents = tiny_model
    write_model(directory, contents)
    target = directory / "config.json"
    if corruption == "extra":
        (directory / "unapproved.py").write_text("raise RuntimeError")
    elif corruption == "oversize":
        target.write_bytes(b"x" * 1000)
    else:
        target.unlink()
        if corruption == "symlink":
            other = tmp_path / "other.json"
            other.write_bytes(b'{}')
            target.symlink_to(other)
        elif corruption == "directory":
            target.mkdir()
    with pytest.raises(EmbeddingError, match="^invalid_local_model$"):
        assets.verify_model(directory)


def test_pinned_acquisition_and_no_redownload(tiny_model, monkeypatch):
    import huggingface_hub

    directory, contents = tiny_model
    calls = []

    def download(**kwargs):
        calls.append(kwargs)
        assert kwargs["revision"] == assets.REVISION
        assert kwargs["repo_id"] == assets.MODEL_ID
        assert kwargs["token"] is False
        assert kwargs["endpoint"] == "https://huggingface.co"
        stage = kwargs["local_dir"]
        (stage / ".cache").mkdir(exist_ok=True)
        (stage / kwargs["filename"]).write_bytes(contents[kwargs["filename"]])

    monkeypatch.setattr(huggingface_hub, "hf_hub_download", download)
    assets.acquire_model()
    assert directory.is_dir()
    assert {c["filename"] for c in calls} == set(contents)
    assert not list(directory.parent.glob(".pending-*"))
    assets.acquire_model()
    assert len(calls) == len(contents)


@pytest.mark.parametrize("failure", ["network", "corrupt"])
def test_failed_acquisition_never_exposes_partial_model(tiny_model, monkeypatch, failure):
    import huggingface_hub

    directory, _ = tiny_model

    def download(**kwargs):
        if failure == "network":
            raise RuntimeError("secret upstream message")
        stage = kwargs["local_dir"]
        (stage / ".cache").mkdir(exist_ok=True)
        (stage / kwargs["filename"]).write_bytes(b"corrupt")

    monkeypatch.setattr(huggingface_hub, "hf_hub_download", download)
    with pytest.raises(EmbeddingError) as error:
        assets.acquire_model()
    assert "secret" not in str(error.value)
    assert not directory.exists()
    assert not list(directory.parent.glob(".pending-*"))


def test_environment_overrides_inherited_online_and_tracing_settings(monkeypatch):
    monkeypatch.setenv("HF_HUB_OFFLINE", "0")
    monkeypatch.setenv("LANGSMITH_TRACING", "true")
    monkeypatch.setenv("LANGCHAIN_TRACING_V2", "true")
    assets.configure_environment(offline=True)
    assert os.environ["HF_HUB_OFFLINE"] == "1"
    assert os.environ["TRANSFORMERS_OFFLINE"] == "1"
    assert os.environ["LANGSMITH_TRACING"] == "false"
    assert os.environ["LANGCHAIN_TRACING_V2"] == "false"
    assert os.environ["HF_HUB_DISABLE_IMPLICIT_TOKEN"] == "1"


@pytest.mark.parametrize("text", [None, 1, "", " \n\t", "x" * 65537])
def test_invalid_inputs(text):
    with pytest.raises(EmbeddingError, match="^invalid_embedding_input$"):
        prepare_input(text)


def test_input_preparation_preserves_source_and_adds_query_instruction_once():
    original = "Heading\nLLM01:2025 naïve security"
    assert prepare_input(original) == original.replace("\n", " ")
    assert prepare_input(original, query=True) == QUERY_PREFIX + original.replace("\n", " ")
    assert "\n" in original


@pytest.mark.parametrize("vectors,count", [
    ([], 1), ([[0.0] * DIMENSIONS], 1), ([[float('nan')] * DIMENSIONS], 1),
    ([[float('inf')] * DIMENSIONS], 1), ([[1.0]], 1),
])
def test_invalid_vectors(vectors, count):
    with pytest.raises(EmbeddingError, match="^invalid_embedding_vectors$"):
        LocalEmbeddings._validate_vectors(vectors, count)


@pytest.mark.parametrize("query", [False, True])
def test_upstream_inference_errors_are_sanitized(query):
    from types import SimpleNamespace

    def fail(*args):
        raise RuntimeError("sensitive document excerpt")

    model = LocalEmbeddings.__new__(LocalEmbeddings)
    model._prepare = lambda texts, **kwargs: texts
    model._hf = SimpleNamespace(embed_query=fail, embed_documents=fail)
    with pytest.raises(EmbeddingError, match="^local_embedding_failed$"):
        if query:
            model.embed_query("synthetic")
        else:
            model.embed_documents(["synthetic"])


@pytest.fixture
def synthetic_chunks(tmp_path):
    source, _ = fixture_snapshot(tmp_path, [
        "LLM01:2025 Synthetic Risk\nDescription\n" + "Protect the security boundary. " * 100,
        "Continued synthetic evidence.\nPrevention and Mitigation Strategies\nValidate inputs.",
    ])
    chunking.chunk_document(source, tmp_path)
    return source, tmp_path


def test_snapshot_preserves_all_metadata_and_preflight_records_overflow(synthetic_chunks):
    source, root = synthetic_chunks
    chunks, _, _ = load_chunks(source, root)
    before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}

    class Counter:
        configuration = {}
        configuration_fingerprint = "synthetic"

        def token_count(self, text):
            return 513 if text == chunks[0].text else 512

    report = preflight(Counter(), [source], root)
    assert report["overall"]["count"] == len(chunks)
    assert report["status"] == "overflow"
    assert [r["chunk_id"] for r in report["overflowing_chunks"]] == [chunks[0].chunk_id]
    assert report["overflowing_chunks"][0]["pdf_pages"] == chunks[0].pdf_pages
    assert before == {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}


@pytest.mark.parametrize("corruption", ["pointer", "pointer_size", "pointer_symlink", "hash", "identity", "provenance"])
def test_snapshot_corruption_is_rejected(synthetic_chunks, corruption):
    source, root = synthetic_chunks
    directory = root / source.source_id / source.version / "chunking"
    pointer = directory / "current.json"
    run = directory / "runs" / json.loads(pointer.read_text())["run_id"]
    if corruption == "pointer":
        pointer.write_text('{"run_id":"../../escape"}')
    elif corruption == "pointer_size":
        pointer.write_text(" " * 1025)
    elif corruption == "pointer_symlink":
        other = directory / "other.json"
        other.write_bytes(pointer.read_bytes())
        pointer.unlink()
        pointer.symlink_to(other)
    else:
        file = run / "chunks.jsonl"
        lines = file.read_bytes().splitlines()
        item = json.loads(lines[0])
        if corruption == "provenance":
            item["source_spans"][0]["start"] += 1
            item["source_spans"][0]["end"] += 1
            item["chunk_id"] = hashlib.sha256(chunking.canonical({k:v for k,v in item.items() if k != "chunk_id"})).hexdigest()
        else:
            item["chunk_id"] = "0" * 64
        lines[0] = chunking.canonical(item)
        file.write_bytes(b"\n".join(lines) + b"\n")
        if corruption != "hash":
            report = json.loads((run / "chunking.json").read_bytes())
            report["chunks_sha256"] = hashlib.sha256(file.read_bytes()).hexdigest()
            (run / "chunking.json").write_text(json.dumps(report))
    with pytest.raises(EmbeddingError, match="^invalid_chunk_snapshot$"):
        load_chunks(source, root)


def test_length_statistics_nearest_rank():
    assert length_statistics(list(range(1, 101))) == {
        "count": 100, "min": 1, "median": 50.5, "p95": 95, "max": 100}


@pytest.fixture(scope="module")
def real_model():
    if os.environ.get("RUN_LOCAL_EMBEDDING_TESTS") != "1":
        pytest.skip("set RUN_LOCAL_EMBEDDING_TESTS=1 after explicit model acquisition")
    # Fail socket connection attempts during both model loading and inference.
    original_connect = socket.socket.connect
    original_connect_ex = socket.socket.connect_ex

    def deny(*args, **kwargs):
        raise AssertionError("network access during offline model test")

    socket.socket.connect = socket.socket.connect_ex = deny
    try:
        yield LocalEmbeddings()
    finally:
        socket.socket.connect = original_connect
        socket.socket.connect_ex = original_connect_ex


def test_real_cpu_configuration(real_model):
    assert real_model._model.device.type == "cpu"
    assert real_model._hf.encode_kwargs["batch_size"] == BATCH_SIZE == 8
    assert real_model._model.max_seq_length == MAX_TOKENS == 512
    assert real_model._model.get_sentence_embedding_dimension() == DIMENSIONS == 384
    assert all(str(p.dtype) == "torch.float32" for p in real_model._model.parameters())


@pytest.mark.parametrize("query", [False, True])
def test_real_exact_tokens_match_forward_pass_with_unicode_newlines_and_padding(real_model, query):
    text = "  Héading\nLLM01:2025 / AC.1.2 — validate K and İ.\n漢字 [MASK]  "
    expected = real_model._token_ids(prepare_input(text, query=query))
    captured = []

    def capture(module, args, kwargs):
        captured.extend(row[mask.bool()].tolist() for row, mask in
                        zip(kwargs["input_ids"], kwargs["attention_mask"], strict=True))

    handle = real_model._transformer.auto_model.register_forward_pre_hook(capture, with_kwargs=True)
    try:
        if query:
            real_model.embed_query(text)
        else:
            real_model.embed_documents([text, "Short input"])
    finally:
        handle.remove()
    assert expected in captured
    assert real_model.token_count(text, query=query) == len(expected)


def test_real_512_accepted_513_rejected_before_inference(real_model, monkeypatch):
    text = "security " * 510
    assert real_model.token_count(text) == 512
    vectors = real_model.embed_documents([text] * 8)
    assert len(vectors) == 8
    assert all(len(v) == 384 for v in vectors)
    assert real_model.token_count(text + "security") == 513

    def fail(*args, **kwargs):
        pytest.fail("oversized input reached model inference")

    monkeypatch.setattr(real_model._transformer.auto_model, "forward", fail)
    with pytest.raises(EmbeddingError, match="^embedding_token_limit$"):
        real_model.embed_documents(["short", text + "security"])
    with pytest.raises(EmbeddingError, match="^embedding_token_limit$"):
        real_model.embed_query(text)  # Prefix makes the complete query exceed 512.
    # Even bypassing the application precheck cannot silently truncate.
    with pytest.raises(EmbeddingError, match="^embedding_token_limit$"):
        real_model._hf.embed_documents([text + "security"])


def test_real_character_cap_does_not_imply_token_fit(real_model):
    text = "Table of Contents\n" + "." * 1200
    assert len(text) < 1600
    assert real_model.token_count(text) > 512
    with pytest.raises(EmbeddingError, match="^embedding_token_limit$"):
        real_model.embed_documents([text])


def test_real_query_limit_includes_instruction(real_model):
    prefix_tokens = len(real_model._token_ids(QUERY_PREFIX)) - 2
    text = "security " * (510 - prefix_tokens)
    assert real_model.token_count(text, query=True) == 512
    assert len(real_model.embed_query(text)) == DIMENSIONS
    with pytest.raises(EmbeddingError, match="^embedding_token_limit$"):
        real_model.embed_query(text + "security")


def test_real_drift_is_rejected(real_model, monkeypatch):
    monkeypatch.setattr(real_model._transformer, "max_seq_length", 3)
    with pytest.raises(EmbeddingError, match="^embedding_token_mismatch$"):
        real_model.embed_documents(["A longer synthetic security input"])


def test_real_deterministic_embeddings(real_model):
    first = real_model.embed_query("How to restrict tool permissions?")
    second = real_model.embed_query("How to restrict tool permissions?")
    assert first == pytest.approx(second, abs=1e-6)
