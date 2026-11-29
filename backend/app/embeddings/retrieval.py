"""Common evidence contract, retaining the approved in-memory cosine retriever."""

from copy import deepcopy
import json
import math
import sys
import time
from typing import Protocol

from langchain_core.vectorstores import InMemoryVectorStore

from .assets import EmbeddingError
from .local import MAX_TOKENS


class Retriever(Protocol):
    """Return ranked original evidence in the existing retrieval response format."""

    def retrieve(self, question: str, k: int = 5) -> dict: ...


def retrieve(store: InMemoryVectorStore | Retriever, question: str, k: int = 5) -> dict:
    """Select a trusted local backend; no fallback, ranking changes or inference policy."""
    try:
        if isinstance(store, InMemoryVectorStore):
            return _retrieve_in_memory(store, question, k)
        return store.retrieve(question, k)
    except EmbeddingError:
        raise
    except Exception:
        raise EmbeddingError("retrieval_failed") from None


def _retrieve_in_memory(store: InMemoryVectorStore, question: str, k: int = 5) -> dict:
    """Return original evidence in built-in rank order; scores are not confidence."""
    started = time.perf_counter()
    try:
        if type(k) is not int or not 1 <= k <= 20:
            raise EmbeddingError("invalid_retrieval_k")
        tokens = store.embedding.token_count(question, query=True)
        if tokens > MAX_TOKENS:
            raise EmbeddingError("embedding_token_limit")
        if not store.store:
            raise EmbeddingError("empty_index")
        fingerprint = store.embedding.configuration_fingerprint
        if any(entry["metadata"]["embedding"]["configuration_fingerprint"] != fingerprint
               for entry in store.store.values()):
            raise EmbeddingError("embedding_configuration_changed")
        # The approved embed_query method prepares the instruction exactly once,
        # validates complete tokens and guards actual model inputs. Do not prefix here.
        matches = store.similarity_search_with_score(question, k=k)
        results, seen = [], set()
        for rank, (document, score) in enumerate(matches, 1):
            if (document.id in seen or document.id not in store.store or not math.isfinite(score)
                    or document.metadata["chunk_id"] != document.id
                    or document.metadata["embedding"]["configuration_fingerprint"] != fingerprint
                    or document.page_content != store.store[document.id]["text"]
                    or document.metadata != store.store[document.id]["metadata"]):
                raise EmbeddingError("invalid_retrieval_result")
            seen.add(document.id)
            results.append({"rank": rank, "score": float(score), "chunk_id": document.id,
                            "text": document.page_content, "metadata": deepcopy(document.metadata)})
        if len(results) != min(k, len(store.store)):
            raise EmbeddingError("invalid_retrieval_result")
        if store.embedding.configuration_fingerprint != fingerprint:
            raise EmbeddingError("embedding_configuration_changed")
        return {"k": k, "query_tokens": tokens, "configuration_fingerprint": fingerprint,
                "query_seconds": time.perf_counter() - started, "results": results}
    except EmbeddingError:
        raise
    except Exception:
        raise EmbeddingError("retrieval_failed") from None


def query_session(store: InMemoryVectorStore, k: int = 5) -> int:
    """Reuse one index for successive questions; invalid questions do not rebuild it."""
    while True:
        try:
            question = input("Question (/exit to quit)> " if sys.stdin.isatty() else "")
        except (EOFError, KeyboardInterrupt):
            return 0
        if question.strip() == "/exit":
            return 0
        try:
            print(json.dumps({"status": "ok", **retrieve(store, question, k=k)}, ensure_ascii=False))
        except EmbeddingError as error:
            print(json.dumps({"status": "failed", "error": str(error)}))
