"""Build LangChain's in-memory store from validated vectors, without re-embedding."""

import hashlib
from pathlib import Path
import struct
import time

from langchain_core.documents import Document
from langchain_core.vectorstores import InMemoryVectorStore

from app.ingestion.chunking import canonical
from app.ingestion.models import Source
from .assets import EmbeddingError
from .generation import CorpusEmbeddings, DIMENSIONS, EXPECTED_CHUNKS, _vector, peak_rss_bytes
from .local import prepare_input
from .preflight import load_chunks
from .preprocessing import prepare_chunk_input, text_hash


def build_index(model, corpus: CorpusEmbeddings, sources: list[Source], processed_root: Path,
                *, expected_chunks: int = EXPECTED_CHUNKS) -> tuple[InMemoryVectorStore, dict]:
    """Return only a complete, verified built-in store; no search or persistence."""
    started = time.perf_counter()
    try:
        fingerprint = hashlib.sha256(canonical(corpus.configuration)).hexdigest()
        if (model.configuration != corpus.configuration
                or model.configuration_fingerprint != fingerprint):
            raise EmbeddingError("embedding_configuration_changed")
        ids = [r.chunk_id for r in corpus.records]
        if len(ids) != expected_chunks or not ids or len(set(ids)) != len(ids):
            raise EmbeddingError("invalid_index_cardinality")
        if not sources or len({s.source_id for s in sources}) != len(sources):
            raise EmbeddingError("invalid_index_sources")
        records = {r.chunk_id: r for r in corpus.records}
        documents, entries, snapshots = {}, {}, []
        for source in sources:
            chunks, snapshot, pages = load_chunks(source, processed_root)
            snapshots.append(snapshot)
            for chunk in chunks:
                if chunk.chunk_id in documents or chunk.chunk_id not in records:
                    raise EmbeddingError("invalid_index_association")
                record = records[chunk.chunk_id]
                view = prepare_chunk_input(chunk, pages)
                if (record.source_id != source.source_id or record.source_version != source.version
                        or record.chunks_sha256 != snapshot["chunks_sha256"]
                        or record.configuration_fingerprint != fingerprint
                        or record.original_text_sha256 != view.original_text_sha256
                        or record.embedding_text_sha256 != view.embedding_text_sha256
                        or record.prepared_input_sha256 != text_hash(prepare_input(view.text))
                        or record.tokens != model.token_count(view.text)):
                    raise EmbeddingError("invalid_index_association")
                vector, _ = _vector(record.vector)
                # Preserve the entire original record; additional embedding metadata
                # has its own namespace and never changes citation coordinates.
                metadata = chunk.model_dump(mode="json")
                metadata["embedding"] = {
                    "configuration_fingerprint": fingerprint,
                    "chunks_sha256": record.chunks_sha256,
                    "original_text_sha256": record.original_text_sha256,
                    "embedding_text_sha256": record.embedding_text_sha256,
                    "prepared_input_sha256": record.prepared_input_sha256,
                    "tokens": record.tokens}
                document = Document(id=chunk.chunk_id, page_content=chunk.text, metadata=metadata)
                documents[chunk.chunk_id] = document
                entries[chunk.chunk_id] = {"id": document.id, "vector": list(vector),
                                          "text": document.page_content, "metadata": document.metadata}
        if len(entries) != expected_chunks or set(entries) != set(records):
            raise EmbeddingError("invalid_index_cardinality")
        if tuple(snapshots) != corpus.snapshots:
            raise EmbeddingError("index_snapshot_mismatch")
        # Validate the original ordered vector-to-input binding, independently of
        # dictionary/document traversal order. This also catches swapped vectors.
        associations = hashlib.sha256()
        for record in corpus.records:
            associations.update(canonical({"chunk_id": record.chunk_id,
                                           "configuration_fingerprint": fingerprint,
                                           "prepared_input_sha256": record.prepared_input_sha256,
                                           "vector_sha256": hashlib.sha256(struct.pack(
                                               f"<{DIMENSIONS}f", *entries[record.chunk_id]["vector"])).hexdigest()}))
        if associations.hexdigest() != corpus.metrics["association_sha256"]:
            raise EmbeddingError("invalid_index_association")
        store = InMemoryVectorStore(embedding=model)
        # The pinned implementation exposes this public dictionary but has no
        # add_embeddings method. add_documents would unnecessarily re-embed text.
        store.store = entries
        restored = store.get_by_ids(ids)
        if (len(restored) != expected_chunks or {d.id for d in restored} != set(records)
                or len(store.store) != expected_chunks):
            raise EmbeddingError("invalid_index_cardinality")
        for document in restored:
            expected = documents[document.id]
            if (document.page_content != expected.page_content or document.metadata != expected.metadata
                    or tuple(store.store[document.id]["vector"]) != records[document.id].vector):
                raise EmbeddingError("invalid_index_association")
        if model.configuration != corpus.configuration or model.configuration_fingerprint != fingerprint:
            raise EmbeddingError("embedding_configuration_changed")
        return store, {"document_count": len(restored), "vector_count": len(entries),
                       "configuration_fingerprint": fingerprint,
                       "association_sha256": associations.hexdigest(),
                       "index_seconds": time.perf_counter() - started,
                       "peak_rss_bytes": peak_rss_bytes(), "precomputed_vectors": True}
    except EmbeddingError:
        raise
    except Exception:
        raise EmbeddingError("index_construction_failed") from None
