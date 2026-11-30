"""Hand-calculated metrics, source-bound labels and evaluator regression coverage."""

from copy import deepcopy
from collections import Counter
import hashlib
import json
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from langchain_core.vectorstores import InMemoryVectorStore

from app.embeddings import evaluation
from app.embeddings.assets import EmbeddingError
from support import QueryModel, entry


@pytest.fixture
def labeled():
    model = QueryModel()
    store = InMemoryVectorStore(model)
    records, pages, questions = {}, {}, []
    for category in evaluation.CATEGORIES:
        if category != "unsupported":
            source_id = evaluation.SOURCE_IDS[category]
            record = entry(category, "Evidence", [1.]+[0.]*383,
                           model.configuration_fingerprint)["metadata"]
            record["text"] = "Evidence"
            record["source"].update(source_id=source_id, sha256="document", version="1")
            record["extraction_sha256"] = "extraction"
            record["source_spans"] = [{"pdf_page_number": 1, "start": 0, "end": 8,
                                       "body_start": 0, "body_end": 8}]
            record.pop("embedding")
            records[category] = record
            pages[source_id, 1] = "Evidence"
            store.store[category] = entry(category, "Evidence", [1.]+[0.]*383,
                                          model.configuration_fingerprint)
            store.store[category]["metadata"] = {**deepcopy(record), "embedding": {
                "configuration_fingerprint": model.configuration_fingerprint,
                "original_text_sha256": hashlib.sha256(b"Evidence").hexdigest()}}
        for i in range(10):
            groups = [] if category == "unsupported" else [{
                "group_id": f"{category}-{i}", "expected": "An original paraphrase.",
                "source_id": source_id, "version": "1", "document_sha256": "document",
                "extraction_sha256": "extraction", "chunk_ids": [category],
                "spans": [{"pdf_page_number": 1, "start": 0, "end": 8,
                           "text_sha256": hashlib.sha256(b"Evidence").hexdigest()}]}]
            questions.append({"id": f"{category}-{i}", "question": f"Question {category} {i}",
                              "category": category, "split": evaluation.SPLITS[i % 2],
                              "evidence_groups": groups, "unsupported_reason": "Outside corpus."})
    return store, {"schema_version": "1", "dataset_id": "synthetic", "questions": questions}, records, pages


def test_metrics_use_evidence_groups_not_overlapping_chunk_count():
    groups = [{"group_id": "one", "chunk_ids": ["a", "b"]},
              {"group_id": "two", "chunk_ids": ["c"]}]
    metrics = evaluation.score_groups(groups, ["wrong", "b", "a", "other", "x", "c"])
    assert metrics == {"hit_at_1": 0., "hit_at_3": 1., "hit_at_5": 1.,
                       "recall_at_5": .5, "mrr_at_5": .5, "missing_groups": ["two"]}
    assert evaluation.score_groups(groups, ["wrong"])["mrr_at_5"] == 0
    assert evaluation.score_groups(groups, ["c", "b"])["recall_at_5"] == 1
    assert evaluation.score_groups(groups, [None, "b"])["mrr_at_5"] == .5


def test_evaluation_separates_unsupported_and_held_out_and_preserves_inputs(labeled):
    store, dataset, records, pages = labeled
    before = deepcopy((dataset, records, pages, store.store))
    report = evaluation.evaluate(store, dataset, records, pages)
    for split in evaluation.SPLITS:
        summary = report["summaries"][split]
        assert summary["supported_questions"] == 15
        assert summary["supported"]["hit_at_5"] == 1
        assert summary["supported"]["recall_at_5"] == 1
        assert summary["provenance"] == {"valid": 60, "total": 60, "integrity": 1}
        assert summary["unsupported"]["returned_neighbors"] == 5
        assert summary["unsupported"]["empty_results"] == 0
        assert summary["latency_ms"]["p95"] >= summary["latency_ms"]["median"]
    assert len(store.embedding.queries) == 40
    assert (dataset, records, pages, store.store) == before
    assert all(r["metrics"] is None for r in report["questions"] if r["category"] == "unsupported")
    assert "Evidence" not in json.dumps(report)


@pytest.mark.parametrize("mutation", [
    lambda d: d["questions"].pop(),
    lambda d: d["questions"][0].update(split="held_out"),
    lambda d: d["questions"][0].update(question=""),
    lambda d: d["questions"][-1].update(evidence_groups=[{}]),
    lambda d: d["questions"][0]["evidence_groups"][0].update(chunk_ids=["stale"]),
    lambda d: d["questions"][0]["evidence_groups"][0].update(version="old"),
    lambda d: d["questions"][0]["evidence_groups"][0].update(document_sha256="bad"),
    lambda d: d["questions"][0]["evidence_groups"][0].update(extraction_sha256="bad"),
    lambda d: d["questions"][0]["evidence_groups"][0]["spans"][0].update(start=-1),
    lambda d: d["questions"][0]["evidence_groups"][0]["spans"][0].update(text_sha256="bad"),
])
def test_invalid_or_stale_labels_rejected_before_queries(labeled, mutation):
    store, dataset, records, pages = labeled
    mutation(dataset)
    with pytest.raises(EmbeddingError, match="^invalid_evaluation_dataset$"):
        evaluation.evaluate(store, dataset, records, pages)
    assert not store.embedding.queries


def test_equivalence_membership_must_include_all_overlapping_chunks(labeled):
    store, dataset, records, pages = labeled
    records["equivalent"] = {**deepcopy(records["llm"]), "chunk_id": "equivalent"}
    with pytest.raises(EmbeddingError, match="^invalid_evaluation_dataset$"):
        evaluation.validate_dataset(dataset, records, pages)
    for q in dataset["questions"]:
        if q["category"] == "llm":
            q["evidence_groups"][0]["chunk_ids"].append("equivalent")
    evaluation.validate_dataset(dataset, records, pages)


@pytest.mark.parametrize("field", ["text", "source_spans", "source", "fingerprint", "hash"])
def test_provenance_detects_corruption(labeled, field):
    store, _, records, _ = labeled
    result = {"text": "Evidence", "metadata": deepcopy(store.store["llm"]["metadata"])}
    assert evaluation.provenance_valid(result, records["llm"], store.embedding.configuration_fingerprint)
    if field == "text":
        result["text"] = "changed"
    elif field in ("source", "source_spans"):
        result["metadata"][field] = {}
    else:
        key = "configuration_fingerprint" if field == "fingerprint" else "original_text_sha256"
        result["metadata"]["embedding"][key] = "changed"
    assert not evaluation.provenance_valid(result, records["llm"], store.embedding.configuration_fingerprint)


def test_late_failure_does_not_return_partial_report(labeled, capsys):
    store, dataset, records, pages = labeled
    original = evaluation.retrieve
    calls = 0

    def fail_late(*args, **kwargs):
        nonlocal calls
        calls += 1
        if calls == 3:
            raise EmbeddingError("retrieval_failed")
        return original(*args, **kwargs)

    with patch.object(evaluation, "retrieve", fail_late):
        with pytest.raises(EmbeddingError, match="retrieval_failed"):
            evaluation.evaluate(store, dataset, records, pages)
    assert calls == 3 and capsys.readouterr().out == ""


def test_invalid_provenance_is_measured_and_receives_no_relevance_credit(labeled, monkeypatch):
    store, dataset, records, pages = labeled
    original = evaluation.retrieve

    def corrupted(*args, **kwargs):
        response = original(*args, **kwargs)
        for result in response["results"]:
            result["text"] = "changed"
        return response

    monkeypatch.setattr(evaluation, "retrieve", corrupted)
    report = evaluation.evaluate(store, dataset, records, pages)
    held = report["summaries"]["held_out"]
    assert held["provenance"] == {"valid": 0, "total": 60, "integrity": 0}
    assert held["supported"]["hit_at_5"] == held["supported"]["mrr_at_5"] == 0
    assert not any(report["held_out_targets"].values())


def test_public_dataset_split_and_freeze_identity():
    content = evaluation.DATASET.read_bytes()
    dataset = json.loads(content)
    assert hashlib.sha256(content).hexdigest() == "588bda13f480d1cdb25366be2f093bf6b7130191c873d5604e6cadd16db9fb68"
    assert Counter((q["category"], q["split"]) for q in dataset["questions"]) == Counter(
        {(c, s): 5 for c in evaluation.CATEGORIES for s in evaluation.SPLITS})


@pytest.mark.parametrize("fail", [False, True])
def test_cli_complete_or_sanitized_failure_without_partial_output(labeled, monkeypatch, capsys, fail):
    from app.embeddings import generation, indexing, local

    store, dataset, records, pages = labeled
    monkeypatch.setattr("sys.argv", ["evaluation"])
    monkeypatch.setattr(evaluation, "read_bounded", lambda *a: json.dumps(dataset).encode())
    monkeypatch.setattr(evaluation, "load_sources", lambda *a: [])
    monkeypatch.setattr(evaluation, "references", lambda *a: (records, pages))
    monkeypatch.setattr(local, "LocalEmbeddings", lambda: store.embedding)
    monkeypatch.setattr(generation, "generate_corpus", lambda *a: SimpleNamespace(snapshots=[]))
    monkeypatch.setattr(indexing, "build_index", lambda *a: (store, {}))
    if fail:
        def failure(*a):
            raise RuntimeError("private source detail")
        monkeypatch.setattr(evaluation, "evaluate", failure)
    assert evaluation.main() == int(fail)
    output = json.loads(capsys.readouterr().out)
    if fail:
        assert output == {"status": "failed", "error": "evaluation_failed"}
    else:
        assert output["status"] == "complete" and len(output["questions"]) == 40


def test_cli_rejects_bad_labels_before_model_load(labeled, monkeypatch, capsys):
    from app.embeddings import local

    _, dataset, records, pages = labeled
    dataset["questions"].pop()
    monkeypatch.setattr("sys.argv", ["evaluation"])
    monkeypatch.setattr(evaluation, "read_bounded", lambda *a: json.dumps(dataset).encode())
    monkeypatch.setattr(evaluation, "load_sources", lambda *a: [])
    monkeypatch.setattr(evaluation, "references", lambda *a: (records, pages))
    def forbidden():
        pytest.fail("model loaded before label validation")
    monkeypatch.setattr(local, "LocalEmbeddings", forbidden)
    assert evaluation.main() == 1
    assert json.loads(capsys.readouterr().out) == {"status": "failed", "error": "evaluation_failed"}


@pytest.mark.parametrize("problem", ["empty", "duplicate_source", "duplicate_chunk", "corrupt_snapshot"])
def test_shared_reference_loader_preserves_validation_and_error_contracts(tmp_path, monkeypatch, problem):
    from app.embeddings import preflight
    from app.generation import rag
    from app.generation.provider import GenerationError
    from app.ingestion.chunking import chunk_document
    from support import fixture_snapshot

    source, _ = fixture_snapshot(tmp_path, ["Synthetic independent evidence."])
    chunk_document(source, tmp_path)
    sources = [source]
    if problem == "empty":
        sources = []
    elif problem == "duplicate_source":
        sources *= 2
    elif problem == "duplicate_chunk":
        original = preflight.load_chunks(source, tmp_path)
        sources.append(source.model_copy(update={"source_id": "another-source"}))
        monkeypatch.setattr(preflight, "load_chunks", lambda *args: original)
    else:
        (tmp_path / source.source_id / source.version / "chunking/current.json").write_text("invalid")
    code = "invalid_chunk_snapshot" if problem == "corrupt_snapshot" else "invalid_evidence_provenance"
    with pytest.raises(EmbeddingError, match="^" + code + "$"):
        evaluation.references(sources, tmp_path)
    error_type = EmbeddingError if problem == "corrupt_snapshot" else GenerationError
    with pytest.raises(error_type, match="^" + code + "$"):
        rag.load_references(sources, tmp_path)


def test_shared_reference_calls_return_independent_original_records(tmp_path):
    from app.generation import rag
    from app.ingestion.chunking import chunk_document
    from support import fixture_snapshot

    source, _ = fixture_snapshot(tmp_path, ["Synthetic independent evidence."])
    chunk_document(source, tmp_path)
    first, first_pages = evaluation.references([source], tmp_path)
    second, second_pages = rag.load_references([source], tmp_path)
    assert first == second and first_pages == second_pages
    cid = next(iter(first))
    first[cid]["source_spans"][0]["start"] = 999
    first_pages[source.source_id, 1] = "Changed in caller memory."
    assert second[cid]["source_spans"][0]["start"] == 0
    assert second_pages[source.source_id, 1] == "Synthetic independent evidence."
