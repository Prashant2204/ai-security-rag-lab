"""Explicit, allowlisted acquisition and offline verification of pinned model files."""

import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile

from app.ingestion.pdf import checked_path, read_bounded

PROJECT_ROOT = Path(__file__).resolve().parents[3]
MODEL_ID = "BAAI/bge-small-en-v1.5"
REVISION = "5c38ec7c405ec4b44b94cc5a9bb96e735b38267a"
MODEL_ROOT = PROJECT_ROOT / "data/models/bge-small-en-v1.5"
MODEL_DIR = MODEL_ROOT / REVISION
LOCK_PATH = Path(__file__).with_name("model-lock.json")


class EmbeddingError(Exception):
    """Fixed public error code, without source text, paths or upstream messages."""


def configure_environment(*, offline: bool) -> None:
    # Override inherited settings before importing the model libraries. Never send tokens.
    for key in ("HF_HUB_DISABLE_TELEMETRY", "HF_HUB_DISABLE_IMPLICIT_TOKEN", "DO_NOT_TRACK"):
        os.environ[key] = "1"
    for key in ("LANGCHAIN_TRACING", "LANGCHAIN_TRACING_V2", "LANGSMITH_TRACING"):
        os.environ[key] = "false"
    os.environ["HF_HOME"] = str(PROJECT_ROOT / "data/models/.hf-home")
    os.environ["HF_ENDPOINT"] = "https://huggingface.co"
    os.environ["TOKENIZERS_PARALLELISM"] = "false"
    os.environ["HF_HUB_OFFLINE"] = "1" if offline else "0"
    os.environ["TRANSFORMERS_OFFLINE"] = "1" if offline else "0"
    # Use ordinary HTTPS transfers; do not create a separate Xet cache.
    os.environ["HF_HUB_DISABLE_XET"] = "1"


def model_lock() -> dict:
    lock = json.loads(LOCK_PATH.read_bytes())
    if lock["model_id"] != MODEL_ID or lock["revision"] != REVISION:
        raise EmbeddingError("invalid_model_lock")
    return lock


def verify_model(directory: Path | None = None) -> dict:
    """Verify exact file membership, sizes and pinned SHA-256 content hashes."""
    try:
        directory = MODEL_DIR if directory is None else directory
        lock = model_lock()
        checked_path(directory, ".")
        entries = list(directory.rglob("*"))
        if any(p.is_symlink() or not (p.is_file() or p.is_dir()) for p in entries):
            raise ValueError()
        actual = {p.relative_to(directory).as_posix() for p in entries if p.is_file()}
        if actual != set(lock["files"]):
            raise ValueError()
        sha256s = {}
        for name, spec in lock["files"].items():
            data = read_bounded(checked_path(directory, name), spec["size"])
            if len(data) != spec["size"]:
                raise ValueError()
            sha256s[name] = hashlib.sha256(data).hexdigest()
            if sha256s[name] != spec["sha256"]:
                raise ValueError()
        return {"model_id": MODEL_ID, "revision": REVISION,
                "payload_bytes": sum(f["size"] for f in lock["files"].values()),
                "sha256": sha256s}
    except EmbeddingError:
        raise
    except Exception:
        raise EmbeddingError("invalid_local_model") from None


def acquire_model() -> dict:
    """Download only the locked files; expose the directory only after verification."""
    configure_environment(offline=False)
    checked_path(MODEL_ROOT, ".")
    MODEL_ROOT.mkdir(parents=True, exist_ok=True)
    if MODEL_DIR.exists():
        return verify_model()
    stage = Path(tempfile.mkdtemp(prefix=".pending-", dir=MODEL_ROOT))
    try:
        from huggingface_hub import hf_hub_download

        for name in model_lock()["files"]:
            hf_hub_download(repo_id=MODEL_ID, revision=REVISION, filename=name,
                            endpoint="https://huggingface.co", token=False,
                            local_dir=stage)
        # Hub transfer bookkeeping belongs only to this private staging directory.
        shutil.rmtree(stage / ".cache")
        result = verify_model(stage)
        stage.rename(MODEL_DIR)
        return result
    except EmbeddingError:
        raise
    except Exception:
        raise EmbeddingError("model_acquisition_failed") from None
    finally:
        if stage.exists():
            shutil.rmtree(stage)
