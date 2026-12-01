"""All-or-nothing corpus import; original snapshots remain independent references."""

from copy import deepcopy
import hashlib
from pathlib import Path
import struct

from pgvector import Vector
from pgvector.psycopg import register_vector
from psycopg.pq import TransactionStatus
from psycopg.types.json import Jsonb

from app.embeddings.assets import EmbeddingError
from app.embeddings.generation import (
    ChunkEmbedding, CorpusEmbeddings, generate_corpus,
)
from app.embeddings.validation import validate_corpus
from app.embeddings.local import DIMENSIONS, MAX_INPUTS
from app.embeddings.preflight import load_chunks
from app.ingestion.chunking import canonical
from app.ingestion.models import Source
from . import StorageError
from .database import LOCK_ID


def vector_hash(vector) -> str:
    """Match the existing corpus digest's little-endian FP32 representation."""
    return hashlib.sha256(struct.pack(f"<{DIMENSIONS}f", *vector)).hexdigest()


def _verify_saved(connection, corpus_id, descriptor, model, sources, processed_root, expected_chunks):
    """Validate DB readback against independently loaded original files, not itself."""
    header = connection.execute("SELECT * FROM knowledge.corpora WHERE corpus_id = %s",
                                (corpus_id,)).fetchone()
    if (header is None or header["configuration"] != descriptor["configuration"]
            or header["configuration_fingerprint"] != model.configuration_fingerprint
            or header["snapshots"] != descriptor["snapshots"]
            or header["chunk_count"] != expected_chunks or header["document_count"] != len(sources)):
        raise StorageError("stored_corpus_mismatch")
    documents = connection.execute(
        "SELECT * FROM knowledge.documents WHERE corpus_id = %s ORDER BY source_id", (corpus_id,)
    ).fetchall()
    expected_documents = []
    for source, snapshot in zip(sources, descriptor["snapshots"], strict=True):
        expected_documents.append({"corpus_id": corpus_id, "source_id": source.source_id,
                                   "version": source.version, "document_sha256": source.sha256,
                                   "chunks_sha256": snapshot["chunks_sha256"],
                                   "extraction_sha256": snapshot["extraction_sha256"],
                                   "source": source.model_dump(mode="json")})
    if documents != sorted(expected_documents, key=lambda d: d["source_id"]):
        raise StorageError("stored_corpus_mismatch")
    rows = connection.execute("""
        SELECT c.source_id, c.ordinal, c.text, c.body, c.record, e.*
        FROM knowledge.chunks c JOIN knowledge.embeddings e USING (corpus_id, chunk_id)
        WHERE c.corpus_id = %s ORDER BY c.ordinal
    """, (corpus_id,)).fetchall()
    # A join alone could hide a missing embedding or an orphaned chunk.
    counts = connection.execute("""
        SELECT (SELECT count(*) FROM knowledge.chunks WHERE corpus_id = %s) AS chunks,
               (SELECT count(*) FROM knowledge.embeddings WHERE corpus_id = %s) AS embeddings
    """, (corpus_id, corpus_id)).fetchone()
    if len(rows) != expected_chunks or counts != {"chunks": expected_chunks, "embeddings": expected_chunks}:
        raise StorageError("stored_corpus_mismatch")
    snapshots = {s["source_id"]: s for s in descriptor["snapshots"]}
    records = []
    for ordinal, row in enumerate(rows):
        vector = tuple(row["embedding"].to_list())
        if row["ordinal"] != ordinal or row["vector_sha256"] != vector_hash(vector):
            raise StorageError("stored_corpus_mismatch")
        records.append(ChunkEmbedding(
            chunk_id=row["chunk_id"], source_id=row["source_id"],
            source_version=row["record"]["source"]["version"],
            chunks_sha256=snapshots[row["source_id"]]["chunks_sha256"],
            configuration_fingerprint=row["configuration_fingerprint"],
            original_text_sha256=row["original_text_sha256"],
            embedding_text_sha256=row["embedding_text_sha256"],
            prepared_input_sha256=row["prepared_input_sha256"], tokens=row["tokens"], vector=vector,
        ))
    saved = CorpusEmbeddings(tuple(records), header["configuration"], tuple(header["snapshots"]),
                             {"association_sha256": header["association_sha256"]})
    # Reuse the approved association/provenance validator without re-embedding.
    entries, _ = validate_corpus(model, saved, sources, processed_root, expected_chunks=expected_chunks)
    for row in rows:
        entry = entries[row["chunk_id"]]
        original = {k: v for k, v in entry["metadata"].items() if k != "embedding"}
        if row["text"] != entry["text"] or row["body"] != original["body"] or row["record"] != original:
            raise StorageError("stored_corpus_mismatch")
    return entries


def import_corpus(connection, model, sources: list[Source], processed_root: Path, *,
                  expected_chunks: int | None = None) -> dict:
    """Reuse valid saved vectors or publish a complete new corpus in one transaction.

    The caller supplies a fresh autocommit connection. Concurrent application imports
    serialize on a transaction lock. No partial records or content-bearing logs escape.
    """
    try:
        if not connection.autocommit or connection.info.transaction_status != TransactionStatus.IDLE:
            raise StorageError("invalid_import_connection")
        if ((expected_chunks is not None and
             (type(expected_chunks) is not int or not 0 < expected_chunks <= MAX_INPUTS))
                or not sources or len({s.source_id for s in sources}) != len(sources)):
            raise StorageError("invalid_import_configuration")
        configuration = deepcopy(model.configuration)
        fingerprint = hashlib.sha256(canonical(configuration)).hexdigest()
        if fingerprint != model.configuration_fingerprint:
            raise StorageError("embedding_configuration_changed")
        snapshots, count, ids = [], 0, set()
        for source in sources:
            chunks, snapshot, _ = load_chunks(source, processed_root)
            snapshots.append(snapshot)
            count += len(chunks)
            ids.update(c.chunk_id for c in chunks)
        if expected_chunks is None:
            expected_chunks = count
        if count > MAX_INPUTS or count != expected_chunks or len(ids) != expected_chunks:
            raise StorageError("invalid_import_cardinality")
        descriptor = {"configuration": configuration, "snapshots": snapshots,
                      "sources": [s.model_dump(mode="json") for s in sources]}
        corpus_id = hashlib.sha256(canonical(descriptor)).hexdigest()
        register_vector(connection)
        with connection.transaction():
            connection.execute("SELECT pg_advisory_xact_lock(%s)", (LOCK_ID,))
            existing = connection.execute("SELECT corpus_id FROM knowledge.corpora WHERE corpus_id = %s",
                                          (corpus_id,)).fetchone()
            if existing is None:
                generated = generate_corpus(model, sources, processed_root, expected_chunks=expected_chunks)
                if generated.configuration != configuration or generated.snapshots != tuple(snapshots):
                    raise StorageError("import_snapshot_changed")
                entries, _ = validate_corpus(model, generated, sources, processed_root, expected_chunks=expected_chunks)
                connection.execute("""
                    INSERT INTO knowledge.corpora
                    (corpus_id, configuration, configuration_fingerprint, snapshots,
                     document_count, chunk_count, association_sha256)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """, (corpus_id, Jsonb(configuration), fingerprint, Jsonb(snapshots), len(sources),
                      expected_chunks, generated.metrics["association_sha256"]))
                for source, snapshot in zip(sources, snapshots, strict=True):
                    connection.execute("""
                        INSERT INTO knowledge.documents
                        (corpus_id, source_id, version, document_sha256, chunks_sha256, extraction_sha256, source)
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """, (corpus_id, source.source_id, source.version, source.sha256, snapshot["chunks_sha256"],
                          snapshot["extraction_sha256"], Jsonb(source.model_dump(mode="json"))))
                for ordinal, record in enumerate(generated.records):
                    entry = entries[record.chunk_id]
                    original = {k: v for k, v in entry["metadata"].items() if k != "embedding"}
                    connection.execute("""
                        INSERT INTO knowledge.chunks (corpus_id, chunk_id, source_id, ordinal, text, body, record)
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """, (corpus_id, record.chunk_id, record.source_id, ordinal,
                          entry["text"], original["body"], Jsonb(original)))
                    connection.execute("""
                        INSERT INTO knowledge.embeddings
                        (corpus_id, chunk_id, configuration_fingerprint, embedding, original_text_sha256,
                         embedding_text_sha256, prepared_input_sha256, tokens, vector_sha256)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """, (corpus_id, record.chunk_id, fingerprint, Vector(list(record.vector)),
                          record.original_text_sha256, record.embedding_text_sha256,
                          record.prepared_input_sha256, record.tokens, vector_hash(record.vector)))
                del entries, generated
            _verify_saved(connection, corpus_id, descriptor, model, sources, processed_root, expected_chunks)
            if model.configuration != configuration or model.configuration_fingerprint != fingerprint:
                raise StorageError("embedding_configuration_changed")
            connection.execute("UPDATE knowledge.corpora SET active = false WHERE active AND corpus_id <> %s",
                               (corpus_id,))
            connection.execute("UPDATE knowledge.corpora SET active = true WHERE corpus_id = %s", (corpus_id,))
        return {"status": "complete", "corpus_id": corpus_id, "document_count": len(sources),
                "chunk_count": expected_chunks, "reused": existing is not None}
    except (StorageError, EmbeddingError):
        raise
    except Exception:
        raise StorageError("corpus_import_failed") from None
