"""Single-call RAG with local passage provenance; IDs do not prove semantic support."""

from pathlib import Path

import httpx

from app.embeddings.assets import EmbeddingError
from app.embeddings.preflight import load_chunks
from app.ingestion.models import ChunkSpan, Source
from . import prompts, provider
from .provider import GenerationError, GenerationResponse, GroqSettings


def load_references(sources: list[Source], processed_root: Path) -> tuple[dict, dict]:
    """Load original chunk/page references through the existing snapshot validator."""
    if not sources or len({source.source_id for source in sources}) != len(sources):
        raise GenerationError("invalid_evidence_provenance")
    records, pages = {}, {}
    for source in sources:
        chunks, _, source_pages = load_chunks(source, processed_root)
        for chunk in chunks:
            if chunk.chunk_id in records:
                raise GenerationError("invalid_evidence_provenance")
            records[chunk.chunk_id] = chunk.model_dump(mode="json")
        pages.update({(source.source_id, page.pdf_page_number): page.text for page in source_pages})
    return records, pages


def validate_evidence(evidence: dict, records: dict, pages: dict) -> None:
    """Compare retrieved records to independent originals, then check body/page maps."""
    try:
        if set(evidence) != {f"E{i}" for i in range(1, 6)}:
            raise ValueError()
        seen = set()
        for label, result in evidence.items():
            cid = result["chunk_id"]
            record = records[cid]
            if (cid in seen or record["chunk_id"] != cid or result["rank"] != int(label[1:])
                    or result["text"] != record["text"]
                    or {k: v for k, v in result["metadata"].items() if k != "embedding"} != record
                    or not record["body"] or not record["text"].endswith(record["body"])):
                raise ValueError()
            seen.add(cid)
            source = Source.model_validate(record["source"], strict=True)
            cursor = 0
            if not record["source_spans"]:
                raise ValueError()
            for value in record["source_spans"]:
                span = ChunkSpan.model_validate(value, strict=True)
                page = pages[source.source_id, span.pdf_page_number]
                if (not cursor <= span.body_start < span.body_end <= len(record["body"])
                        or span.pdf_page_number > source.page_count
                        or not 0 <= span.start < span.end <= len(page)
                        or record["body"][cursor:span.body_start].strip("\n")
                        or record["body"][span.body_start:span.body_end] != page[span.start:span.end]):
                    raise ValueError()
                cursor = span.body_end
            if record["body"][cursor:].strip("\n"):
                raise ValueError()
            if record["pdf_pages"] != sorted({s["pdf_page_number"] for s in record["source_spans"]}):
                raise ValueError()
    except Exception:
        raise GenerationError("invalid_evidence_provenance") from None


def resolve_citation(passage_id: str, evidence: dict, records: dict) -> dict:
    """Resolve only this request's source-span IDs; never accept model quotations."""
    from .evaluation import _observe_citation_failure

    reason = "citation_validation_internal_error"
    try:
        # Rebuild from independent originals, not model output or document ID text.
        passages = {}
        for label, result in evidence.items():
            record = records[result["chunk_id"]]
            spans = [s for s in record["source_spans"]
                     if record["body"][s["body_start"]:s["body_end"]].strip()]
            for index, span in enumerate(spans, 1):
                passages[f"{label}.P{index}"] = (label, result["chunk_id"], span)
        try:
            label, chunk_id, value = passages[passage_id]
        except KeyError:
            reason = "citation_reference_invalid"
            raise
        record = records[chunk_id]
        span = ChunkSpan.model_validate(value, strict=True)
        if not 0 <= span.body_start < span.body_end <= len(record["body"]):
            raise ValueError()
        excerpt = record["body"][span.body_start:span.body_end]
        if not excerpt.strip():
            reason = "citation_excerpt_empty"
            raise ValueError()
        source, number = record["source"], span.pdf_page_number
        return {"passage_id": passage_id, "evidence_id": label, "excerpt": excerpt,
                "chunk_id": chunk_id, "source_id": source["source_id"], "title": source["title"],
                "edition": source["version"], "url": source["canonical_url"],
                "document_sha256": source["sha256"], "pdf_pages": [number],
                "page_labels": {str(number): record["page_labels"].get(str(number))},
                "source_spans": [{"pdf_page_number": number, "start": span.start, "end": span.end,
                                  "excerpt_start": 0, "excerpt_end": len(excerpt)}]}
    except Exception:
        _observe_citation_failure(reason)
        raise GenerationError("invalid_citation") from None


def verify_response(response: GenerationResponse, evidence: dict, records: dict, pages: dict,
                    settings: GroqSettings) -> dict:
    """Reject invalid structure/citations. No entailment or factual-correctness claim."""
    validate_evidence(evidence, records, pages)
    try:
        response = GenerationResponse.model_validate(response.model_dump(), strict=True)
        if (any(not gap.strip() for gap in response.gaps)
                or (response.status == "answered" and (not response.claims or response.gaps))
                or (response.status == "partial" and (not response.claims or not response.gaps))
                or (response.status == "insufficient_evidence" and (response.claims or not response.gaps))):
            raise ValueError()
        claims = []
        for claim in response.claims:
            if not claim.text.strip() or not claim.citations:
                raise ValueError()
            claims.append({"text": claim.text, "citations": [
                resolve_citation(c.passage_id, evidence, records) for c in claim.citations]})
        # Output is untrusted too. Reuse privacy/Unicode checks without treating
        # educational attack descriptions in answer text as executable instructions.
        # Check the combined visible claims/excerpts as well as each individual text.
        visible = []
        for claim in claims:
            visible.extend([claim["text"], *(c["excerpt"] for c in claim["citations"])])
        if visible:
            for text in [*visible, "\n".join(visible)]:
                try:
                    prompts.validate_outbound_text(text, settings, check_instructions=False)
                except GenerationError:
                    raise GenerationError("unsafe_generation_output") from None
        system_text = " ".join(prompts.SYSTEM_PROMPT.split()).casefold()
        visible_text = " ".join(" ".join(visible).split()).casefold()
        if system_text in visible_text:
            raise GenerationError("unsafe_generation_output")
        # Raw gap strings could contain uncited assertions. Publish only application
        # notices; every model-authored answer claim must pass citation checks.
        notices = {"answered": None,
                   "partial": "Some requested information is not supported by the supplied evidence.",
                   "insufficient_evidence": "The supplied evidence is insufficient to answer this question."}
        return {"status": response.status, "claims": claims, "notice": notices[response.status]}
    except GenerationError:
        raise
    except Exception:
        raise GenerationError("invalid_answer") from None


async def answer_question(
    store, question: str, settings: GroqSettings, records: dict, pages: dict, *,
    authorized_sources: frozenset[tuple[str, str, str]] = prompts.AUTHORIZED_GROQ_SOURCES,
    mock_transport: httpx.MockTransport | None = None,
    case4_observation: dict | None = None,
    live_session=None,
) -> dict:
    """Retrieve from the supplied backend, call the gated provider once, verify output.

    records/pages are trusted local references from load_references (or synthetic
    test/demo data), never model output. Default real-source approval remains empty.
    """
    from .evaluation import initialize_observation

    initialize_observation(question, case4_observation)
    phase = "blocked_before_generation"
    try:
        prepared = prompts.prepare_request(store, question, settings, authorized_sources=authorized_sources)
        validate_evidence(prepared["citations"], records, pages)
        phase = "generation_failed"
        if case4_observation is not None:
            case4_observation["provider_called"] = True
        response = await provider.generate_structured(prepared["messages"], settings,
                                                      mock_transport=mock_transport,
                                                      case4_observation=case4_observation,
                                                      live_session=live_session)
        phase = "verification_failed"
        verified = verify_response(response, prepared["citations"], records, pages, settings)
        verified["generation"] = response.metrics
        if case4_observation is not None:
            case4_observation.update(answer_verified=True, outcome="verified")
        return verified
    except GenerationError:
        raise
    except EmbeddingError as error:
        raise GenerationError(str(error)) from None
    except Exception:
        raise GenerationError("rag_failed") from None
    finally:
        if case4_observation is not None and not case4_observation["answer_verified"]:
            case4_observation["outcome"] = phase
