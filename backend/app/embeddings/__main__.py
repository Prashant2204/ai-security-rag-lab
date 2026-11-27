"""Local model setup, corpus generation, indexing and interactive semantic queries."""

import argparse
import hashlib
from importlib.metadata import version
import json
import logging
import os
from pathlib import Path
import resource
import sys
import tempfile
import time

from app.ingestion.models import ExtractionError
from app.ingestion.pdf import checked_path, load_sources
from .assets import EmbeddingError, PROJECT_ROOT, acquire_model


def peak_rss_bytes() -> int:
    value = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return int(value if sys.platform == "darwin" else value * 1024)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["acquire", "preflight", "generate", "index", "query"])
    parser.add_argument("--k", type=int, default=5, help="query results per question (1–20; default 5)")
    args = parser.parse_args()
    if args.command == "query" and not 1 <= args.k <= 20:
        parser.error("--k must be between 1 and 20")
    # Public output contains fixed codes, counts and hashes, never upstream diagnostics.
    logging.disable(logging.CRITICAL)
    try:
        if args.command == "acquire":
            print(json.dumps({"status": "verified", **acquire_model()}, sort_keys=True))
            return 0
        from .local import BATCH_SIZE, DIMENSIONS, QUERY_PREFIX, LocalEmbeddings
        from .preflight import preflight

        started = time.monotonic()
        model = LocalEmbeddings()
        loaded_peak = peak_rss_bytes()
        sources = load_sources(PROJECT_ROOT / "data/sources.json")
        if args.command in {"generate", "index", "query"}:
            from .generation import generate_corpus

            result = generate_corpus(model, sources, PROJECT_ROOT / "data/processed")
            if args.command in {"index", "query"}:
                from .indexing import build_index

                store, metrics = build_index(model, result, sources, PROJECT_ROOT / "data/processed")
                if args.command == "query":
                    from .retrieval import query_session

                    print(json.dumps({"status": "ready", **metrics,
                                      "setup_seconds": time.monotonic() - started}, sort_keys=True))
                    return query_session(store, k=args.k)
                print(json.dumps({"status": "complete", **metrics,
                                  "generation_seconds": result.metrics["generation_seconds"],
                                  "elapsed_seconds_with_model_load": time.monotonic() - started}, sort_keys=True))
                return 0
            print(json.dumps({**result.summary(),
                              "elapsed_seconds_with_model_load": time.monotonic() - started}, sort_keys=True))
            return 0
        report = preflight(model, sources, PROJECT_ROOT / "data/processed")
        preflight_peak = peak_rss_bytes()
        # Synthetic inference only: no corpus embeddings or vector persistence.
        vectors = model.embed_documents(["security " * 510] * BATCH_SIZE)
        report.update({"model": model.artifacts, "device": "cpu", "dtype": "float32",
                       "batch_size": BATCH_SIZE, "dimensions": DIMENSIONS,
                       "query_prefix": QUERY_PREFIX,
                       "input_preparation": "newline-space-strip-lower-v1",
                       "requirements_sha256": hashlib.sha256(
                           (PROJECT_ROOT / "backend/requirements.txt").read_bytes()).hexdigest(),
                       "runtime_versions": {name: version(name) for name in (
                           "langchain-core", "langchain-huggingface", "sentence-transformers",
                           "torch", "transformers", "tokenizers", "huggingface-hub", "numpy")},
                       "smoke_test": {"synthetic_inputs": len(vectors), "tokens_per_input": 512},
                       "resources": {"loaded_peak_rss_bytes": loaded_peak,
                                     "preflight_peak_rss_bytes": preflight_peak,
                                     "smoke_peak_rss_bytes": peak_rss_bytes(),
                                     "elapsed_seconds": round(time.monotonic() - started, 3)}})
        directory = checked_path(PROJECT_ROOT, "data/embedding-preflight")
        directory.mkdir(parents=True, exist_ok=True)
        target = checked_path(directory, "report.json")
        # A failed report write cannot replace an earlier complete report.
        descriptor, temporary = tempfile.mkstemp(prefix=".pending-", dir=directory)
        try:
            with os.fdopen(descriptor, "w") as handle:
                json.dump(report, handle, sort_keys=True, indent=2)
                handle.write("\n")
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temporary, target)
        finally:
            Path(temporary).unlink(missing_ok=True)
        # Keep stdout compact; per-chunk data stays in the ignored report.
        print(json.dumps({k: v for k, v in report.items() if k != "chunks"}, sort_keys=True))
        return 2 if report["overflowing_chunks"] else 0
    except (EmbeddingError, ExtractionError, OSError) as error:
        code = str(error) if isinstance(error, EmbeddingError) else (
            error.code if isinstance(error, ExtractionError) else "filesystem_error")
        print(json.dumps({"status": "failed", "error": code}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
