"""Generation unit tests need no downloaded artifacts; real tokenizer is opt-in."""

import os
from types import SimpleNamespace

import pytest


@pytest.fixture(autouse=True)
def local_generation_tokenizer(monkeypatch):
    if os.environ.get("RUN_LOCAL_GENERATION_TESTS") != "1":
        from app.generation import budget

        # Conservative synthetic byte counter, not a substitute production tokenizer.
        monkeypatch.setattr(budget, "load_tokenizer", lambda: SimpleNamespace(
            encode=lambda text, **kwargs: SimpleNamespace(ids=list(text.encode("utf-8")))))
