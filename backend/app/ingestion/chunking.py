"""Local, character-bounded OWASP chunking. Run: python -m app.ingestion.chunking."""

import argparse
from collections import Counter
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import re
import statistics
import tempfile

from .models import (
    ChunkConfig, ChunkRecord, ChunkSpan, ExtractionError, HeadingContext,
    Limits, PageRecord, PageSpan, Source,
)
from .pdf import checked_path, current_output, discard_stage, load_sources, normalize_text, publish, read_bounded

PROJECT_ROOT = Path(__file__).resolve().parents[3]
INPUT_LIMIT = 16 * 1024 * 1024
OUTPUT_LIMIT = 32 * 1024 * 1024
CHUNK_LIMIT = 10000
WARNING_CODES = {"repaired_object_reference", "missing_font_support", "pdf_parser_warning", "python_warning"}
SUBHEADINGS = {
    "Description", "Common Examples of Vulnerability", "Common Examples of the Vulnerability",
    "Example Attack Scenarios", "Sample Attack Scenarios", "Prevention and Mitigation Strategies",
    "Prevention and Mitigation Guidelines", "References", "References:", "Reference Links",
    "Mappings & References:", "Control Objective", "Objective",
    "Direct Prompt Injections", "Indirect Prompt Injections",
}
END_HEADINGS = {"Project Sponsors", "Project Supporters", "Supporters", "Acknowledgements", "Appendix"}


def canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def valid_warnings(value: object) -> bool:
    return (isinstance(value, dict) and set(value) <= WARNING_CODES
            and all(type(n) is int and 0 < n <= 1000000 for n in value.values()))


def load_snapshot(source: Source, processed_root: Path) -> tuple[dict, list[PageRecord]]:
    """Resolve once and validate both immutable extraction files against the manifest."""
    try:
        version = checked_path(processed_root, source.source_id + "/" + source.version)
        run = current_output(version)
        metadata_bytes = read_bounded(checked_path(run, "document.json"), 1024 * 1024)
        metadata = json.loads(metadata_bytes)
        if not isinstance(metadata, dict) or metadata.get("schema_version") != "1.0":
            raise ValueError()
        if Source.model_validate(metadata["source"], strict=True) != source:
            raise ValueError()
        extraction = metadata["extraction"]
        if (not isinstance(extraction, dict) or extraction["status"] != "complete"
                or type(extraction["page_count"]) is not int
                or extraction["page_count"] != source.page_count
                or not valid_warnings(extraction["warnings"])
                or type(extraction["quality_review_required"]) is not bool
                or not isinstance(extraction["empty_pages"], list)
                or any(type(n) is not int for n in extraction["empty_pages"])):
            raise ValueError()
        limits = Limits.model_validate(extraction["limits"], strict=True)
        content = read_bounded(checked_path(run, "pages.jsonl"), INPUT_LIMIT - len(metadata_bytes))
        if (hashlib.sha256(content).hexdigest() != extraction["pages_sha256"]
                or len(content) + len(metadata_bytes) > limits.output_bytes):
            raise ValueError()
        pages = []
        counts = Counter()
        # splitlines is bounded by the input byte cap; reject excess records immediately.
        for line in content.splitlines():
            if len(pages) >= source.page_count:
                raise ValueError()
            page = PageRecord.model_validate_json(line, strict=True)
            if (page.source_id != source.source_id or page.version != source.version
                    or page.document_sha256 != source.sha256
                    or page.pdf_page_number != len(pages) + 1
                    or len(page.original_text) > limits.page_characters
                    or page.text != normalize_text(page.original_text)
                    or page.status != ("ok" if page.text else "no_text")
                    or not valid_warnings(page.warnings)):
                raise ValueError()
            counts.update(page.warnings)
            pages.append(page)
        empty = [p.pdf_page_number for p in pages if not p.text]
        if (len(pages) != source.page_count or len(pages) > limits.pages or len(empty) == len(pages)
                or empty != extraction["empty_pages"]
                or extraction["quality_review_required"] != bool(empty or extraction["warnings"])
                or any(n > extraction["warnings"].get(k, 0) for k, n in counts.items())):
            raise ValueError()
        return metadata, pages
    except (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError, ExtractionError):
        raise ExtractionError("invalid_extraction_snapshot") from None


@dataclass(frozen=True)
class Piece:
    """One unchanged source range in the document-wide chunking view."""

    start: int
    end: int
    page: int
    page_start: int


def boilerplate_rule(source_id: str, line: str, edge: bool) -> str | None:
    """Exact, source-specific patterns only at page edges. No learned text deletion."""
    if not edge:
        return None
    if source_id in {"owasp-llm-top10", "owasp-agentic-top10"}:
        if re.fullmatch(r"(?:\d+)?genai\.owasp\.org", line):
            return "publisher_url"
    if source_id == "owasp-llm-top10" and line == "OWASP Top 10 for LLM Applications v2.0":
        return "llm_running_title"
    if source_id == "owasp-agentic-top10" and re.fullmatch(r"Page \d+", line):
        return "agentic_page_number"
    if source_id == "owasp-aisvs" and re.fullmatch(
        r"OWASP AISVS 1\.01 Artificial Intelligence Security Verification Standard \d+", line
    ):
        return "aisvs_running_footer"
    return None


def document_view(source: Source, pages: list[PageRecord]) -> tuple[str, list[Piece], list[dict]]:
    parts, pieces, excluded = [], [], []
    position = 0
    for page in pages:
        lines = page.text.splitlines(keepends=True)
        nonempty = [i for i, line in enumerate(lines) if line.strip()]
        edges = set(nonempty[:2] + nonempty[-2:])
        offset = 0
        if page.text and parts:
            parts.append("\n")  # Synthetic page separator: deliberately has no PDF span.
            position += 1
        for index, line in enumerate(lines):
            rule = boilerplate_rule(source.source_id, line.rstrip("\n"), index in edges)
            if rule:
                excluded.append({"pdf_page_number": page.pdf_page_number,
                                 "start": offset, "end": offset + len(line), "reason": rule})
            else:
                parts.append(line)
                if (pieces and pieces[-1].page == page.pdf_page_number
                        and pieces[-1].end == position
                        and pieces[-1].page_start + pieces[-1].end - pieces[-1].start == offset):
                    previous = pieces.pop()
                    pieces.append(Piece(previous.start, position + len(line), previous.page, previous.page_start))
                else:
                    pieces.append(Piece(position, position + len(line), page.pdf_page_number, offset))
                position += len(line)
            offset += len(line)
    return "".join(parts), pieces, excluded


def source_spans(pieces: list[Piece], start: int, end: int) -> list[ChunkSpan]:
    spans = []
    for piece in pieces:
        left, right = max(start, piece.start), min(end, piece.end)
        if left >= right:
            continue
        span = ChunkSpan(pdf_page_number=piece.page, start=piece.page_start + left - piece.start,
                         end=piece.page_start + right - piece.start,
                         body_start=left - start, body_end=right - start)
        if (spans and spans[-1].pdf_page_number == span.pdf_page_number
                and spans[-1].end == span.start and spans[-1].body_end == span.body_start):
            previous = spans.pop()
            span = ChunkSpan(pdf_page_number=span.pdf_page_number, start=previous.start, end=span.end,
                             body_start=previous.body_start, body_end=span.body_end)
        spans.append(span)
    return spans


def heading(text: str, pieces: list[Piece], start: int, end: int) -> HeadingContext:
    return HeadingContext(text=" ".join(text[start:end].split()), source_spans=[
        PageSpan(pdf_page_number=s.pdf_page_number, start=s.start, end=s.end)
        for s in source_spans(pieces, start, end)
    ])


@dataclass(frozen=True)
class Unit:
    start: int
    end: int
    headings: tuple[HeadingContext, ...]
    risk_id: str | None
    control_id: str | None


def structural_units(source: Source, text: str, pieces: list[Piece]) -> list[Unit]:
    """Recognize body headings using structural cues; TOC entries remain ordinary text."""
    lines = []
    offset = 0
    for line in text.splitlines(keepends=True):
        if len(lines) >= 100000:
            raise ExtractionError("chunk_structure_limit")
        lines.append((offset, offset + len(line), line.strip()))
        offset += len(line)
    root = section = subsection = None
    risk_id = control_id = None
    section_id = None
    active_start, units = 0, []
    for i, (start, end, label) in enumerate(lines):
        following = [(a, b, c) for a, b, c in lines[i + 1:i + 8] if c][:3]
        risk = re.match(r"^(LLM\d{2})(?::(?:2025)? )|^(ASI\d{2}): ", label)
        chapter = re.match(r"^C(\d+) [A-Za-z]", label)
        sub = re.match(r"^(?:C(\d+\.\d+)|((?:AC|AD)\.\d+)) [A-Za-z]", label)
        control = re.match(r"^((?:\d+\.\d+\.\d+|AC\.\d+\.\d+))\s+", label)
        nist = source.source_id == "nist-genai-profile"
        table = re.match(r"^(GOVERN|MAP|MEASURE|MANAGE) (\d+\.\d+): ", label) if nist else None
        table_columns = next((a for a, _, c in lines[i + 1:i + 8]
                              if c in {"Action ID Suggested Action GAI Risks",
                                       "Action ID Suggested Action Risks"}), None) if table else None
        action = re.match(r"^((?:GV|MP|MS|MG)-\d+\.\d+-\d{3})(?:\s|$)", label) if nist else None
        changed = False
        new_root, new_section, new_subsection = root, section, subsection
        new_risk, new_control, new_section_id = risk_id, control_id, section_id
        # Risk headings must lead into Description, including wrapped title lines.
        correct_risk = risk and ((source.source_id == "owasp-llm-top10" and risk.group(1))
                                 or (source.source_id == "owasp-agentic-top10" and risk.group(2)))
        description = next(((a, b) for a, b, c in following if c == "Description"), None)
        if correct_risk and description:
            new_root = heading(text, pieces, start, description[0])
            new_section = new_subsection = None
            new_risk = risk.group(1) or risk.group(2)
            new_control = new_section_id = None
            changed = True
        elif (source.source_id == "owasp-aisvs" and chapter
              and any(c == "Control Objective" for _, _, c in following)):
            objective_start = next(a for a, _, c in following if c == "Control Objective")
            new_root = heading(text, pieces, start, objective_start)
            new_section = new_subsection = None
            new_risk = new_control = new_section_id = None
            changed = True
        elif source.source_id == "owasp-aisvs" and root and sub and "..." not in label:
            new_section = heading(text, pieces, start, end)
            new_subsection = None
            new_section_id = sub.group(1) or sub.group(2)
            new_control = None
            changed = True
        elif (source.source_id == "owasp-aisvs" and control and section_id
              and control.group(1).rsplit(".", 1)[0] == section_id):
            new_control = control.group(1)
            new_subsection = None
            changed = True
        elif table and table_columns is not None:
            new_root = heading(text, pieces, start, table_columns)
            new_section = new_subsection = None
            new_risk = new_control = None
            new_section_id = {"GOVERN": "GV", "MAP": "MP", "MEASURE": "MS",
                              "MANAGE": "MG"}[table.group(1)] + "-" + table.group(2)
            changed = True
        elif nist and action and section_id == action.group(1).rsplit("-", 1)[0]:
            new_control = action.group(1)
            changed = True
        elif nist and label.startswith(("AI Actor Tasks:", "AI Actors:")):
            new_root = new_section = new_subsection = None
            new_risk = new_control = new_section_id = None
            changed = True
        elif root and label in SUBHEADINGS:
            new_subsection = heading(text, pieces, start, end)
            new_control = None
            changed = True
        elif (label in END_HEADINGS or (label.startswith("Appendix ")
              and not re.search(r"\.{3}|\.\s+\.\s+\.|\s\d+\s*$", label))):
            heading_end = end
            if source.source_id == "owasp-agentic-top10" and label.startswith("Appendix "):
                # This edition separates wrapped appendix titles from prose with a blank line.
                for _, next_end, next_label in lines[i + 1:i + 5]:
                    if not next_label:
                        break
                    heading_end = next_end
            new_root = heading(text, pieces, start, heading_end)
            new_section = new_subsection = None
            new_risk = new_control = new_section_id = None
            changed = True
        if changed:
            current_headings = tuple(h for h in (root, section, subsection) if h)
            content = " ".join(text[active_start:start].split())
            heading_only = content in {" ".join(h.text for h in current_headings[j:])
                                       for j in range(len(current_headings))}
            if content and not heading_only:
                units.append(Unit(active_start, start, tuple(h for h in (root, section, subsection) if h),
                                  risk_id, control_id))
                active_start = start
            root, section, subsection = new_root, new_section, new_subsection
            risk_id, control_id, section_id = new_risk, new_control, new_section_id
    if active_start < len(text):
        units.append(Unit(active_start, len(text), tuple(h for h in (root, section, subsection) if h),
                          risk_id, control_id))
    return units


def prefix_for(headings: tuple[HeadingContext, ...], controls: list[str]) -> str:
    context = [h.text for h in headings]
    if controls:
        context.append("Controls: " + ", ".join(controls))
    return "\n".join(context) + "\n\n" if context else ""


def split_ranges(text: str, start: int, end: int, capacity: int, overlap: int):
    """Prefer paragraphs, lines, sentences, words, then a character fallback."""
    overlap = min(overlap, capacity // 2)
    while start < end:
        stop = min(end, start + capacity)
        if stop < end:
            lower = start + capacity // 2
            for separator in ("\n\n", "\n", ". ", "! ", "? ", " "):
                boundary = text.rfind(separator, lower, stop)
                if boundary >= 0:
                    stop = boundary + len(separator)
                    break
        yield start, stop
        if stop == end:
            break
        next_start = stop - overlap
        # Target up to overlap characters, starting at a word/line boundary when possible.
        boundary = re.search(r"\s", text[next_start:stop]) if overlap else None
        if boundary:
            next_start += boundary.end()
        start = max(start + 1, next_start)


def make_chunks(source: Source, metadata: dict, pages: list[PageRecord],
                config: ChunkConfig) -> tuple[list[ChunkRecord], dict]:
    text, pieces, excluded = document_view(source, pages)
    if not text.strip():
        raise ExtractionError("no_chunkable_text")
    units = structural_units(source, text, pieces)
    chunks, index, character_fallbacks = [], 0, 0
    while index < len(units):
        unit = units[index]
        controls = [unit.control_id] if unit.control_id else []
        end = unit.end
        index += 1
        # Pack whole adjacent controls/blocks only when their heading context agrees.
        while index < len(units):
            following = units[index]
            candidate = controls + ([following.control_id] if following.control_id else [])
            if (following.headings != unit.headings or following.risk_id != unit.risk_id
                    or len(prefix_for(unit.headings, candidate)) + following.end - unit.start > config.max_characters):
                break
            controls, end = candidate, following.end
            index += 1
        prefix = prefix_for(unit.headings, controls)
        capacity = config.max_characters - len(prefix)
        if capacity < 100:
            raise ExtractionError("heading_context_limit")
        for left, right in split_ranges(text, unit.start, end, capacity, config.overlap_characters):
            if right < end and not text[right - 1].isspace() and not text[right].isspace():
                character_fallbacks += 1
            if len(chunks) >= CHUNK_LIMIT:
                raise ExtractionError("chunk_count_limit")
            spans = source_spans(pieces, left, right)
            numbers = sorted({s.pdf_page_number for s in spans})
            record = ChunkRecord(
                chunk_id="0" * 64, source=source, extraction_sha256=metadata["extraction"]["pages_sha256"],
                config=config, text=prefix + text[left:right], body=text[left:right],
                headings=list(unit.headings), risk_id=unit.risk_id, control_ids=controls,
                source_spans=spans, pdf_pages=numbers,
                page_labels={n: pages[n - 1].page_label for n in numbers},
                page_warnings={n: pages[n - 1].warnings for n in numbers if pages[n - 1].warnings},
                source_warnings=metadata["extraction"]["warnings"],
            )
            record.chunk_id = hashlib.sha256(canonical(record.model_dump(mode="json", exclude={"chunk_id"}))).hexdigest()
            chunks.append(record)
    coverage = check_coverage(pages, chunks, excluded)
    sizes = sorted(len(c.text) for c in chunks)
    controls = {control for chunk in chunks for control in chunk.control_ids}
    raw_controls = (set(re.findall(r"(?m)^((?:\d+\.\d+\.\d+|AC\.\d+\.\d+))\s+", text))
                    if source.source_id == "owasp-aisvs" else set())
    summary = {"chunk_count": len(chunks), "characters": {
        "min": sizes[0], "median": statistics.median(sizes), "p95": sizes[(95 * len(sizes) - 1) // 100],
        "max": sizes[-1]}, "coverage": coverage, "excluded_spans": excluded,
        "empty_pages": metadata["extraction"]["empty_pages"],
        "cross_page_chunks": sum(len(c.pdf_pages) > 1 for c in chunks),
        "risk_count": len({c.risk_id for c in chunks if c.risk_id}),
        "control_count": len(controls), "unassigned_control_ids": sorted(raw_controls - controls),
        "character_fallback_splits": character_fallbacks,
        "source_warnings": metadata["extraction"]["warnings"],
        "quality_review_required": True,
        "limitations": ["heuristic_structure", "flattened_tables", "front_matter_retained",
                        "character_budgets_not_token_limits"]}
    return chunks, summary


def check_coverage(pages: list[PageRecord], chunks: list[ChunkRecord], excluded: list[dict]) -> dict:
    """Fail closed on any lost source character or any unsupported chunk-body character."""
    intervals = {p.pdf_page_number: [] for p in pages}
    total = 0
    for chunk in chunks:
        if (len(chunk.text) > chunk.config.max_characters
                or chunk.text != prefix_for(tuple(chunk.headings), chunk.control_ids) + chunk.body
                or chunk.pdf_pages != sorted({s.pdf_page_number for s in chunk.source_spans})):
            raise ExtractionError("chunk_provenance_mismatch")
        for context in chunk.headings:
            context_parts = []
            for span in context.source_spans:
                if not 1 <= span.pdf_page_number <= len(pages):
                    raise ExtractionError("chunk_provenance_mismatch")
                page = pages[span.pdf_page_number - 1]
                if not 0 <= span.start < span.end <= len(page.text):
                    raise ExtractionError("chunk_provenance_mismatch")
                context_parts.append(page.text[span.start:span.end])
            if context.text != " ".join(" ".join(context_parts).split()):
                raise ExtractionError("chunk_provenance_mismatch")
        cursor = 0
        for span in chunk.source_spans:
            if not 1 <= span.pdf_page_number <= len(pages):
                raise ExtractionError("chunk_provenance_mismatch")
            page = pages[span.pdf_page_number - 1]
            if (not 0 <= span.start < span.end <= len(page.text)
                    or not cursor <= span.body_start < span.body_end <= len(chunk.body)
                    or chunk.body[span.body_start:span.body_end] != page.text[span.start:span.end]
                    or chunk.body[cursor:span.body_start].strip("\n")):
                raise ExtractionError("chunk_provenance_mismatch")
            intervals[span.pdf_page_number].append((span.start, span.end))
            total += span.end - span.start
            cursor = span.body_end
        if chunk.body[cursor:].strip("\n"):
            raise ExtractionError("chunk_provenance_mismatch")
    covered = removed = 0
    for page in pages:
        merged = []
        for start, end in sorted(intervals[page.pdf_page_number]):
            if merged and start <= merged[-1][1]:
                merged[-1] = (merged[-1][0], max(end, merged[-1][1]))
            else:
                merged.append((start, end))
        covered += sum(end - start for start, end in merged)
        exclusions = [(s["start"], s["end"]) for s in excluded if s["pdf_page_number"] == page.pdf_page_number]
        removed += sum(end - start for start, end in exclusions)
        cursor = 0
        for start, end in sorted(merged + exclusions):
            if start != cursor or not start < end <= len(page.text):
                raise ExtractionError("chunk_coverage_mismatch")
            cursor = end
        if cursor != len(page.text):
            raise ExtractionError("chunk_coverage_mismatch")
    return {"input_characters": sum(len(p.text) for p in pages), "covered_characters": covered,
            "excluded_characters": removed, "uncovered_characters": 0,
            "overlap_characters": total - covered}


def chunk_document(source: Source, processed_root: Path, config: ChunkConfig | None = None) -> dict:
    config = config or ChunkConfig()
    metadata, pages = load_snapshot(source, processed_root)
    chunks, summary = make_chunks(source, metadata, pages, config)
    directory = checked_path(processed_root, source.source_id + "/" + source.version + "/chunking")
    runs = checked_path(directory, "runs")
    checked_path(directory, "current.json")
    runs.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=".pending-", dir=runs))
    try:
        digest, written = hashlib.sha256(), 0
        with (stage / "chunks.jsonl").open("xb") as output:
            for chunk in chunks:
                line = canonical(chunk.model_dump(mode="json")) + b"\n"
                if written + len(line) > OUTPUT_LIMIT:
                    raise ExtractionError("chunk_output_limit")
                output.write(line)
                digest.update(line)
                written += len(line)
            output.flush()
            os.fsync(output.fileno())
        report = {"schema_version": "1.0", "source": source.model_dump(),
                  "extraction_sha256": metadata["extraction"]["pages_sha256"],
                  "config": config.model_dump(), "chunks_sha256": digest.hexdigest(), **summary}
        data = canonical(report) + b"\n"
        if written + len(data) > OUTPUT_LIMIT:
            raise ExtractionError("chunk_output_limit")
        with (stage / "chunking.json").open("xb") as output:
            output.write(data)
            output.flush()
            os.fsync(output.fileno())
        publication = publish(stage, directory)
        return {"source_id": source.source_id, "version": source.version,
                "status": "complete" if publication.durability == "confirmed" else "published_durability_uncertain",
                "run_id": publication.run.name,
                "publication": {"committed": True, "durability": publication.durability},
                **{k: v for k, v in summary.items() if k != "excluded_spans"}}
    except BaseException:
        discard_stage(stage)
        raise


def main() -> int:
    parser = argparse.ArgumentParser(description="Chunk approved local extraction snapshots without network access.")
    parser.add_argument("--source", action="append", help="Approved source ID; repeat to select several.")
    args = parser.parse_args()
    try:
        sources = load_sources(PROJECT_ROOT / "data/sources.json")
        if args.source:
            if not set(args.source) <= {s.source_id for s in sources}:
                raise ExtractionError("source_not_approved")
            sources = [s for s in sources if s.source_id in args.source]
    except ExtractionError as error:
        print(json.dumps({"status": "failed", "error": error.code}))
        return 1
    failed = uncertain = False
    for source in sources:
        try:
            result = chunk_document(source, PROJECT_ROOT / "data/processed")
            uncertain |= result["status"] == "published_durability_uncertain"
        except (ExtractionError, OSError) as error:
            failed = True
            result = {"source_id": source.source_id, "status": "failed",
                      "error": error.code if isinstance(error, ExtractionError) else "filesystem_error",
                      "publication": {"committed": False}}
        print(json.dumps(result))
    return 1 if failed else (2 if uncertain else 0)


if __name__ == "__main__":
    raise SystemExit(main())
