"""Source-grounded retrieval evaluation; no ranking changes or answer generation."""

import argparse
from collections import Counter
from contextlib import ExitStack
import hashlib
import json
from pathlib import Path
import statistics
import time

from app.ingestion.pdf import load_sources, read_bounded
from .assets import EmbeddingError, PROJECT_ROOT
from .preflight import load_chunks
from .retrieval import retrieve

DATASET = PROJECT_ROOT / "backend/evaluation/retrieval-v1.json"
CATEGORIES = ("llm", "aisvs", "agentic", "unsupported")
SOURCE_IDS = dict(zip(CATEGORIES[:3], (
    "owasp-llm-top10", "owasp-aisvs", "owasp-agentic-top10")))
SPLITS = ("development", "held_out")


def references(sources, processed_root):
    """Reuse validated snapshots as an independent provenance reference."""
    records, pages = {}, {}
    for source in sources:
        chunks, _, source_pages = load_chunks(source, processed_root)
        records.update({c.chunk_id: c.model_dump(mode="json") for c in chunks})
        pages.update({(source.source_id, p.pdf_page_number): p.text for p in source_pages})
    return records, pages


def covers(record, spans):
    return all(any(s["pdf_page_number"] == a["pdf_page_number"]
                   and s["start"] <= a["start"] < a["end"] <= s["end"]
                   for s in record["source_spans"]) for a in spans)


def validate_dataset(dataset, records, pages):
    """Reject stale labels and incomplete equivalence sets before querying."""
    try:
        questions = dataset["questions"]
        if (dataset["schema_version"] != "1" or len(questions) != 40
                or len({q["id"] for q in questions}) != 40
                or len({q["question"] for q in questions}) != 40
                or Counter((q["category"], q["split"]) for q in questions)
                != Counter({(c, s): 5 for c in CATEGORIES for s in SPLITS})):
            raise ValueError()
        group_ids = set()
        for q in questions:
            if not isinstance(q["question"], str) or not q["question"].strip():
                raise ValueError()
            groups = q["evidence_groups"]
            if q["category"] == "unsupported":
                if groups or not q["unsupported_reason"].strip():
                    raise ValueError()
                continue
            if not groups:
                raise ValueError()
            for g in groups:
                if (g["group_id"] in group_ids or not g["expected"].strip()
                        or g["source_id"] != SOURCE_IDS[q["category"]] or not g["spans"]):
                    raise ValueError()
                group_ids.add(g["group_id"])
                for a in g["spans"]:
                    text = pages[g["source_id"], a["pdf_page_number"]]
                    if (any(type(a[key]) is not int for key in ("pdf_page_number", "start", "end"))
                            or not 0 <= a["start"] < a["end"] <= len(text)
                            or hashlib.sha256(text[a["start"]:a["end"]].encode()).hexdigest()
                            != a["text_sha256"]):
                        raise ValueError()
                candidates = {cid for cid, r in records.items()
                              if r["source"]["source_id"] == g["source_id"]
                              and r["source"]["version"] == g["version"]
                              and r["source"]["sha256"] == g["document_sha256"]
                              and r["extraction_sha256"] == g["extraction_sha256"]
                              and covers(r, g["spans"])}
                if (not candidates or set(g["chunk_ids"]) != candidates
                        or len(g["chunk_ids"]) != len(candidates)):
                    raise ValueError()
    except Exception:
        raise EmbeddingError("invalid_evaluation_dataset") from None


def score_groups(groups, ranked_ids):
    """One overlapping evidence group earns credit once, regardless of duplicates."""
    matched = {g["group_id"] for g in groups if set(g["chunk_ids"]) & set(ranked_ids[:5])}
    relevant = {cid for g in groups for cid in g["chunk_ids"]}
    ranks = [rank for rank, cid in enumerate(ranked_ids[:5], 1) if cid in relevant]
    return {**{f"hit_at_{k}": float(any(r <= k for r in ranks)) for k in (1, 3, 5)},
            "recall_at_5": len(matched) / len(groups),
            "mrr_at_5": 1 / min(ranks) if ranks else 0.0,
            "missing_groups": [g["group_id"] for g in groups if g["group_id"] not in matched]}


def provenance_valid(result, reference, fingerprint):
    metadata = result["metadata"]
    return (reference is not None and result["text"] == reference["text"]
            and {k: v for k, v in metadata.items() if k != "embedding"} == reference
            and metadata.get("embedding", {}).get("configuration_fingerprint") == fingerprint
            and metadata.get("embedding", {}).get("original_text_sha256")
            == hashlib.sha256(reference["text"].encode()).hexdigest())


def summarize(rows):
    supported = [r for r in rows if r["category"] != "unsupported"]
    unsupported = [r for r in rows if r["category"] == "unsupported"]
    latency = sorted(r["query_seconds"] * 1000 for r in rows)
    total = sum(len(r["results"]) for r in rows)
    valid = sum(x["provenance_valid"] for r in rows for x in r["results"])
    return {"questions": len(rows), "supported_questions": len(supported),
            "supported": {m: statistics.mean(r["metrics"][m] for r in supported)
                          for m in ("hit_at_1", "hit_at_3", "hit_at_5", "recall_at_5", "mrr_at_5")}
            if supported else None,
            "provenance": {"valid": valid, "total": total, "integrity": valid / total},
            "unsupported": {"questions": len(unsupported),
                            "returned_neighbors": sum(bool(r["results"]) for r in unsupported),
                            "empty_results": sum(not r["results"] for r in unsupported),
                            "top1_scores": [r["results"][0]["score"] for r in unsupported if r["results"]]},
            "latency_ms": {"min": latency[0], "median": statistics.median(latency),
                           "mean": statistics.mean(latency), "p95": latency[(95*len(latency)-1)//100],
                           "max": latency[-1]}}


def evaluate(store, dataset, records, pages):
    """Return a complete report only; never persist vectors or retrieved source text."""
    validate_dataset(dataset, records, pages)
    rows = []
    for q in dataset["questions"]:
        response = retrieve(store, q["question"], k=5)
        results = []
        for result in response["results"]:
            valid = provenance_valid(result, records.get(result["chunk_id"]),
                                     response["configuration_fingerprint"])
            results.append({"chunk_id": result["chunk_id"], "rank": result["rank"],
                            "score": result["score"], "provenance_valid": valid,
                            "source_id": result["metadata"]["source"]["source_id"],
                            "source_spans": result["metadata"]["source_spans"]})
        rows.append({"id": q["id"], "category": q["category"], "split": q["split"],
                     "query_seconds": response["query_seconds"], "results": results,
                     "metrics": score_groups(q["evidence_groups"],
                                             [r["chunk_id"] if r["provenance_valid"] else None
                                              for r in results])
                     if q["evidence_groups"] else None})
    summaries = {s: summarize([r for r in rows if r["split"] == s]) for s in SPLITS}
    held = summaries["held_out"]
    return {"dataset_id": dataset["dataset_id"],
            "configuration_fingerprint": store.embedding.configuration_fingerprint,
            "summaries": {"all": summarize(rows), **summaries},
            "by_category": {s: {c: summarize([r for r in rows if r["split"] == s and r["category"] == c])
                                for c in CATEGORIES} for s in SPLITS},
            "held_out_targets": {"hit_at_5": held["supported"]["hit_at_5"] >= .9,
                                 "mrr_at_5": held["supported"]["mrr_at_5"] >= .75,
                                 "provenance_integrity": held["provenance"]["integrity"] == 1},
            "questions": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=DATASET)
    parser.add_argument("--backend", choices=["memory", "postgres"], default="memory",
                        help="postgres reuses the imported corpus; memory retains the original baseline path")
    args = parser.parse_args()
    try:
        content = read_bounded(args.dataset, 1024 * 1024)
        dataset = json.loads(content)
        sources = load_sources(PROJECT_ROOT / "data/sources.json")
        records, pages = references(sources, PROJECT_ROOT / "data/processed")
        validate_dataset(dataset, records, pages)
        # Dataset and split are fixed before model loading or any query execution.
        from .local import LocalEmbeddings
        from .generation import generate_corpus, peak_rss_bytes
        from .indexing import build_index

        started = time.perf_counter()
        model = LocalEmbeddings()
        with ExitStack() as resources:
            if args.backend == "postgres":
                from app.storage.database import connect
                from app.storage.retrieval import PostgresRetriever

                connection = resources.enter_context(connect(read_only=True))
                store = PostgresRetriever(connection, model, sources, PROJECT_ROOT / "data/processed")
                index_metrics = {"backend": "postgres", "corpus_id": store.corpus_id}
                snapshots = store.snapshots
            else:
                corpus = generate_corpus(model, sources, PROJECT_ROOT / "data/processed")
                store, index_metrics = build_index(model, corpus, sources, PROJECT_ROOT / "data/processed")
                snapshots = corpus.snapshots
            setup_seconds = time.perf_counter() - started
            report = evaluate(store, dataset, records, pages)
            report.update({"status": "complete", "backend": args.backend,
                           "dataset_sha256": hashlib.sha256(content).hexdigest(),
                           "setup_seconds": setup_seconds, "peak_rss_bytes": peak_rss_bytes(),
                           "index": index_metrics, "snapshots": list(snapshots)})
        print(json.dumps(report, ensure_ascii=False, sort_keys=True))
        return 0
    except Exception:
        print(json.dumps({"status": "failed", "error": "evaluation_failed"}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
