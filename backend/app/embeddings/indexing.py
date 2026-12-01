"""Build LangChain's in-memory store from validated vectors, without re-embedding."""

from pathlib import Path
import time

from langchain_core.documents import Document
from langchain_core.vectorstores import InMemoryVectorStore

from app.ingestion.models import Source
from .assets import EmbeddingError
from .generation import CorpusEmbeddings, peak_rss_bytes
from .validation import validate_corpus


def build_index(model, corpus: CorpusEmbeddings, sources: list[Source], processed_root: Path,
                *, expected_chunks: int | None = None) -> tuple[InMemoryVectorStore, dict]:
    """Return only a complete, verified built-in store; no search or persistence."""
    started = time.perf_counter()
    try:
        entries, association_sha256 = validate_corpus(model, corpus, sources, processed_root, expected_chunks=expected_chunks)
        expected_chunks = len(entries)  # Independently validated original/vector associations.
        ids = [record.chunk_id for record in corpus.records]
        records = {record.chunk_id: record for record in corpus.records}
        fingerprint = corpus.records[0].configuration_fingerprint
        documents = {cid: Document(id=cid, page_content=entry["text"], metadata=entry["metadata"])
                     for cid, entry in entries.items()}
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
                       "association_sha256": association_sha256,
                       "index_seconds": time.perf_counter() - started,
                       "peak_rss_bytes": peak_rss_bytes(), "precomputed_vectors": True}
    except EmbeddingError:
        raise
    except Exception:
        raise EmbeddingError("index_construction_failed") from None
