"""Exact PostgreSQL candidates with local lexical fusion; original evidence stays local."""

from copy import deepcopy
import hashlib
import math
from pathlib import Path
import time

from pgvector import Vector
from pgvector.psycopg import register_vector
from psycopg.pq import TransactionStatus

from app.embeddings.assets import EmbeddingError
from app.embeddings.generation import _vector
from app.embeddings.local import MAX_INPUTS, MAX_TOKENS
from app.embeddings.preflight import load_corpus_manifest
from app.embeddings.retrieval import CANDIDATES, RETRIEVAL_POLICY, LexicalIndex
from app.ingestion.chunking import canonical
from app.ingestion.models import Source
from .corpus import _verify_saved, vector_hash
from .query_cache import QueryEmbeddingCache


class PostgresRetriever:
    """One validated corpus and one caller-owned connection for sequential local use.

    Startup validates all saved vectors against independent snapshots. Original
    metadata, lexical statistics and vector hashes remain in memory. Serving can retain
    bounded query vectors. Corpus activation changes require opening a new retriever.
    """

    def __init__(self, connection, model, sources: list[Source], processed_root: Path, *,
                 expected_chunks: int | None = None,
                 source_scope: frozenset[tuple[str, str, str]] | None = None,
                 excluded_chunks: frozenset[str] = frozenset(), cache_queries: bool = False):
        try:
            self.connection = connection
            self.embedding = model
            self._check_connection()
            if ((expected_chunks is not None and
                 (type(expected_chunks) is not int or not 0 < expected_chunks <= MAX_INPUTS))
                    or not sources or len({s.source_id for s in sources}) != len(sources)):
                raise EmbeddingError("invalid_retrieval_corpus")
            configuration = deepcopy(model.configuration)
            self._fingerprint = hashlib.sha256(canonical(configuration)).hexdigest()
            self._query_cache = QueryEmbeddingCache(self._fingerprint) if cache_queries else None
            self._check_configuration()
            count, snapshots = load_corpus_manifest(sources, processed_root)
            if expected_chunks is None:
                expected_chunks = count
            if count != expected_chunks:
                raise EmbeddingError("invalid_retrieval_corpus")
            self.snapshots = tuple(deepcopy(snapshots))
            descriptor = {"configuration": configuration, "snapshots": snapshots,
                          "sources": [s.model_dump(mode="json") for s in sources]}
            expected_id = hashlib.sha256(canonical(descriptor)).hexdigest()
            register_vector(connection)
            with connection.transaction():
                connection.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
                active = connection.execute("SELECT * FROM knowledge.corpora WHERE active").fetchone()
                if active is None:
                    raise EmbeddingError("empty_index")
                if active["configuration_fingerprint"] != self._fingerprint:
                    raise EmbeddingError("embedding_configuration_changed")
                if active["corpus_id"] != expected_id:
                    raise EmbeddingError("retrieval_snapshot_mismatch")
                self.corpus_id = expected_id
                self._header = {k: v for k, v in active.items() if k not in {"active", "created_at"}}
                entries = _verify_saved(connection, expected_id, descriptor, model, sources,
                                      processed_root, expected_chunks)
                self._entries = {}
                for ordinal, (cid, entry) in enumerate(entries.items()):
                    self._entries[cid] = {"ordinal": ordinal, "text": entry["text"],
                                          "metadata": entry["metadata"],
                                          "vector_sha256": vector_hash(entry["vector"])}
            # Keep full-corpus bindings/readiness; scope only search eligibility.
            # None preserves offline evaluation. An empty scope never means all.
            if source_scope is not None and type(source_scope) is not frozenset:
                raise EmbeddingError("invalid_retrieval_corpus")
            eligible = {cid: entry for cid, entry in self._entries.items()
                        if cid not in excluded_chunks and (source_scope is None or tuple(
                            entry["metadata"]["source"][key]
                            for key in ("source_id", "version", "sha256")) in source_scope)}
            if not eligible:
                raise EmbeddingError("empty_index")
            self._eligible = frozenset(eligible)
            self._lexical = LexicalIndex(eligible)
            self._check_configuration()
        except EmbeddingError:
            raise
        except Exception:
            raise EmbeddingError("invalid_retrieval_corpus") from None

    def _check_connection(self):
        if (not self.connection.autocommit
                or self.connection.info.transaction_status != TransactionStatus.IDLE):
            raise EmbeddingError("invalid_retrieval_connection")

    def _check_configuration(self):
        if self.embedding.configuration_fingerprint != self._fingerprint:
            if self._query_cache is not None:
                self._query_cache.clear()
            raise EmbeddingError("embedding_configuration_changed")

    def _check_corpus(self):
        """Called inside a read-only snapshot; no vector inference or file reload."""
        header = self.connection.execute("SELECT * FROM knowledge.corpora WHERE corpus_id = %s",
                                         (self.corpus_id,)).fetchone()
        if header is None or {k: v for k, v in header.items() if k not in {"active", "created_at"}} != self._header:
            raise EmbeddingError("retrieval_corpus_changed")
        counts = self.connection.execute("""
            SELECT (SELECT count(*) FROM knowledge.documents WHERE corpus_id = %s) AS documents,
                   (SELECT count(*) FROM knowledge.chunks WHERE corpus_id = %s) AS chunks,
                   (SELECT count(*) FROM knowledge.embeddings WHERE corpus_id = %s) AS embeddings
        """, (self.corpus_id,) * 3).fetchone()
        if counts != {"documents": header["document_count"], "chunks": len(self._entries),
                      "embeddings": len(self._entries)}:
            raise EmbeddingError("retrieval_corpus_changed")

    def check_ready(self) -> None:
        """Probe pinned local configuration and database consistency, without generation."""
        try:
            self._check_configuration()
            self._check_connection()
            with self.connection.transaction():
                self.connection.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
                self._check_corpus()
        except EmbeddingError:
            raise
        except Exception:
            raise EmbeddingError("retrieval_failed") from None

    def retrieve(self, question: str, k: int = 5) -> dict:
        """Fuse verified local candidates; output scores remain cosine, not confidence."""
        started = time.perf_counter()
        try:
            if type(k) is not int or not 1 <= k <= 20:
                raise EmbeddingError("invalid_retrieval_k")
            tokens = self.embedding.token_count(question, query=True)
            if tokens > MAX_TOKENS:
                raise EmbeddingError("embedding_token_limit")
            self._check_configuration()
            self._check_connection()
            lexical, exact = self._lexical.candidates(question)
            extra = set(lexical) | exact
            pool = min(max(k, CANDIDATES), len(self._eligible))
            # The existing wrapper alone owns prefixing/token guards. Never re-embed documents.
            cache = self._query_cache
            cached = cache.get(question) if cache is not None else None
            query, _ = _vector(self.embedding.embed_query(question) if cached is None else cached)
            self._check_configuration()
            with self.connection.transaction():
                self.connection.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
                self._check_corpus()
                # No approximate vector index. Ordinal only breaks exact distance ties.
                rows = self.connection.execute("""
                    WITH dense AS (
                        SELECT e.chunk_id FROM knowledge.embeddings e
                        JOIN knowledge.chunks c USING (corpus_id, chunk_id)
                        WHERE e.corpus_id = %s AND e.chunk_id = ANY(%s)
                        ORDER BY e.embedding <=> %s, c.ordinal LIMIT %s
                    )
                    SELECT c.chunk_id, c.ordinal, c.text, c.body, c.record,
                           e.embedding, e.configuration_fingerprint, e.original_text_sha256,
                           e.embedding_text_sha256, e.prepared_input_sha256, e.tokens, e.vector_sha256,
                           e.embedding <=> %s AS distance
                    FROM knowledge.embeddings e JOIN knowledge.chunks c USING (corpus_id, chunk_id)
                    WHERE e.corpus_id = %s AND e.chunk_id = ANY(%s) AND
                        (e.chunk_id IN (SELECT chunk_id FROM dense) OR e.chunk_id = ANY(%s))
                    ORDER BY distance ASC, c.ordinal ASC
                """, (self.corpus_id, list(self._eligible), Vector(list(query)), pool,
                      Vector(list(query)), self.corpus_id, list(self._eligible), list(extra))).fetchall()
                results, seen = [], set()
                for rank, row in enumerate(rows, 1):
                    expected = self._entries.get(row["chunk_id"])
                    if expected is None or row["chunk_id"] not in self._eligible or row["chunk_id"] in seen:
                        raise EmbeddingError("invalid_retrieval_result")
                    original = {key: value for key, value in expected["metadata"].items() if key != "embedding"}
                    binding = expected["metadata"]["embedding"]
                    if (row["ordinal"] != expected["ordinal"] or row["text"] != expected["text"]
                            or row["body"] != original["body"] or row["record"] != original
                            or any(row[key] != binding[key] for key in (
                                "configuration_fingerprint", "original_text_sha256", "embedding_text_sha256",
                                "prepared_input_sha256", "tokens"))
                            or row["vector_sha256"] != expected["vector_sha256"]
                            or vector_hash(row["embedding"].to_list()) != expected["vector_sha256"]
                            or not math.isfinite(row["distance"])):
                        raise EmbeddingError("invalid_retrieval_result")
                    seen.add(row["chunk_id"])
                    results.append({"rank": rank, "score": 1.0 - row["distance"], "chunk_id": row["chunk_id"],
                                    "text": row["text"], "metadata": deepcopy(expected["metadata"])})
                if not pool <= len(results) <= pool + len(extra) or not extra <= seen:
                    raise EmbeddingError("invalid_retrieval_result")
                by_id = {result["chunk_id"]: result for result in results}
                selected = self._lexical.select([r["chunk_id"] for r in results[:pool]], lexical, exact,
                                                {cid: r["score"] for cid, r in by_id.items()}, k,
                                                question=question)
                results = [dict(by_id[cid], rank=rank) for rank, cid in enumerate(selected, 1)]
                if len(results) != min(k, len(self._eligible)):
                    raise EmbeddingError("invalid_retrieval_result")
            self._check_configuration()
            if cache is not None and cached is None:
                cache.put(question, query)
            return {"k": k, "query_tokens": tokens, "configuration_fingerprint": self._fingerprint,
                    "query_seconds": time.perf_counter() - started, "retrieval_policy": RETRIEVAL_POLICY,
                    "results": results}
        except EmbeddingError:
            raise
        except Exception:
            raise EmbeddingError("retrieval_failed") from None
