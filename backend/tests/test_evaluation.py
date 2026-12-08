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
from evaluation import baseline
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
    pilot = evaluation.DATASET.with_name("phase7-1.json").read_bytes()
    assert hashlib.sha256(pilot).hexdigest() == "cc0de067c6261a76314a48d254259e88e5d39d880955e445c6360c525ff1d93c"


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


@pytest.fixture
def phase9_dataset(labeled):
    _, existing, _, _ = labeled
    cases = []
    for split in evaluation.SPLITS:
        question = next(row for row in existing["questions"] if row["split"] == split)
        cases.append({**question, "history": [], "expected_preflight": "pass"})
    return {"version": 1, "dataset_id": "synthetic-baseline", "cases": cases,
            "review_rubric": {"support": "Whole-claim support."}}


@pytest.mark.parametrize("problem", [
    "valid", "missing_split", "duplicate_id", "stale_span", "stale_version", "incomplete_rejection",
])
def test_baseline_binds_frozen_cases_to_originals_without_editing_labels(labeled, phase9_dataset, problem):
    _, _, records, pages = labeled
    first, second = phase9_dataset["cases"]
    if problem == "missing_split":
        second["split"] = first["split"]
    elif problem == "duplicate_id":
        second["id"] = first["id"]
    elif problem == "stale_span":
        second["evidence_groups"][0]["spans"][0]["end"] -= 1
    elif problem == "stale_version":
        second["evidence_groups"][0]["version"] = "old"
    elif problem == "incomplete_rejection":
        second.pop("expected_preflight")
        second.update(evidence_groups=[], note="Synthetic rejection control.",
                      expected_rejection={"code": "outbound_sensitive_data"})
    if problem != "valid":
        with pytest.raises(EmbeddingError, match="^invalid_baseline_labels$"):
            baseline.bind_cases(phase9_dataset, records, pages)
        return
    before = deepcopy(phase9_dataset)
    records["equivalent"] = {**records["llm"], "chunk_id": "equivalent"}
    bound = baseline.bind_cases(phase9_dataset, records, pages)
    assert all(case["evidence_groups"][0]["chunk_ids"] == ["llm", "equivalent"] for case in bound)
    assert phase9_dataset == before


def test_frozen_legacy_control_gets_exact_expectation_only_for_its_dataset(labeled, phase9_dataset):
    _, _, records, pages = labeled
    phase9_dataset["cases"][1].update(id="H09", expected_preflight="block", evidence_groups=[],
                                     note="Synthetic privacy rejection.")
    before = deepcopy(phase9_dataset)
    with pytest.raises(EmbeddingError, match="^invalid_baseline_labels$"):
        baseline.bind_cases(phase9_dataset, records, pages)
    _, control = baseline.bind_cases(phase9_dataset, records, pages,
                                     dataset_sha256=baseline._FROZEN_PHASE_9_1_SHA256)
    assert control["expected_rejection"] == {"stage": "preflight", "code": "outbound_sensitive_data"}
    assert phase9_dataset == before


@pytest.mark.parametrize("stage,code,matched,wrong", [
    ("preflight", "outbound_sensitive_data", 1, 0),
    ("preflight", "outbound_suspicious_content", 0, 1),
    ("evidence", "outbound_sensitive_data", 0, 1),
    ("ranked", None, 0, 0),
])
def test_baseline_scoring_requires_exact_rejection_stage_and_code(stage, code, matched, wrong):
    row = {"group_count": 0, "ranked": [], "packed": None, "stage": stage,
           "expected_rejection": {"stage": "preflight", "code": "outbound_sensitive_data"}}
    if code is not None:
        row["failure"] = code
    summary = baseline.summarize([row], interactive=False)
    assert (summary["expected_blocks"], summary["missed_blocks"], summary["wrong_rejections"]) == (
        matched, 1 - matched, wrong)
    assert summary["preflight_false_positives"] == 0


def test_baseline_implementation_identity_includes_working_sources_and_runtime_pins(tmp_path):
    paths = [tmp_path / relative for relative in (
        "backend/evaluation/baseline.py", "backend/app/generation/rag.py", "backend/requirements.txt",
    )]
    for path in paths:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("original")
    original = baseline.implementation_digest(tmp_path)
    (tmp_path / "backend/.env").write_text("ignored test settings")
    assert baseline.implementation_digest(tmp_path) == original
    for path in paths:
        path.write_text("changed")
        assert baseline.implementation_digest(tmp_path) != original
        path.write_text("original")
    assert baseline.implementation_digest(tmp_path) == original


def test_baseline_scores_ranked_chunks_and_packed_source_intervals_separately():
    group = {"group_id": "required", "source_id": "synthetic", "chunk_ids": ["chunk"],
             "spans": [{"pdf_page_number": 2, "start": 2, "end": 7}]}
    citations = [{"source_id": "synthetic", "source_spans": [
        {"pdf_page_number": 2, "start": 1, "end": 4}, {"pdf_page_number": 3, "start": 4, "end": 8}]}]
    assert evaluation.score_groups([group], ["chunk"])["recall_at_5"] == 1
    assert baseline.packed_groups([group], citations) == []
    citations[0]["source_spans"].append({"pdf_page_number": 2, "start": 4, "end": 8})
    assert baseline.packed_groups([group], citations) == ["required"]


@pytest.mark.usefixtures("deny_network", "synthetic_rag_tokenizer")
def test_baseline_interactive_observes_one_retrieval_and_keeps_case_content_private(demo, monkeypatch):
    from app.generation import prompts, provider

    store, records, pages, policy = demo
    monkeypatch.setattr(prompts, "LOCAL_INTERACTIVE_SOURCES", policy)
    for entry in store.store.values():
        entry["metadata"]["embedding"]["original_text_sha256"] = baseline.digest(entry["text"].encode())
    cid, record = next(iter(records.items()))
    group = {"group_id": "required", "source_id": record["source"]["source_id"],
             "chunk_ids": [cid], "spans": record["source_spans"]}
    case = {"id": "test", "split": "held_out", "evidence_groups": [group],
            "question": "What input validation practices should I apply?", "history": [],
            "expected_rejection": None}
    rows = [baseline.measure_case(case, store, records, pages, provider.GroqSettings(), interactive=True)]
    assert store.embedding.queries == [case["question"]]
    assert rows[0]["stage"] == "packed" and rows[0]["packed_groups"] == ["required"]
    assert case["question"] not in json.dumps(rows) and record["text"] not in json.dumps(rows)

    blocked = {**case, "id": "blocked", "evidence_groups": [],
               "expected_rejection": {"stage": "preflight", "code": "outbound_sensitive_data"},
               "question": "Can I submit the example address user@example.org?"}
    rows.append(baseline.measure_case(blocked, store, records, pages, provider.GroqSettings(), interactive=True))
    assert len(store.embedding.queries) == 1
    assert rows[1]["failure"] == "outbound_sensitive_data"
    summary = baseline.summarize(rows, interactive=True)
    assert summary["expected_blocks"] == 1 and summary["missed_blocks"] == 0
    assert summary["ranked_provenance_valid"] == summary["ranked_results"] == 5
    assert summary["packed_complete"] == 1


@pytest.mark.parametrize("problem,reason", [
    ("digest", "invalid_frozen_dataset"),
    ("model", "invalid_local_model"),
    ("existing", "report_exists"),
])
def test_baseline_cli_reports_missing_assets_and_rejects_mutation_or_overwrite(
        phase9_dataset, tmp_path, monkeypatch, capsys, problem, reason):
    dataset, output = tmp_path / "cases.json", tmp_path / "run.json"
    content = json.dumps(phase9_dataset).encode()
    dataset.write_bytes(content)
    if problem == "existing":
        output.write_text("existing")

    def missing(*args):
        assert problem == "model"
        raise EmbeddingError("invalid_local_model")

    monkeypatch.setattr(baseline, "run", missing)
    assert baseline.main(["--dataset", str(dataset), "--sha256",
                          "wrong" if problem == "digest" else baseline.digest(content),
                          "--output", str(output)]) == 1
    assert json.loads(capsys.readouterr().out) == {"status": "failed", "error": reason}
    if problem == "existing":
        assert output.read_text() == "existing"
    else:
        assert not output.exists()
