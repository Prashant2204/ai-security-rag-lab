"""LangChain CPU embeddings with complete-input checks and an inference-time guard."""

import math
import hashlib
from importlib.metadata import version

from app.ingestion.chunking import canonical
from app.ingestion.models import ChunkRecord, PageRecord
from .assets import EmbeddingError, MODEL_DIR, MODEL_ID, REVISION, configure_environment, verify_model
from .preprocessing import policy_configuration, prepare_chunk_input

MAX_TOKENS = 512
DIMENSIONS = 384
BATCH_SIZE = 8
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "
MAX_INPUT_CHARACTERS = 65536
MAX_INPUTS = 10000


def embedding_configuration(artifacts: dict) -> dict:
    """Portable model/input identity, excluding paths and timestamps."""
    return {"schema_version": "1", "model_id": MODEL_ID, "revision": REVISION,
            "artifact_sha256": artifacts["sha256"], "device": "cpu", "dtype": "float32",
            "attention": "eager", "dimensions": DIMENSIONS, "max_tokens": MAX_TOKENS,
            "normalize_embeddings": True, "batch_size": BATCH_SIZE,
            "base_preparation": "newline-space-strip-lower-v1", "query_prefix": QUERY_PREFIX,
            "document_preprocessing": policy_configuration(),
            "runtime_versions": {name: version(name) for name in (
                "langchain-core", "langchain-huggingface", "sentence-transformers", "torch",
                "transformers", "tokenizers", "huggingface-hub", "numpy")}}


def prepare_input(text: str, *, query: bool = False) -> str:
    if (not isinstance(text, str) or not text.strip()
            or len(text) > MAX_INPUT_CHARACTERS):
        raise EmbeddingError("invalid_embedding_input")
    # Same newline transformation as the pinned HuggingFaceEmbeddings wrapper.
    return (QUERY_PREFIX if query else "") + text.replace("\n", " ")


class LocalEmbeddings:
    """Owns one verified model. Inference uses HuggingFaceEmbeddings, never an endpoint."""

    def __init__(self):
        configure_environment(offline=True)
        self.artifacts = verify_model()
        try:
            import torch
            from langchain_huggingface import HuggingFaceEmbeddings

            self._hf = HuggingFaceEmbeddings(
                model_name=str(MODEL_DIR),
                model_kwargs={"device": "cpu", "revision": REVISION,
                              "local_files_only": True, "trust_remote_code": False,
                              "prompts": {}, "default_prompt_name": None,
                              "model_kwargs": {"use_safetensors": True,
                                               "dtype": torch.float32,
                                               "attn_implementation": "eager"}},
                encode_kwargs={"batch_size": BATCH_SIZE, "normalize_embeddings": True,
                               "precision": "float32", "prompt": ""},
                query_encode_kwargs={"batch_size": BATCH_SIZE, "normalize_embeddings": True,
                                     "precision": "float32", "prompt": ""},
                multi_process=False, show_progress=False,
            )
            self._model = self._hf._client
            self._transformer = self._model[0]
            self._tokenizer = self._model.tokenizer
            if (self._model.max_seq_length != MAX_TOKENS
                    or self._tokenizer.model_max_length != MAX_TOKENS
                    or self._transformer.auto_model.config.max_position_embeddings != MAX_TOKENS
                    or self._model.get_sentence_embedding_dimension() != DIMENSIONS
                    or self._model.device.type != "cpu"):
                raise EmbeddingError("unexpected_model_configuration")
            self._model.eval()
            original_tokenize = self._model.tokenize

            def guarded_tokenize(texts, **kwargs):
                expected = [self._token_ids(text) for text in texts]
                if any(len(ids) > MAX_TOKENS for ids in expected):
                    raise EmbeddingError("embedding_token_limit")
                features = original_tokenize(texts, **kwargs)
                for row, mask, ids in zip(features["input_ids"], features["attention_mask"],
                                          expected, strict=True):
                    if row[mask.bool()].tolist() != ids:
                        raise EmbeddingError("embedding_token_mismatch")
                return features

            # The guard sees the actual strings passed by SentenceTransformer.encode,
            # including any prompt. It rejects truncation before the forward pass.
            self._model.tokenize = guarded_tokenize
        except EmbeddingError:
            raise
        except Exception:
            raise EmbeddingError("local_model_load_failed") from None

    @property
    def configuration(self) -> dict:
        return embedding_configuration(self.artifacts)

    @property
    def configuration_fingerprint(self) -> str:
        return hashlib.sha256(canonical(self.configuration)).hexdigest()

    def embed_chunks(self, chunks: list[ChunkRecord], pages: list[PageRecord]) -> list[list[float]]:
        """Use the same source-bound input views as preflight. Never mutate a chunk."""
        if not isinstance(chunks, list) or len(chunks) > MAX_INPUTS:
            raise EmbeddingError("invalid_embedding_batch")
        views = [prepare_chunk_input(chunk, pages) for chunk in chunks]
        return self.embed_documents([view.text for view in views])

    def _token_ids(self, prepared: str) -> list[int]:
        # Mirrors the pinned Sentence Transformers Transformer.tokenize preprocessing.
        prepared = prepared.strip()
        if self._transformer.do_lower_case:
            prepared = prepared.lower()
        try:
            return self._tokenizer(prepared, add_special_tokens=True,
                                   truncation=False, padding=False)["input_ids"]
        except Exception:
            raise EmbeddingError("embedding_tokenization_failed") from None

    def token_count(self, text: str, *, query: bool = False) -> int:
        """Count every special/prefix/context token without invoking inference."""
        return len(self._token_ids(prepare_input(text, query=query)))

    def _prepare(self, texts: list[str], *, query: bool = False) -> list[str]:
        if not isinstance(texts, list) or len(texts) > MAX_INPUTS:
            raise EmbeddingError("invalid_embedding_batch")
        prepared = [prepare_input(t, query=query) for t in texts]
        if any(len(self._token_ids(t)) > MAX_TOKENS for t in prepared):
            raise EmbeddingError("embedding_token_limit")
        return prepared

    @staticmethod
    def _validate_vectors(vectors: list[list[float]], count: int) -> list[list[float]]:
        if len(vectors) != count:
            raise EmbeddingError("invalid_embedding_vectors")
        for vector in vectors:
            if (len(vector) != DIMENSIONS or not all(math.isfinite(x) for x in vector)
                    or not math.isclose(sum(x*x for x in vector), 1, abs_tol=1e-4)):
                raise EmbeddingError("invalid_embedding_vectors")
        return vectors

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        prepared = self._prepare(texts)
        if not prepared:
            return []
        try:
            return self._validate_vectors(self._hf.embed_documents(prepared), len(prepared))
        except EmbeddingError:
            raise
        except Exception:
            raise EmbeddingError("local_embedding_failed") from None

    def embed_query(self, text: str) -> list[float]:
        prepared = self._prepare([text], query=True)
        try:
            return self._validate_vectors([self._hf.embed_query(prepared[0])], 1)[0]
        except EmbeddingError:
            raise
        except Exception:
            raise EmbeddingError("local_embedding_failed") from None
