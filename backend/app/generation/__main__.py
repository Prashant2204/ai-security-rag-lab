"""Synthetic-only RAG CLI: offline BGE retrieval and mocked ChatGroq responses."""

import argparse
import asyncio
from copy import deepcopy
import hashlib
import json
from pathlib import Path

import httpx
from langchain_core.documents import Document
from langchain_core.vectorstores import InMemoryVectorStore
from pydantic import SecretStr

from app.embeddings.local import LocalEmbeddings
from app.ingestion.models import Source
from app.ingestion.pdf import read_bounded
from .provider import GenerationError, GenerationResponse, GroqSettings
from .rag import answer_question


def build_demo(model) -> tuple:
    """Five authored synthetic pages only; no real corpus or source approvals."""
    source = Source(source_id="synthetic-rag-demo", version="1", title="Synthetic RAG demo",
                    canonical_url="https://example.org/synthetic-rag", language="en",
                    publication_date=None, attribution_project="Synthetic demo", publisher="Synthetic demo",
                    license={"spdx_id": "MIT"}, redistribution="synthetic_demo_only",
                    input_relative_path="synthetic-demo.pdf", sha256="a" * 64, page_count=5)
    texts = ["Validate application inputs before processing them.",
             "Restrict tools to the permissions required for their task.",
             "Review model output before using it in another system.",
             "Apply access checks to retrieved documents.",
             "Keep credentials outside prompts and retrieved documents."]
    records, pages, documents = {}, {}, []
    for number, text in enumerate(texts, 1):
        cid = hashlib.sha256(text.encode()).hexdigest()
        record = {"chunk_id": cid, "source": source.model_dump(mode="json"), "text": text,
                  "body": text, "headings": [], "control_ids": [], "pdf_pages": [number],
                  "page_labels": {str(number): None}, "source_spans": [
                      {"pdf_page_number": number, "start": 0, "end": len(text),
                       "body_start": 0, "body_end": len(text)}]}
        records[cid] = record
        pages[source.source_id, number] = text
        documents.append(Document(id=cid, page_content=text, metadata={**deepcopy(record), "embedding": {
            "configuration_fingerprint": model.configuration_fingerprint}}))
    store = InMemoryVectorStore.from_documents(documents, model)
    return store, records, pages, frozenset({(source.source_id, source.version, source.sha256)})


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question", help="public/synthetic test question")
    parser.add_argument("--mock-response", type=Path, help="optional local structured-response JSON fixture")
    args = parser.parse_args()
    try:
        fixture = None
        if args.mock_response is not None:
            try:
                fixture = GenerationResponse.model_validate_json(read_bounded(args.mock_response, 65536))
            except Exception:
                raise GenerationError("invalid_mock_response") from None
        model = LocalEmbeddings()
        store, records, pages, policy = build_demo(model)

        def respond(request):
            data = json.loads(json.loads(request.content)["messages"][1]["content"])
            first = data["evidence"][0]
            answer = fixture.model_dump() if fixture is not None else {
                "status": "answered", "claims": [{"text": first["passages"][0]["text"], "citations": [
                    {"passage_id": first["passages"][0]["id"]}]}], "gaps": []}
            return httpx.Response(200, json={"id": "synthetic-mock", "object": "chat.completion",
                "created": 0, "model": "openai/gpt-oss-120b", "choices": [{"index": 0,
                    "finish_reason": "stop", "message": {"role": "assistant", "content": json.dumps(answer)}}]})

        result = asyncio.run(answer_question(
            store, args.question, GroqSettings(api_key=SecretStr("synthetic-demo-credential")),
            records, pages, authorized_sources=policy, mock_transport=httpx.MockTransport(respond)))
        print(json.dumps({"mode": "synthetic_mock", **result}))
        return 0
    except GenerationError as error:
        print(json.dumps({"status": "failed", "error": str(error)}))
        return 1
    except Exception:
        print(json.dumps({"status": "failed", "error": "rag_failed"}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
