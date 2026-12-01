"""Read-only validation and exact token preflight of existing chunk snapshots."""

import hashlib
import json
from pathlib import Path
import re
import statistics

from app.ingestion.chunking import (
    CHUNK_LIMIT, OUTPUT_LIMIT, canonical, check_coverage, load_snapshot,
)
from app.ingestion.models import ChunkConfig, ChunkRecord, PageRecord, Source
from app.ingestion.pdf import checked_path, read_bounded
from .assets import EmbeddingError
from .local import MAX_INPUTS, MAX_TOKENS, prepare_input
from .preprocessing import prepare_chunk_input, text_hash


def load_chunks(source: Source, processed_root: Path) -> tuple[list[ChunkRecord], dict, list[PageRecord]]:
    """Resolve once per stage. Verify existing provenance without regenerating chunks."""
    try:
        directory = checked_path(processed_root, f"{source.source_id}/{source.version}/chunking")
        pointer = json.loads(read_bounded(checked_path(directory, "current.json"), 1024))
        if (not isinstance(pointer, dict) or not isinstance(pointer.get("run_id"), str)
                or not re.fullmatch(r"[0-9a-f]{32}", pointer["run_id"])):
            raise ValueError()
        run = checked_path(directory, "runs/" + pointer["run_id"])
        report_bytes = read_bounded(checked_path(run, "chunking.json"), 1024 * 1024)
        report = json.loads(report_bytes)
        content = read_bounded(checked_path(run, "chunks.jsonl"), OUTPUT_LIMIT - len(report_bytes))
        digest = hashlib.sha256(content).hexdigest()
        if (report["schema_version"] != "1.0" or report["chunks_sha256"] != digest
                or Source.model_validate(report["source"], strict=True) != source
                or type(report["chunk_count"]) is not int
                or not 0 < report["chunk_count"] <= CHUNK_LIMIT):
            raise ValueError()
        config = ChunkConfig.model_validate(report["config"], strict=True)
        metadata, pages = load_snapshot(source, processed_root)
        if report["extraction_sha256"] != metadata["extraction"]["pages_sha256"]:
            raise ValueError()
        chunks, seen = [], set()
        for line in content.splitlines():
            if len(chunks) >= CHUNK_LIMIT:
                raise ValueError()
            chunk = ChunkRecord.model_validate_json(line, strict=True)
            identity = hashlib.sha256(canonical(chunk.model_dump(mode="json", exclude={"chunk_id"}))).hexdigest()
            if (chunk.chunk_id in seen or chunk.chunk_id != identity or chunk.source != source
                    or chunk.config != config or chunk.extraction_sha256 != report["extraction_sha256"]
                    or chunk.source_warnings != metadata["extraction"]["warnings"]
                    or chunk.page_labels != {n: pages[n-1].page_label for n in chunk.pdf_pages}
                    or chunk.page_warnings != {n: pages[n-1].warnings for n in chunk.pdf_pages if pages[n-1].warnings}):
                raise ValueError()
            seen.add(chunk.chunk_id)
            chunks.append(chunk)
        if (len(chunks) != report["chunk_count"]
                or check_coverage(pages, chunks, report["excluded_spans"]) != report["coverage"]):
            raise ValueError()
        return chunks, {"source_id": source.source_id, "version": source.version,
                        "chunks_sha256": digest,
                        "chunking_report_sha256": hashlib.sha256(report_bytes).hexdigest(),
                        "extraction_sha256": report["extraction_sha256"]}, pages
    except Exception:
        raise EmbeddingError("invalid_chunk_snapshot") from None


def load_corpus_manifest(sources: list[Source], processed_root: Path) -> tuple[int, list[dict]]:
    """Pin validated source manifests; derive cardinality from originals, never vectors/SQL."""
    if not sources or len({s.source_id for s in sources}) != len(sources):
        raise EmbeddingError("invalid_corpus_manifest")
    count, ids, snapshots = 0, set(), []
    for source in sources:
        chunks, snapshot, _ = load_chunks(source, processed_root)
        count += len(chunks)  # load_chunks checked the manifest's count, hash and coverage.
        ids.update(c.chunk_id for c in chunks)
        if count > MAX_INPUTS or len(ids) != count:
            raise EmbeddingError("invalid_corpus_manifest")
        snapshots.append(snapshot)
    return count, snapshots


def load_references(sources: list[Source], processed_root: Path) -> tuple[dict, dict]:
    """Reload validated filesystem originals independently of any retrieval backend."""
    if not sources or len({source.source_id for source in sources}) != len(sources):
        raise EmbeddingError("invalid_evidence_provenance")
    records, pages = {}, {}
    for source in sources:
        chunks, _, source_pages = load_chunks(source, processed_root)
        for chunk in chunks:
            if chunk.chunk_id in records:
                raise EmbeddingError("invalid_evidence_provenance")
            records[chunk.chunk_id] = chunk.model_dump(mode="json")
        pages.update({(source.source_id, page.pdf_page_number): page.text for page in source_pages})
    return records, pages


def length_statistics(lengths: list[int]) -> dict:
    if not lengths:
        raise EmbeddingError("empty_preflight")
    ordered = sorted(lengths)
    return {"count": len(ordered), "min": ordered[0], "median": statistics.median(ordered),
            "p95": ordered[(95 * len(ordered) - 1) // 100], "max": ordered[-1]}


def preflight(model, sources: list[Source], processed_root: Path) -> dict:
    records, snapshots, seen = [], [], set()
    for source in sources:
        chunks, snapshot, pages = load_chunks(source, processed_root)
        snapshots.append(snapshot)
        for chunk in chunks:
            if chunk.chunk_id in seen:
                raise EmbeddingError("duplicate_chunk_id")
            seen.add(chunk.chunk_id)
            view = prepare_chunk_input(chunk, pages)
            count = model.token_count(view.text)
            records.append({"source_id": source.source_id, "chunk_id": chunk.chunk_id,
                            "pdf_pages": chunk.pdf_pages, "tokens": count,
                            "original_tokens": model.token_count(chunk.text),
                            "original_text_sha256": view.original_text_sha256,
                            "embedding_text_sha256": view.embedding_text_sha256,
                            "prepared_input_sha256": text_hash(prepare_input(view.text)),
                            "replacements": [
                                {"chunk_text_start": start, "chunk_text_end": end,
                                 "pdf_page_number": page, "source_start": left, "source_end": right}
                                for start, end, page, left, right in view.replacements],
                            "overflow": count > MAX_TOKENS})
    overflow = [r for r in records if r["overflow"]]
    return {"status": "overflow" if overflow else "fits", "max_tokens": MAX_TOKENS,
            "embedding_configuration": model.configuration,
            "embedding_configuration_fingerprint": model.configuration_fingerprint,
            "transformed_chunks": sum(bool(r["replacements"]) for r in records),
            "special_tokens_included": True, "document_prefix": "",
            "p95_method": "nearest_rank", "snapshots": snapshots,
            "overall": length_statistics([r["tokens"] for r in records]),
            "by_source": {s.source_id: length_statistics([r["tokens"] for r in records
                                                           if r["source_id"] == s.source_id])
                          for s in sources},
            "overflowing_chunks": overflow, "chunks": records}
