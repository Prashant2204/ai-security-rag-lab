"""Shared synthetic builders and invocation helpers; no test-module imports."""

import asyncio
from contextlib import contextmanager
from copy import deepcopy
import hashlib
import json
import math
import random

import httpx
from langchain_core.messages import HumanMessage, SystemMessage
from pydantic import SecretStr

from app.embeddings.local import prepare_input
from app.embeddings.generation import generate_corpus
from app.embeddings.preprocessing import text_hash
from app.generation import prompts, provider, rag
from app.generation.provider import GroqSettings, generate_structured
from app.ingestion import chunking, pdf
from app.ingestion.models import Limits, PageRecord, Source
from app.storage.corpus import import_corpus

SYNTHETIC_KEY = "synthetic-test-credential"
MESSAGES = [SystemMessage(content="Synthetic schema test."), HumanMessage(content="Synthetic question.")]
ANSWER = {"status": "answered", "claims": [
    {"text": "Validate inputs.", "citations": [{"passage_id": "E1.P1"}]}], "gaps": [], "clarifications": []}


def fixture_snapshot(tmp_path, texts, source_id="owasp-llm-top10"):
    source = Source(
        source_id=source_id, version="1.0", title="Synthetic security document",
        canonical_url="https://example.org/source", language="en", publication_date=None,
        attribution_project="Synthetic test project", license={"spdx_id": "MIT"},
        redistribution="not_approved_by_project", input_relative_path="synthetic.pdf",
        sha256="a" * 64, page_count=len(texts),
    )
    version = tmp_path / source.source_id / source.version
    run = version / "runs" / ("1" * 32)
    run.mkdir(parents=True)
    (version / "current.json").write_text(json.dumps({"run_id": run.name}))
    pages = [PageRecord(source_id=source_id, version=source.version, document_sha256=source.sha256,
                        pdf_page_number=i + 1, page_label=str(i), original_text=t,
                        text=pdf.normalize_text(t), status="ok" if t.strip() else "no_text", warnings={})
             for i, t in enumerate(texts)]
    (run / "pages.jsonl").write_text("".join(p.model_dump_json() + "\n" for p in pages))
    metadata = {"schema_version": "1.0", "source": source.model_dump(), "extraction": {
        "status": "complete", "limits": Limits().model_dump(), "page_count": len(pages),
        "empty_pages": [p.pdf_page_number for p in pages if not p.text], "warnings": {},
        "quality_review_required": any(not p.text for p in pages),
        "pages_sha256": hashlib.sha256((run / "pages.jsonl").read_bytes()).hexdigest(),
    }}
    (run / "document.json").write_text(json.dumps(metadata))
    return source, run


class QueryModel:
    configuration_fingerprint = "synthetic-fingerprint"

    def __init__(self):
        self.queries = []

    def token_count(self, text, *, query=False):
        assert query is True
        return len(prepare_input(text, query=True).split()) + 2

    def embed_query(self, text):
        self.queries.append(text)
        return [1.0, 0.0] + [0.0]*382


def entry(name, text, vector, fingerprint):
    return {"id": name, "text": text, "vector": vector,
            "metadata": {"chunk_id": name, "body": text,
                         "source": {"source_id": "synthetic-security", "version": "1",
                                    "canonical_url": "https://example.org/security", "license": {"spdx_id": "MIT"}},
                         "pdf_pages": [2], "page_labels": {"2": "1"},
                         "source_spans": [{"pdf_page_number": 2, "start": 0, "end": len(text),
                                           "body_start": 0, "body_end": len(text)}],
                         "headings": [], "control_ids": ["1.2.3"],
                         "embedding": {"configuration_fingerprint": fingerprint}}}


def unit_vector(text):
    values = [random.Random(text_hash(text) + str(i)).uniform(-1, 1) for i in range(384)]
    norm = math.sqrt(math.fsum(x*x for x in values))
    return [x/norm for x in values]


class FakeModel:
    def __init__(self):
        self.configuration = {"test_configuration": "stable"}
        self.calls = []

    @property
    def configuration_fingerprint(self):
        return hashlib.sha256(chunking.canonical(self.configuration)).hexdigest()

    def token_count(self, text):
        return 42

    def embed_documents(self, texts):
        self.calls.append(list(texts))
        return [unit_vector(t) for t in texts]


class RetrievalModel(FakeModel):
    def __init__(self):
        super().__init__()
        self.queries = []

    def token_count(self, text, *, query=False):
        return len(prepare_input(text, query=True).split()) + 2 if query else super().token_count(text)

    def embed_query(self, question):
        prepared = prepare_input(question, query=True)
        self.queries.append(prepared)
        return unit_vector(prepared)


@contextmanager
def importer(db):
    db.execute("SET ROLE rag_importer")
    try:
        yield db
    finally:
        db.execute("RESET ROLE")


def load_corpus(db, model, corpus):
    source, chunks, _, _, root = corpus
    with importer(db):
        return import_corpus(db, model, [source], root, expected_chunks=len(chunks))


SETTINGS = provider.GroqSettings(api_key=SecretStr("synthetic-rag-test-credential"))


QUESTION = "Which security controls should I apply?"


class DemoEmbeddings(QueryModel):
    def __init__(self):
        super().__init__()
        self.document_calls = 0

    def embed_documents(self, texts):
        self.document_calls += 1
        return [[1., 0.] + [0.] * 382 for _ in texts]


def evidence_text(row):
    return (row["context_before"] + "".join(p["context_before"] + p["text"]
            for p in row["passages"]) + row["context_after"])


def response_for(data):
    first = data["evidence"][0]["passages"][0]
    return {"status": "answered", "claims": [{"text": first["text"], "citations": [
        {"passage_id": first["id"]}]}], "gaps": []}


def invoke(demo, response_factory=response_for, *, question=QUESTION, authorized=True, transport=True, history=None, interactive=False):
    store, records, pages, policy = demo
    calls = []
    def handler(request):
        calls.append(json.loads(request.content))
        data = json.loads(calls[-1]["messages"][1]["content"])
        answer = response_factory(data)
        return httpx.Response(200, json={"id": "synthetic", "object": "chat.completion", "created": 0,
            "model": "openai/gpt-oss-120b", "choices": [{"index": 0, "finish_reason": "stop",
                "message": {"role": "assistant", "content": json.dumps(answer)}}]})
    result = asyncio.run(rag.answer_question(
        store, question, SETTINGS, records, pages,
        authorized_sources=policy if authorized else frozenset(),
        mock_transport=httpx.MockTransport(handler) if transport else None, history=history, interactive=interactive))
    return result, calls


def mapped_response(demo, body, spans, page_texts):
    store, records, pages, _ = demo
    prepared = prompts.prepare_request(store, QUESTION, SETTINGS, authorized_sources=demo[3])
    first = prepared["citations"]["E1"]
    ref = records[first["chunk_id"]]
    # Isolate these synthetic page maps from the other four evidence documents.
    ref["source"]["source_id"] = "synthetic-mapped-demo"
    source_id = ref["source"]["source_id"]
    ref.update(body=body, text=body, source_spans=spans, pdf_pages=sorted(page_texts),
               page_labels={str(n): f"label-{n}" for n in page_texts})
    for n, text in page_texts.items():
        pages[source_id, n] = text
    first.update(text=body, metadata={**deepcopy(ref), "embedding": first["metadata"]["embedding"]})
    return prepared["citations"], ref


def replace_synthetic_page(demo, index, text):
    """Replace a synthetic test original and its independent store association."""
    store, records, pages, _ = demo
    old_id = list(store.store)[index]
    entry = store.store.pop(old_id)
    record = records.pop(old_id)
    cid = hashlib.sha256(text.encode()).hexdigest()
    number = record["pdf_pages"][0]
    record.update(chunk_id=cid, text=text, body=text, source_spans=[{
        "pdf_page_number": number, "start": 0, "end": len(text), "body_start": 0, "body_end": len(text)}])
    records[cid] = record
    pages[record["source"]["source_id"], number] = text
    store.store[cid] = {**entry, "id": cid, "text": text,
                        "metadata": {**deepcopy(record), "embedding": entry["metadata"]["embedding"]}}


def settings(**kwargs):
    return GroqSettings(api_key=SecretStr(SYNTHETIC_KEY), **kwargs)


def completion(answer=ANSWER, *, finish="stop", content=None, **message_fields):
    return httpx.Response(200, json={
        "id": "synthetic-completion", "object": "chat.completion", "created": 0,
        "model": "openai/gpt-oss-120b",
        "choices": [{"index": 0, "finish_reason": finish, "message": {
            "role": "assistant", "content": json.dumps(answer) if content is None else content,
            **message_fields}}],
        "usage": {"prompt_tokens": 100, "completion_tokens": 50, "total_tokens": 150}})


def run_corpus(model, corpus, **kwargs):
    source, chunks, _, _, root = corpus
    return generate_corpus(model, [source], root,
                           expected_chunks=kwargs.get("expected_chunks", len(chunks)))


def run_provider(handler, *, config=None, messages=None):
    return asyncio.run(generate_structured(MESSAGES if messages is None else messages,
                                          config or settings(), mock_transport=httpx.MockTransport(handler)))
