"""Bounded query vectors for a single retriever and its pinned encoder."""

from collections import OrderedDict
import hmac
from secrets import token_bytes
from struct import Struct
from time import monotonic

from app.embeddings.local import DIMENSIONS


_MAX_ENTRIES = 128
_TTL_SECONDS = 60.0
# Store exactly the validated Python floats with a fixed memory cost per vector.
_VECTOR = Struct(f"={DIMENSIONS}d")


class QueryEmbeddingCache:
    """The serving worker owns all access. A new retriever starts empty."""

    def __init__(self, encoder_fingerprint: str):
        self._encoder = encoder_fingerprint.encode("ascii") + b"\x00"
        self._secret = token_bytes(32)
        self._entries: OrderedDict[bytes, tuple[float, bytes]] = OrderedDict()

    def _key(self, question: str) -> bytes:
        return hmac.digest(self._secret, self._encoder + question.encode("utf-8"), "sha256")

    def get(self, question: str) -> tuple[float, ...] | None:
        now = monotonic()
        for key, (expires, _) in list(self._entries.items()):
            if expires <= now:
                del self._entries[key]
        key = self._key(question)
        entry = self._entries.get(key)
        if entry is None:
            return None
        self._entries.move_to_end(key)
        return _VECTOR.unpack(entry[1])

    def put(self, question: str, vector: tuple[float, ...]) -> None:
        key = self._key(question)
        self._entries[key] = (monotonic() + _TTL_SECONDS, _VECTOR.pack(*vector))
        self._entries.move_to_end(key)
        if len(self._entries) > _MAX_ENTRIES:
            self._entries.popitem(last=False)

    def clear(self) -> None:
        self._entries.clear()
