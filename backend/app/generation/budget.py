"""Offline GPT-OSS content accounting; explicit tokenizer-only acquisition."""

from copy import deepcopy
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import tempfile

from app.ingestion.pdf import checked_path, read_bounded
from .provider import GenerationError, GroqSettings

TOKENIZER_REVISION = "b5c939de8f754692c1647ca79fbf85e8c1e70f8a"
TOKENIZER_SHA256 = "0614fe83cadab421296e664e1f48f4261fa8fef6e03e63bb75c20f38e37d07d3"
TOKENIZER_SIZE = 27868174
TOKENIZER_DIR = Path(__file__).resolve().parents[3] / "data/tokenizers/gpt-oss-120b" / TOKENIZER_REVISION
TOKENIZER_URL = f"https://huggingface.co/openai/gpt-oss-120b/resolve/{TOKENIZER_REVISION}/tokenizer.json"
SUPPORTED_MODELS = frozenset({"openai/gpt-oss-120b", "openai/gpt-oss-20b"})
MAX_REQUEST_BYTES = 65536
MAX_INPUT_TOKENS = 5500
MAX_RESERVED_TOKENS = 7548  # 8,000 published TPM minus 452 headroom; not shared-quota admission.
INTERACTIVE_REQUEST_TOKENS = 8000  # User-confirmed TPM; sizing estimate, not quota admission.
FRAMING_RESERVE = 1024  # Provider chat/schema framing is not exposed by the API.


class TurnBudget:
    """At most two independently bounded calls; no duplicate TPM/turn quota ledger."""

    def __init__(self, completion_limit: int):
        if type(completion_limit) is not int or not 1 <= completion_limit <= 2048:
            raise GenerationError("invalid_generation_input")
        self.completion_limit = completion_limit
        self.budgets = []
        self.results = []

    def check(self, candidate):
        if (len(self.budgets) >= 2
                or candidate["reserved_total_tokens"] > INTERACTIVE_REQUEST_TOKENS
                or candidate["request_bytes"] > MAX_REQUEST_BYTES
                or candidate["reserved_completion_tokens"] > self.completion_limit):
            raise GenerationError("generation_input_budget_exceeded")

    def charge(self, candidate):
        self.check(candidate)
        self.budgets.append(deepcopy(candidate))

    def record(self, metrics):
        self.results.append(deepcopy(metrics))

    def metrics(self):
        if len(self.results) != len(self.budgets) or not self.results:
            raise GenerationError("invalid_answer")
        usage = {key: (sum(r["usage"][key] for r in self.results)
                       if all(r["usage"][key] is not None for r in self.results) else None)
                 for key in self.results[0]["usage"]}
        return {"usage": usage, "budget": {k: sum(b[k] for b in self.budgets) for k in self.budgets[0]},
                "provider_ms": round(sum(r["provider_ms"] for r in self.results), 3),
                "model_calls": len(self.results)}


def verified_tokenizer_bytes(directory: Path) -> bytes:
    try:
        data = read_bounded(checked_path(directory, "tokenizer.json"), TOKENIZER_SIZE)
        if len(data) != TOKENIZER_SIZE or hashlib.sha256(data).hexdigest() != TOKENIZER_SHA256:
            raise ValueError()
        return data
    except Exception:
        raise GenerationError("invalid_local_generation_tokenizer") from None


@lru_cache(maxsize=1)
def load_tokenizer():
    """No Hub/Transformers loader, environment changes, remote code or network."""
    try:
        from tokenizers import Tokenizer

        specification = json.loads(verified_tokenizer_bytes(TOKENIZER_DIR))
        # Count literal control-marker spellings as ordinary text, conservatively:
        # providers may escape them instead of accepting one special-token ID.
        # This changes counting only; outbound strings and citation text are intact.
        specification["added_tokens"] = []
        tokenizer = Tokenizer.from_str(json.dumps(specification))
        tokenizer.no_truncation()
        tokenizer.no_padding()
        return tokenizer
    except GenerationError:
        raise
    except Exception:
        raise GenerationError("invalid_local_generation_tokenizer") from None


def request_budget(content: bytes, settings: GroqSettings, *, interactive: bool = False) -> dict:
    """Size serialized requests without pretending estimates are provider quotas.

    Interactive estimates tokenize schema/overhead with no fabricated framing or
    TPM headroom. Actual Groq usage may differ. Historical evaluation retains its
    byte-charged overhead and framing reserve; its results are not recalculated.
    """
    if settings.model not in SUPPORTED_MODELS:
        raise GenerationError("unsupported_generation_budget_model")
    if len(content) > MAX_REQUEST_BYTES:
        raise GenerationError("generation_input_budget_exceeded")
    try:
        payload = json.loads(content)
        if payload["model"] != settings.model or payload["max_tokens"] != settings.max_completion_tokens:
            raise ValueError()
        messages = payload["messages"]
        if not isinstance(messages, list) or not 1 <= len(messages) <= 8:
            raise ValueError()
        overhead = deepcopy(payload)
        counts = []
        tokenizer = load_tokenizer()
        for original, empty in zip(messages, overhead["messages"], strict=True):
            if original["role"] not in {"system", "user"} or not isinstance(original["content"], str):
                raise ValueError()
            counts.append(len(tokenizer.encode(original["content"], add_special_tokens=False).ids))
            empty["content"] = ""
        # Keep byte metrics. Interactive sizing tokenizes overhead; historical
        # controlled evaluation retains its original conservative byte charge.
        overhead_bytes = len(json.dumps(overhead, ensure_ascii=False, separators=(",", ":")).encode())
        overhead_charge = (len(tokenizer.encode(json.dumps(overhead, ensure_ascii=False,
            separators=(",", ":")), add_special_tokens=False).ids) if interactive else overhead_bytes)
        framing = 0 if interactive else FRAMING_RESERVE
        reserved_input = sum(counts) + overhead_charge + framing
        total = reserved_input + settings.max_completion_tokens
        input_limit = INTERACTIVE_REQUEST_TOKENS if interactive else MAX_INPUT_TOKENS
        total_limit = INTERACTIVE_REQUEST_TOKENS if interactive else MAX_RESERVED_TOKENS
        if reserved_input > input_limit or total > total_limit:
            raise GenerationError("generation_input_budget_exceeded")
        return {"message_tokens": sum(counts), "overhead_bytes": overhead_bytes,
                "framing_reserve": framing, "reserved_input_tokens": reserved_input,
                "reserved_completion_tokens": settings.max_completion_tokens,
                "reserved_total_tokens": total, "request_bytes": len(content)}
    except GenerationError:
        raise
    except Exception:
        raise GenerationError("invalid_generation_request") from None


def acquire_tokenizer() -> dict:
    """Explicit setup only: fixed public tokenizer file, no credentials or weights."""
    import httpx

    try:
        checked_path(TOKENIZER_DIR, ".")
        TOKENIZER_DIR.mkdir(parents=True, exist_ok=True)
        target = TOKENIZER_DIR / "tokenizer.json"
        if target.exists():
            verified_tokenizer_bytes(TOKENIZER_DIR)
        else:
            with tempfile.TemporaryDirectory(prefix=".pending-", dir=TOKENIZER_DIR) as temporary:
                stage = Path(temporary)
                with httpx.Client(trust_env=False, timeout=30, follow_redirects=True) as client:
                    with client.stream("GET", TOKENIZER_URL) as response:
                        response.raise_for_status()
                        size = 0
                        with (stage / "tokenizer.json").open("xb") as handle:
                            for block in response.iter_bytes():
                                size += len(block)
                                if size > TOKENIZER_SIZE:
                                    raise ValueError()
                                handle.write(block)
                verified_tokenizer_bytes(stage)
                (stage / "tokenizer.json").replace(target)
        return {"revision": TOKENIZER_REVISION, "sha256": TOKENIZER_SHA256, "bytes": TOKENIZER_SIZE}
    except GenerationError:
        raise
    except Exception:
        raise GenerationError("generation_tokenizer_acquisition_failed") from None


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["acquire"])
    parser.parse_args()
    try:
        print(json.dumps(acquire_tokenizer(), sort_keys=True))
    except GenerationError as error:
        print(json.dumps({"error": str(error)}))
        raise SystemExit(1) from None
