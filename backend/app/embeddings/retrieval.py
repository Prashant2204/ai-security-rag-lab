"""Original-evidence retrieval with bounded dense/BM25 rank fusion."""

from collections import Counter
from copy import deepcopy
import json
import math
import re
import sys
import time
import unicodedata
from typing import Protocol

from langchain_core.vectorstores import InMemoryVectorStore

from .assets import EmbeddingError
from .local import MAX_TOKENS

CANDIDATES = 20
RETRIEVAL_POLICY = "dense20-bm25-20-rrf60-exact-metadata-id-guidance-v3"
STOP_WORDS = set("a an and are as at be by can do does for from how in into is it of on or our should that the their this to what when where which who with would".split())
REFERENCE_LOOKUP = re.compile(
    r"^\s*(?:(?:which|what)\s+|who\s+(?:are|were)\s+|"
    r"(?:(?:can|could|would)\s+you\s+)?(?:list|show|find|give|provide)\s+"
    r"(?:(?:me|the|all|some)\s+)*|"
    r"where\s+can\s+i\s+find\s+(?:the\s+)?)"
    r"(?:references?|bibliograph(?:y|ies)|further reading|reference links?|supporters|sponsors)\b",
    re.IGNORECASE)


def _reference_only(metadata: dict) -> bool:
    body = metadata["body"].lstrip()
    if body.startswith(("Mappings & References:", "References\n")):
        return True
    headings = metadata.get("headings", [])
    if not headings or metadata.get("control_ids"):
        return False
    heading = headings[-1]
    title = heading["text"]
    if title not in {"Reference Links", "Appendix B. References", "Supporters"} or not heading["source_spans"]:
        return False
    heading_start = heading["source_spans"][0]
    body_start = metadata["source_spans"][0]
    # A mixed chunk can start before its final section heading.
    if (body_start["pdf_page_number"], body_start["start"]) < (
            heading_start["pdf_page_number"], heading_start["start"]):
        return False
    return title != "Supporters" or body.startswith("Supporters\n")


class LexicalIndex:
    """Local text statistics over validated originals; never evidence or authorization."""

    def __init__(self, entries: dict):
        self.ordinal = {cid: i for i, cid in enumerate(entries)}
        self.counts, self.identifiers = {}, {}
        self.references = {cid for cid, entry in entries.items() if _reference_only(entry["metadata"])}
        for cid, entry in entries.items():
            self.counts[cid] = Counter(self.terms(entry["text"]))
            metadata = entry["metadata"]
            for identifier in metadata.get("control_ids", []) + [metadata.get("risk_id")]:
                if identifier:
                    self.identifiers.setdefault(identifier.casefold(), set()).add(cid)
        frequency = Counter(t for counts in self.counts.values() for t in counts)
        self.idf = {t: math.log(1 + (len(entries) - n + .5) / (n + .5)) for t, n in frequency.items()}
        sizes = {cid: sum(counts.values()) for cid, counts in self.counts.items()}
        average = sum(sizes.values()) / (len(entries) or 1) or 1
        self.normalizer = {cid: 1.2 * (.25 + .75 * size / average) for cid, size in sizes.items()}

    @staticmethod
    def terms(text: str) -> list[str]:
        return [t for t in re.findall(r"[a-z0-9]+", unicodedata.normalize("NFKC", text).casefold())
                if t not in STOP_WORDS]

    @staticmethod
    def identifier_tokens(text: str) -> list[str]:
        return re.findall(r"[a-z0-9]+(?:[.-][a-z0-9]+)*", unicodedata.normalize("NFKC", text).casefold())

    def candidates(self, question: str) -> tuple[list[str], set[str]]:
        tokens = sorted(set(self.terms(question)) & self.idf.keys())
        scores = {cid: sum(self.idf[t] * counts[t] * 2.2 / (counts[t] + self.normalizer[cid])
                           for t in tokens if counts[t]) for cid, counts in self.counts.items()}
        lexical = sorted((cid for cid, score in scores.items() if score > 0),
                         key=lambda cid: (-scores[cid], self.ordinal[cid]))[:CANDIDATES]
        exact = set()
        for token in self.identifier_tokens(question):
            exact.update(self.identifiers.get(token, ()))
        return lexical, exact

    def select(self, dense: list[str], lexical: list[str], exact: set[str], scores: dict, k: int, *,
               question: str) -> list[str]:
        demoted = () if REFERENCE_LOOKUP.match(question) else self.references
        if not lexical and not exact:
            return sorted(dense, key=lambda cid: cid in demoted)[:k]
        fused = Counter({cid: 1 / (60 + rank) for rank, cid in enumerate(dense, 1)})
        fused.update({cid: 1 / (60 + rank) for rank, cid in enumerate(lexical, 1)})
        return sorted(set(fused) | exact,
                      key=lambda cid: (cid not in exact, cid in demoted,
                                       -fused[cid], -scores[cid], self.ordinal[cid]))[:k]


class QueryTokenizer(Protocol):
    """Count complete prepared input with the retriever's own tokenizer."""

    def token_count(self, text: str, *, query: bool) -> int: ...


class Retriever(Protocol):
    """Return ranked original evidence and expose the tokenizer for contextual queries."""

    @property
    def embedding(self) -> QueryTokenizer: ...

    def retrieve(self, question: str, k: int = 5) -> dict: ...


def retrieve(store: InMemoryVectorStore | Retriever, question: str, k: int = 5) -> dict:
    """Select a trusted local backend; no fallback or inference/source policy changes."""
    try:
        if isinstance(store, InMemoryVectorStore):
            return _retrieve_in_memory(store, question, k)
        return store.retrieve(question, k)
    except EmbeddingError:
        raise
    except Exception:
        raise EmbeddingError("retrieval_failed") from None


def _retrieve_in_memory(store: InMemoryVectorStore, question: str, k: int = 5) -> dict:
    """Fuse bounded original candidates; returned scores remain cosine, not confidence."""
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
        index = getattr(store, "_lexical", None)
        if index is None or index.ordinal.keys() != store.store.keys():
            index = store._lexical = LexicalIndex(store.store)
        lexical, exact = index.candidates(question)
        # One guarded query embedding; the second local search reuses its vector.
        query = store.embedding.embed_query(question)
        pool = min(max(k, CANDIDATES), len(store.store))
        matches = store.similarity_search_with_score_by_vector(query, k=pool)
        dense = [document.id for document, _ in matches]
        if len(dense) != pool:
            raise EmbeddingError("invalid_retrieval_result")
        extra = (set(lexical) | exact) - set(dense)
        if extra:
            matches += store.similarity_search_with_score_by_vector(
                query, k=len(extra), filter=lambda document: document.id in extra)
        if {document.id for document, _ in matches} != set(dense) | extra:
            raise EmbeddingError("invalid_retrieval_result")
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
        by_id = {result["chunk_id"]: result for result in results}
        selected = index.select(dense, lexical, exact, {cid: r["score"] for cid, r in by_id.items()}, k,
                                question=question)
        results = [dict(by_id[cid], rank=rank) for rank, cid in enumerate(selected, 1)]
        if len(results) != min(k, len(store.store)):
            raise EmbeddingError("invalid_retrieval_result")
        if store.embedding.configuration_fingerprint != fingerprint:
            raise EmbeddingError("embedding_configuration_changed")
        return {"k": k, "query_tokens": tokens, "configuration_fingerprint": fingerprint,
                "query_seconds": time.perf_counter() - started, "retrieval_policy": RETRIEVAL_POLICY,
                "results": results}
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
