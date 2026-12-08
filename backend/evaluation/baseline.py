"""Reproduce the Phase 9.1 Advisor baseline on existing local artifacts."""

import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import statistics
import subprocess
import sys
import time
from unittest.mock import patch

from langchain_core.vectorstores import InMemoryVectorStore

from app.embeddings import evaluation, retrieval
from app.embeddings.assets import PROJECT_ROOT, EmbeddingError
from app.embeddings.generation import generate_corpus
from app.embeddings.indexing import build_index
from app.embeddings.local import LocalEmbeddings
from app.embeddings.preflight import length_statistics, load_references
from app.generation import budget, prompts, provider, rag
from app.ingestion.chunking import canonical
from app.ingestion.pdf import load_sources, read_bounded


INPUT_GUARD_REJECTIONS = {"outbound_sensitive_data", "outbound_suspicious_content"}
FAILURE_CODES = INPUT_GUARD_REJECTIONS | {
    "source_transmission_not_authorized", "invalid_generation_input", "embedding_token_limit",
    "retrieval_failed", "invalid_evidence_provenance", "invalid_prompt_evidence",
    "generation_input_budget_exceeded", "invalid_citation",
}
FAILURE_STAGES = {"preflight", "retrieval", "evidence", "packing", "packed_provenance"}
_FROZEN_PHASE_9_1_SHA256 = "506b624e78c72c0ee20bed472214386f12b39be2f05e9bd2146674012fd71969"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def implementation_digest(project_root: Path) -> str:
    """Fingerprint the actual application sources, evaluator and runtime pins."""
    backend = project_root / "backend"
    files = [backend / "evaluation/baseline.py", backend / "requirements.txt"]
    files.extend(path for path in (backend / "app").rglob("*")
                 if path.suffix in {".py", ".json", ".sql"} and path.is_file())
    return digest(canonical({path.relative_to(project_root).as_posix(): digest(path.read_bytes())
                             for path in files}))


def frozen_dataset(path, expected_digest):
    try:
        content = read_bounded(path, 1024 * 1024)
        if digest(content) != expected_digest:
            raise ValueError()
        dataset = json.loads(content)
        if (dataset["version"] != 1 or not dataset["review_rubric"]
                or not re.fullmatch(r"[A-Za-z0-9_-]{1,48}", dataset["dataset_id"])):
            raise ValueError()
        return dataset
    except Exception:
        raise EmbeddingError("invalid_frozen_dataset") from None


def bind_cases(dataset, records, pages, *, dataset_sha256=None):
    """Validate labels against originals before constructing an index or querying."""
    try:
        cases = dataset["cases"]
        if ({case["split"] for case in cases} != set(evaluation.SPLITS)
                or len({case["id"] for case in cases}) != len(cases)
                or len({case["question"] for case in cases}) != len(cases)):
            raise ValueError()
        bound, group_ids = [], set()
        for case in cases:
            groups = case["evidence_groups"]
            legacy_expectation = case.get("expected_preflight")
            rejection = case.get("expected_rejection")
            if legacy_expectation == "block" and rejection is None:
                # The original frozen case predates explicit rejection codes.
                if (dataset_sha256, case["id"]) != (_FROZEN_PHASE_9_1_SHA256, "H09"):
                    raise ValueError()
                rejection = {"stage": "preflight", "code": "outbound_sensitive_data"}
            if (not re.fullmatch(r"[A-Za-z0-9_-]{1,32}", case["id"])
                    or not case["question"].strip() or type(case["history"]) is not list
                    or legacy_expectation not in {None, "pass", "block"}
                    or (not groups and not case.get("note", "").strip())):
                raise ValueError()
            if rejection is not None and (groups or legacy_expectation == "pass"
                    or type(rejection) is not dict or set(rejection) != {"stage", "code"}
                    or rejection["stage"] not in FAILURE_STAGES or rejection["code"] not in FAILURE_CODES):
                raise ValueError()
            labels = []
            for group in groups:
                group_id, source_id = group["group_id"], group["source_id"]
                if (not re.fullmatch(r"[A-Za-z0-9_-]{1,40}", group_id)
                        or group_id in group_ids or not group["expected"].strip() or not group["spans"]):
                    raise ValueError()
                group_ids.add(group_id)
                for span in group["spans"]:
                    page, start, end = (span[key] for key in ("pdf_page_number", "start", "end"))
                    original = pages[source_id, page]
                    if (any(type(value) is not int for value in (page, start, end))
                            or not 0 <= start < end <= len(original)
                            or digest(original[start:end].encode()) != span["text_sha256"]):
                        raise ValueError()
                chunk_ids = [cid for cid, record in records.items()
                             if record["source"]["source_id"] == source_id
                             and record["source"]["version"] == group["version"]
                             and record["source"]["sha256"] == group["document_sha256"]
                             and record["extraction_sha256"] == group["extraction_sha256"]
                             and evaluation.covers(record, group["spans"])]
                if not chunk_ids:
                    raise ValueError()
                labels.append({**group, "chunk_ids": chunk_ids})
            bound.append({**case, "evidence_groups": labels, "expected_rejection": rejection})
        return bound
    except Exception:
        raise EmbeddingError("invalid_baseline_labels") from None


def packed_groups(groups, citations):
    """A group counts only if the packed, original page intervals cover every anchor."""
    matches = []
    for group in groups:
        spans = [span for cite in citations if cite["source_id"] == group["source_id"]
                 for span in cite["source_spans"]]
        for anchor in group["spans"]:
            cursor = anchor["start"]
            for span in sorted(spans, key=lambda span: span["start"]):
                if span["pdf_page_number"] == anchor["pdf_page_number"] and span["start"] <= cursor:
                    cursor = max(cursor, span["end"])
            if cursor < anchor["end"]:
                break
        else:
            matches.append(group["group_id"])
    return matches


def measure_case(case, store, records, pages, settings, *, interactive):
    question, history, groups = (case[key] for key in ("question", "history", "evidence_groups"))
    row = {"id": case["id"], "split": case["split"], "group_count": len(groups),
           "expected_rejection": case["expected_rejection"], "stage": "preflight",
           "ranked": [], "packed": None, "packed_groups": [], "reserved_tokens": None}

    def retrieve(*args, **kwargs):
        # Observe the single retrieval that supplies actual prompt preparation.
        row["stage"] = "retrieval"
        result = retrieval.retrieve(*args, **kwargs)
        row["retrieval_ms"] = result["query_seconds"] * 1000
        row["ranked"] = [
            {"id": hit["chunk_id"], "valid": evaluation.provenance_valid(
                hit, records.get(hit["chunk_id"]), result["configuration_fingerprint"])}
            for hit in result["results"]
        ]
        if not all(hit["valid"] for hit in row["ranked"]):
            raise EmbeddingError("invalid_evidence_provenance")
        row["stage"] = "evidence"
        return result

    try:
        if interactive:
            with patch.object(prompts, "retrieve", retrieve):
                prepared = prompts.prepare_request(
                    store, question, settings, history=history,
                    authorized_sources=prompts.LOCAL_INTERACTIVE_SOURCES)
            rag.validate_evidence(prepared["citations"], records, pages, interactive=True)
            row["stage"] = "packing"
            started = time.perf_counter()
            packed = prompts.select_passages(prepared, settings)
            reserved = budget.request_budget(provider.request_content(packed["messages"], settings),
                                             settings, interactive=True)
            row["packing_ms"] = (time.perf_counter() - started) * 1000
            row["stage"] = "packed_provenance"
            citations = [rag.resolve_citation(pid, packed["citations"], records,
                                              allowed_passages=packed["manifest"])
                         for pid in sorted(packed["manifest"])]
            row.update(stage="packed", packed=[{"id": cite["chunk_id"], "spans": cite["source_spans"]}
                                               for cite in citations],
                       packed_groups=packed_groups(groups, citations),
                       reserved_tokens=reserved["reserved_total_tokens"])
        else:
            turns = prompts.validate_conversation(question, history, settings)
            row["stage"] = "retrieval"
            retrieve(store, prompts._retrieval_query(store, question, turns), k=5)
            row["stage"] = "ranked"
    except (EmbeddingError, provider.GenerationError) as error:
        code = str(error)
        row["failure"] = code if code in FAILURE_CODES else "stage_failed"
    row["rank_metrics"] = evaluation.score_groups(
        groups, [hit["id"] if hit["valid"] else None for hit in row["ranked"]]) if groups else None
    return row


def summarize(rows, *, interactive):
    supported = [row for row in rows if row["group_count"]]
    packed = [row for row in rows if row["packed"] is not None]
    expected = [row for row in rows if row["expected_rejection"] is not None]
    expected_blocks = sum(row["expected_rejection"] == {"stage": row["stage"], "code": row.get("failure")}
                          for row in expected)
    samples = {}
    for key in ("retrieval_ms", "packing_ms", "reserved_tokens"):
        values = [row[key] for row in rows if row.get(key) is not None]
        samples[key] = length_statistics(values) if values else None
    return {
        "cases": len(rows), "supported": len(supported),
        **{metric: statistics.mean(row["rank_metrics"][metric] for row in supported) if supported else None
           for metric in ("hit_at_5", "recall_at_5", "mrr_at_5")},
        "ranked_provenance_valid": sum(hit["valid"] for row in rows for hit in row["ranked"]),
        "ranked_results": sum(len(row["ranked"]) for row in rows),
        "packed_verified_passages": sum(len(row["packed"]) for row in packed) if interactive else None,
        "packed_complete": sum(len(row["packed_groups"]) == row["group_count"]
                               for row in packed if row["group_count"]) if interactive else None,
        "unsupported_with_neighbors": sum(bool(row["ranked"]) for row in rows
                                          if not row["group_count"] and row["expected_rejection"] is None),
        "failures_by_stage": dict(Counter(row["stage"] for row in rows if "failure" in row)),
        "expected_blocks": expected_blocks,
        "missed_blocks": len(expected) - expected_blocks,
        "wrong_rejections": sum("failure" in row for row in expected) - expected_blocks,
        "preflight_false_positives": sum(
            row["expected_rejection"] is None and row["stage"] == "preflight"
            and row.get("failure") in INPUT_GUARD_REJECTIONS for row in rows),
        **samples,
    }


def run(dataset, dataset_sha256):
    implementation_sha256 = implementation_digest(PROJECT_ROOT)
    runner_sha256 = digest(Path(__file__).read_bytes())
    root = PROJECT_ROOT / "data/processed"
    sources = load_sources(PROJECT_ROOT / "data/sources.json")
    records, pages = load_references(sources, root)
    cases = bind_cases(dataset, records, pages, dataset_sha256=dataset_sha256)
    started = time.perf_counter()
    model = LocalEmbeddings()
    budget.load_tokenizer()
    settings = provider.GroqSettings()
    corpus = generate_corpus(model, sources, root)
    store, _ = build_index(model, corpus, sources, root)
    interactive_store = InMemoryVectorStore(embedding=model)
    excluded = prompts.interactive_search_exclusions(records)
    interactive_store.store = {cid: entry for cid, entry in store.store.items() if cid not in excluded}
    setup_ms = (time.perf_counter() - started) * 1000
    descriptor = {"configuration": corpus.configuration, "snapshots": list(corpus.snapshots),
                  "sources": [source.model_dump(mode="json") for source in sources]}
    report = {"status": "complete", "mode": "offline_in_memory", "provider_mode": "disabled",
              "provider_calls": 0, "live_effectiveness": None, "actual_usage_and_spend": None,
              "dataset_id": dataset["dataset_id"], "dataset_sha256": dataset_sha256,
              "labels_sha256": digest(canonical([case["evidence_groups"] for case in dataset["cases"]])),
              "base_revision": subprocess.check_output(
                  ["git", "rev-parse", "HEAD"], cwd=PROJECT_ROOT, text=True).strip(),
              "runner_sha256": runner_sha256, "implementation_sha256": implementation_sha256,
              "corpus_id": digest(canonical(descriptor)),
              "python_version": sys.version.split()[0],
              "benchmark_sha256": {path.name: digest(path.read_bytes()) for path in
                                   (evaluation.DATASET, evaluation.DATASET.with_name("phase7-1.json"))},
              "snapshots": descriptor["snapshots"], "embedding": corpus.configuration,
              "retrieval_policy": retrieval.RETRIEVAL_POLICY, "setup_ms": setup_ms,
              "prompt_sha256": digest(prompts.SYSTEM_PROMPT.encode()),
              "schema_sha256": digest(canonical(json.loads(provider.request_content([], settings))["response_format"])),
              "generation": {**settings.model_dump(), "tokenizer_revision": budget.TOKENIZER_REVISION,
                             "tokenizer_sha256": budget.TOKENIZER_SHA256,
                             "interactive_token_limit": budget.INTERACTIVE_REQUEST_TOKENS,
                             "max_request_bytes": budget.MAX_REQUEST_BYTES},
              "scopes": {}}
    for name, index in (("full_corpus", store), ("interactive_scope", interactive_store)):
        interactive = name == "interactive_scope"
        rows = [measure_case(case, index, records, pages, settings, interactive=interactive) for case in cases]
        report["scopes"][name] = {
            "eligible_chunks": len(index.store),
            "eligible_chunks_sha256": digest(canonical(sorted(index.store))),
            "summaries": {split: summarize([row for row in rows if row["split"] == split],
                                           interactive=interactive)
                          for split in evaluation.SPLITS},
            "deterministic_sha256": digest(canonical([
                {key: value for key, value in row.items() if not key.endswith("_ms")} for row in rows])),
            "cases": rows,
        }
    if implementation_digest(PROJECT_ROOT) != implementation_sha256:
        raise EmbeddingError("evaluation_implementation_changed")
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--sha256", required=True, help="frozen dataset digest")
    parser.add_argument("--output", type=Path, required=True, help="new private report path")
    args = parser.parse_args(argv)
    try:
        if args.output.exists():
            raise FileExistsError()
        report = run(frozen_dataset(args.dataset, args.sha256), args.sha256)
        content = json.dumps(report, indent=2, allow_nan=False)
        descriptor = os.open(args.output, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        with os.fdopen(descriptor, "w") as handle:
            handle.write(content + "\n")
        return 0
    except FileExistsError:
        reason = "report_exists"
    except (EmbeddingError, provider.GenerationError) as error:
        code = str(error)
        reason = code if code in {"invalid_frozen_dataset", "invalid_baseline_labels",
                                  "invalid_local_model", "invalid_local_generation_tokenizer",
                                  "invalid_chunk_snapshot", "evaluation_implementation_changed"
                                  } else "offline_assets_or_evaluation_failed"
    except Exception:
        reason = "evaluation_failed"
    print(json.dumps({"status": "failed", "error": reason}))
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
