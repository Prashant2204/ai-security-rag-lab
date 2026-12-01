"""All-or-nothing corpus embedding generation, with no vector persistence or index."""

from collections import Counter
from copy import deepcopy
from dataclasses import dataclass
import hashlib
import math
from pathlib import Path
import resource
import struct
import sys
import time

from app.ingestion.chunking import canonical
from app.ingestion.models import Source
from .assets import EmbeddingError
from .local import BATCH_SIZE, DIMENSIONS, MAX_INPUTS, MAX_TOKENS, prepare_input
from .preflight import load_chunks, load_corpus_manifest
from .preprocessing import ChunkInput, prepare_chunk_input, text_hash

NORM_TOLERANCE = 1e-5


@dataclass(frozen=True)
class _Input:
    chunk_id: str
    source_id: str
    version: str
    chunks_sha256: str
    view: ChunkInput
    prepared_input_sha256: str
    tokens: int


@dataclass(frozen=True)
class ChunkEmbedding:
    chunk_id: str
    source_id: str
    source_version: str
    chunks_sha256: str
    configuration_fingerprint: str
    original_text_sha256: str
    embedding_text_sha256: str
    prepared_input_sha256: str
    tokens: int
    vector: tuple[float, ...]


@dataclass(frozen=True)
class CorpusEmbeddings:
    """Returned only when every input and vector has passed validation."""

    records: tuple[ChunkEmbedding, ...]
    configuration: dict
    snapshots: tuple[dict, ...]
    metrics: dict

    def summary(self) -> dict:
        """Metrics and aggregate association digest only: never serialize vectors."""
        return {"status": "complete", "vector_count": len(self.records),
                "configuration_fingerprint": self.records[0].configuration_fingerprint,
                "by_source": dict(Counter(r.source_id for r in self.records)),
                "snapshots": deepcopy(list(self.snapshots)), **deepcopy(self.metrics)}


def peak_rss_bytes() -> int:
    value = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return int(value if sys.platform == "darwin" else value * 1024)


def _vector(values) -> tuple[tuple[float, ...], float]:
    if (not isinstance(values, (list, tuple)) or len(values) != DIMENSIONS
            or any(isinstance(x, bool) or not isinstance(x, (int, float))
                   or not math.isfinite(x) for x in values)):
        raise EmbeddingError("invalid_embedding_vectors")
    vector = tuple(float(x) for x in values)
    norm = math.sqrt(math.fsum(x*x for x in vector))
    if not norm > 0 or not math.isclose(norm, 1.0, rel_tol=0, abs_tol=NORM_TOLERANCE):
        raise EmbeddingError("invalid_embedding_vectors")
    return vector, norm


def generate_corpus(model, sources: list[Source], processed_root: Path,
                    *, expected_chunks: int | None = None) -> CorpusEmbeddings:
    """Validate all snapshots/inputs first; keep partial batches private until complete."""
    started = time.perf_counter()
    try:
        pinned_snapshots = None
        if expected_chunks is None:
            expected_chunks, pinned_snapshots = load_corpus_manifest(sources, processed_root)
        if (type(expected_chunks) is not int or not 0 < expected_chunks <= MAX_INPUTS
                or not sources or len({s.source_id for s in sources}) != len(sources)):
            raise EmbeddingError("invalid_corpus_configuration")
        configuration = deepcopy(model.configuration)
        fingerprint = hashlib.sha256(canonical(configuration)).hexdigest()

        def check_configuration():
            if (model.configuration != configuration
                    or model.configuration_fingerprint != fingerprint):
                raise EmbeddingError("embedding_configuration_changed")

        check_configuration()
        inputs, snapshots, seen = [], [], set()
        for source in sources:
            chunks, snapshot, pages = load_chunks(source, processed_root)
            snapshots.append(snapshot)
            for chunk in chunks:
                if chunk.chunk_id in seen:
                    raise EmbeddingError("duplicate_chunk_id")
                if len(inputs) >= expected_chunks:
                    raise EmbeddingError("corpus_count_mismatch")
                seen.add(chunk.chunk_id)
                view = prepare_chunk_input(chunk, pages)
                tokens = model.token_count(view.text)
                if type(tokens) is not int or not 0 < tokens <= MAX_TOKENS:
                    raise EmbeddingError("embedding_token_limit")
                inputs.append(_Input(chunk.chunk_id, source.source_id, source.version,
                                     snapshot["chunks_sha256"], view,
                                     text_hash(prepare_input(view.text)), tokens))
        if len(inputs) != expected_chunks:
            raise EmbeddingError("corpus_count_mismatch")
        if pinned_snapshots is not None and snapshots != pinned_snapshots:
            raise EmbeddingError("corpus_snapshot_changed")
        check_configuration()
        generation_started = time.perf_counter()
        records, norms = [], []
        associations = hashlib.sha256()
        for start in range(0, len(inputs), BATCH_SIZE):
            check_configuration()
            batch = inputs[start:start+BATCH_SIZE]
            # These exact source-verified views were counted above. The approved
            # wrapper rechecks complete inputs and actual token IDs during inference.
            vectors = model.embed_documents([item.view.text for item in batch])
            if not isinstance(vectors, (list, tuple)) or len(vectors) != len(batch):
                raise EmbeddingError("invalid_embedding_vectors")
            check_configuration()
            for item, values in zip(batch, vectors, strict=True):
                vector, norm = _vector(values)
                record = ChunkEmbedding(item.chunk_id, item.source_id, item.version,
                                        item.chunks_sha256, fingerprint,
                                        item.view.original_text_sha256, item.view.embedding_text_sha256,
                                        item.prepared_input_sha256, item.tokens, vector)
                records.append(record)
                norms.append(norm)
                # Canonical, ordered association digest includes the actual FP32 vector.
                associations.update(canonical({"chunk_id": item.chunk_id,
                                               "configuration_fingerprint": fingerprint,
                                               "prepared_input_sha256": item.prepared_input_sha256,
                                               "vector_sha256": hashlib.sha256(
                                                   struct.pack(f"<{DIMENSIONS}f", *vector)).hexdigest()}))
        generation_seconds = time.perf_counter() - generation_started
        check_configuration()
        if (len(records) != expected_chunks
                or [r.chunk_id for r in records] != [i.chunk_id for i in inputs]
                or any(r.configuration_fingerprint != fingerprint for r in records)):
            raise EmbeddingError("invalid_corpus_association")
        values = [x for r in records for x in r.vector]
        mean = math.fsum(values) / len(values)
        metrics = {"batch_size": BATCH_SIZE, "batch_count": math.ceil(len(records)/BATCH_SIZE),
                   "preflight_seconds": generation_started - started,
                   "generation_seconds": generation_seconds,
                   "vectors_per_second": len(records)/generation_seconds,
                   "total_seconds": time.perf_counter() - started,
                   "peak_rss_bytes": peak_rss_bytes(),
                   "association_sha256": associations.hexdigest(),
                   "transformed_inputs": sum(bool(i.view.replacements) for i in inputs),
                   "max_input_tokens": max(i.tokens for i in inputs),
                   "vector_statistics": {"dimensions": DIMENSIONS, "components": len(values),
                                         "nonfinite_components": 0, "zero_vectors": 0,
                                         "norm_min": min(norms), "norm_max": max(norms),
                                         "norm_mean": math.fsum(norms)/len(norms),
                                         "max_norm_error": max(abs(n-1) for n in norms),
                                         "norm_tolerance": NORM_TOLERANCE,
                                         "component_min": min(values), "component_max": max(values),
                                         "component_mean": mean,
                                         "component_std": math.sqrt(math.fsum(
                                             (x-mean)**2 for x in values)/len(values))}}
        return CorpusEmbeddings(tuple(records), configuration, tuple(snapshots), metrics)
    except EmbeddingError:
        raise
    except Exception:
        raise EmbeddingError("corpus_generation_failed") from None
