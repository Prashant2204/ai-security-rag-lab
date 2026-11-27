"""Source-bound embedding views; canonical chunks and citation offsets stay unchanged."""

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re

from app.ingestion.chunking import canonical, prefix_for
from app.ingestion.models import ChunkRecord, PageRecord
from .assets import EmbeddingError

POLICY_PATH = Path(__file__).with_name("toc-policy.json")
# Match complete TOC entry lines, not ellipses, identifiers, URLs or dotted addresses.
LEADER_PATTERN = r"(?m)^[^\n]*[^\s.][ \t]+(?P<dots>\.{8,})[ \t]+\d+[ \t]*$"
LEADER = re.compile(LEADER_PATTERN)


def load_policy() -> dict:
    return json.loads(POLICY_PATH.read_bytes())


def policy_configuration() -> dict:
    return {"scope": load_policy(), "line_pattern": LEADER_PATTERN, "replacement": " "}


@dataclass(frozen=True)
class ChunkInput:
    text: str
    original_text_sha256: str
    embedding_text_sha256: str
    # Offsets refer to original PageRecord.text and original ChunkRecord.text.
    replacements: tuple[tuple[int, int, int, int, int], ...]


def text_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def prepare_chunk_input(chunk: ChunkRecord, pages: list[PageRecord]) -> ChunkInput:
    """Replace only leaders verified against the pinned normalized TOC source pages."""
    policy = load_policy()
    text = chunk.text
    edits = []
    source = chunk.source
    in_scope = (source.source_id == policy["source_id"] and source.version == policy["source_version"]
                and source.sha256 == policy["document_sha256"]
                and chunk.extraction_sha256 == policy["extraction_sha256"])
    if in_scope:
        try:
            # Validate identities before using source offsets to authorize a transformation.
            identity = hashlib.sha256(canonical(chunk.model_dump(mode="json", exclude={"chunk_id"}))).hexdigest()
            prefix = prefix_for(tuple(chunk.headings), chunk.control_ids)
            if identity != chunk.chunk_id or text != prefix + chunk.body:
                raise ValueError()
            page_map = {p.pdf_page_number: p for p in pages}
            if len(page_map) != len(pages):
                raise ValueError()
            verified = {}
            for span in chunk.source_spans:
                spec = policy["pages"].get(str(span.pdf_page_number))
                if spec is None:
                    continue
                page = page_map[span.pdf_page_number]
                if (page.source_id != source.source_id or page.version != source.version
                        or page.document_sha256 != source.sha256
                        or text_hash(page.text) != spec["text_sha256"]
                        or not 0 <= spec["start"] < spec["end"] <= len(page.text)
                        or not 0 <= span.start < span.end <= len(page.text)
                        or chunk.body[span.body_start:span.body_end] != page.text[span.start:span.end]):
                    raise ValueError()
                # Verify the complete original line as well as the dots themselves.
                verified[page.pdf_page_number] = {
                    match.span("dots") for match in LEADER.finditer(page.text)
                    if spec["start"] <= match.start() < match.end() <= spec["end"]}
            for match in LEADER.finditer(chunk.body):
                start, end = match.span("dots")
                covering = [s for s in chunk.source_spans
                            if s.body_start <= start < end <= s.body_end]
                if len(covering) != 1:
                    raise ValueError()
                span = covering[0]
                left = span.start + start - span.body_start
                right = span.start + end - span.body_start
                if (left, right) in verified.get(span.pdf_page_number, set()):
                    edits.append((len(prefix) + start, len(prefix) + end,
                                  span.pdf_page_number, left, right))
            for start, end, *_ in reversed(edits):
                text = text[:start] + " " + text[end:]
        except Exception:
            raise EmbeddingError("invalid_toc_provenance") from None
    return ChunkInput(text, text_hash(chunk.text), text_hash(text), tuple(edits))
