"""Single-call RAG with local passage provenance; IDs do not prove semantic support."""

import unicodedata
from pathlib import Path

import httpx

from app.embeddings.assets import EmbeddingError
from app.embeddings.preflight import load_references as _load_references
from app.ingestion.models import ChunkSpan, Source
from . import prompts, provider
from .diagnostics import _observe, development_stage
from .provider import CLARIFICATION_QUESTIONS, GenerationError, GenerationResponse, GroqSettings


def load_references(sources: list[Source], processed_root: Path) -> tuple[dict, dict]:
    """Keep the RAG error contract while sharing original snapshot loading."""
    try:
        return _load_references(sources, processed_root)
    except EmbeddingError as error:
        if str(error) == "invalid_evidence_provenance":
            raise GenerationError("invalid_evidence_provenance") from None
        raise


def validate_evidence(evidence: dict, records: dict, pages: dict, *, interactive: bool = False) -> None:
    """Check independent provenance and, for outbound interactive evidence, excerpt policy."""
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
    if interactive and any(not prompts.interactive_excerpt_allowed(records[result["chunk_id"]])
                           for result in evidence.values()):
        raise GenerationError("source_transmission_not_authorized")


def resolve_citation(passage_id: str, evidence: dict, records: dict, *, allowed_passages=None) -> dict:
    """Resolve only this request's source-span IDs; never accept model quotations."""
    from .diagnostics import _observe_citation_failure

    reason = "citation_validation_internal_error"
    try:
        if allowed_passages is not None and passage_id not in allowed_passages:
            reason = "citation_reference_invalid"
            raise ValueError()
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
                    settings: GroqSettings, *, allowed_passages=None) -> dict:
    """Reject invalid structure/citations. No entailment or factual-correctness claim."""
    from .diagnostics import _observe_answer_failure

    validate_evidence(evidence, records, pages)
    reason = "answer_schema_invalid"
    try:
        response = GenerationResponse.model_validate(response.model_dump(), strict=True)
        reason = "answer_validation_internal_error"
        # Same fail-closed rules as before; fixed reasons contain no rejected data.
        for invalid, failure in (
            (any(not gap.strip() for gap in response.gaps), "answer_gap_blank"),
            (len(set(response.clarifications)) != len(response.clarifications), "answer_clarifications_duplicate"),
            (response.status == "needs_context" and (not response.clarifications or response.gaps), "answer_needs_context_shape"),
            (response.status != "needs_context" and response.clarifications, "answer_clarifications_unexpected"),
            (response.status == "answered" and (not response.claims or response.gaps), "answer_answered_shape"),
            (response.status == "partial" and (not response.claims or not response.gaps), "answer_partial_shape"),
            (response.status == "insufficient_evidence" and (response.claims or not response.gaps), "answer_insufficient_evidence_shape"),
        ):
            if invalid:
                reason = failure
                raise ValueError()
        claims = []
        for claim in response.claims:
            if not claim.text.strip():
                reason = "answer_claim_blank"
                raise ValueError()
            if not claim.citations:
                reason = "answer_claim_uncited"
                raise ValueError()
            claims.append({"text": claim.text, "citations": [
                resolve_citation(c.passage_id, evidence, records, allowed_passages=allowed_passages)
                for c in claim.citations]})
        # Output is untrusted too. Reuse privacy/Unicode checks without treating
        # educational attack descriptions in answer text as executable instructions.
        # Only fixed application questions can bypass claim citations. The model
        # cannot smuggle uncited advice, arbitrary gap text or secrets into them.
        visible = [CLARIFICATION_QUESTIONS[code] for code in response.clarifications]
        citation_metadata = []
        for claim in claims:
            visible.append(claim["text"])
            for citation in claim["citations"]:
                visible.append(citation["excerpt"])
                citation_metadata.extend((citation["source_id"], citation["title"],
                                          citation["edition"], citation["url"]))
                # Omit only safe blank labels from scanning. Keep unsafe controls visible to the guard.
                citation_metadata.extend(
                    label for label in citation["page_labels"].values()
                    if label and any(char not in "\t\r\n" and not unicodedata.category(char).startswith("Z")
                                     for char in label)
                )
        prompts.validate_visible_output(visible, settings)
        # Hydrated metadata can repeat for every citation. Scan the full aggregate without the input cap.
        prompts.validate_visible_output(citation_metadata, settings, bound_combined=False)
        # Raw gap strings could contain uncited assertions. Publish only application
        # notices; every model-authored answer claim must pass citation checks.
        notices = {"answered": None, "needs_context": None,
                   "partial": "Some requested information is not supported by the supplied evidence.",
                   "insufficient_evidence": "I answer AI security questions using the available sources. These sources do not provide enough evidence for this request. Try asking about a security risk, framework or control."}
        return {"status": response.status, "claims": claims, "notice": notices[response.status],
                "clarifications": response.clarifications}
    except GenerationError:
        raise
    except Exception:
        _observe_answer_failure(reason)
        raise GenerationError("invalid_answer") from None


async def answer_question(
    store, question: str, settings: GroqSettings, records: dict, pages: dict, *,
    authorized_sources: frozenset[tuple[str, str, str]] = prompts.AUTHORIZED_GROQ_SOURCES,
    mock_transport: httpx.MockTransport | None = None,
    live_session=None,
    history: list | None = None,
    interactive: bool = False,
) -> dict:
    """Retrieve from the supplied backend, call the gated provider once, verify output.

    interactive is trusted startup code: enable passage packing and per-request sizing;
    the default preserves historical evaluator accounting, never an HTTP override.
    records/pages are trusted local references from load_references (or synthetic
    test/demo data), never model output. Default real-source approval remains empty.
    """
    try:
        with development_stage("preparation"):
            prepared = prompts.prepare_request(store, question, settings, authorized_sources=authorized_sources,
                                              history=history)
        with development_stage("evidence_validation"):
            validate_evidence(prepared["citations"], records, pages, interactive=interactive)
        if interactive:
            with development_stage("packing") as stage:
                prepared = prompts.select_passages(prepared, settings)
                if stage is not None:
                    stage["passage_count"] = len(prepared["manifest"])
        _observe("stage", "generation_failed")
        response = await provider.generate_structured(prepared["messages"], settings,
                                                      mock_transport=mock_transport,
                                                      live_session=live_session, interactive=interactive)
        _observe("stage", "verification_failed")
        with development_stage("verification"):
            verified = verify_response(response, prepared["citations"], records, pages, settings,
                                       allowed_passages=prepared.get("manifest"))
        if interactive:
            verified["evidence_limited"] = prepared["evidence_limited"]
        verified["generation"] = response.metrics
        _observe("stage", "verified")
        return verified
    except GenerationError:
        raise
    except EmbeddingError as error:
        raise GenerationError(str(error)) from None
    except Exception:
        raise GenerationError("rag_failed") from None
