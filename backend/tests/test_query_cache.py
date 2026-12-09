"""Deterministic expiry, memory bounds and exact keys for the serving query cache."""

from app.embeddings.local import DIMENSIONS
from app.storage import query_cache


VECTOR = (1.0,) + (0.0,) * (DIMENSIONS - 1)


def test_query_cache_uses_exact_opaque_keys_and_immutable_vectors():
    cache = query_cache.QueryEmbeddingCache("a" * 64)
    question = "How should I enforce the access check?"
    cache.put(question, VECTOR)
    assert cache.get(question) == VECTOR
    assert cache.get(question.lower()) is None
    assert cache.get(question + "\n") is None
    key, = cache._entries
    assert type(key) is bytes and len(key) == 32
    assert type(cache.get(question)) is tuple
    assert query_cache.QueryEmbeddingCache("a" * 64).get(question) is None


def test_query_cache_expiry_starts_at_write_and_hits_do_not_refresh_it(monkeypatch):
    now = [100.0]
    monkeypatch.setattr(query_cache, "monotonic", lambda: now[0])
    cache = query_cache.QueryEmbeddingCache("a" * 64)
    cache.put("first", VECTOR)
    now[0] += 59
    assert cache.get("first") == VECTOR
    cache.put("second", VECTOR)
    now[0] += 1
    assert cache.get("second") == VECTOR
    assert cache.get("first") is None
    assert len(cache._entries) == 1


def test_query_cache_bounds_vector_bytes_and_evicts_least_recently_used():
    cache = query_cache.QueryEmbeddingCache("a" * 64)
    for index in range(128):
        cache.put(f"query {index}", VECTOR)
    assert cache.get("query 0") == VECTOR
    cache.put("next query", VECTOR)
    assert cache.get("query 1") is None
    assert cache.get("query 0") == VECTOR
    assert len(cache._entries) == 128
    assert sum(len(vector) for _, vector in cache._entries.values()) == 384 * 1024
