"""Synthetic extraction snapshots only; no downloaded document content."""

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

from app.ingestion import chunking, pdf
from app.ingestion.models import ChunkConfig, ExtractionError
from pydantic import ValidationError
from support import fixture_snapshot


def build(tmp_path, texts, source_id="owasp-llm-top10", config=None):
    source, run = fixture_snapshot(tmp_path, texts, source_id)
    metadata, pages = chunking.load_snapshot(source, tmp_path)
    chunks, report = chunking.make_chunks(source, metadata, pages, config or ChunkConfig())
    return source, run, metadata, pages, chunks, report


def selected(version: Path):
    return version / "runs" / json.loads((version / "current.json").read_text())["run_id"]


def test_cross_page_spans_round_trip_and_heading_context(tmp_path):
    _, _, _, pages, chunks, report = build(tmp_path, [
        "LLM01:2025 Synthetic Risk\nDescription\nAn explanation continuing onto",
        "the following page.\nExample Attack Scenarios\nA synthetic scenario.",
    ])
    chunk = next(c for c in chunks if len(c.pdf_pages) == 2)
    assert chunk.risk_id == "LLM01"
    assert "Synthetic Risk" in chunk.headings[0].text
    assert chunk.page_labels == {1: "0", 2: "1"}
    for span in chunk.source_spans:
        assert chunk.body[span.body_start:span.body_end] == pages[span.pdf_page_number - 1].text[span.start:span.end]
    assert report["coverage"]["uncovered_characters"] == 0
    assert report["coverage"]["covered_characters"] == sum(len(p.text) for p in pages)


def test_aisvs_controls_levels_and_cross_page_continuation(tmp_path):
    _, _, _, _, chunks, report = build(tmp_path, [
        "C1 Synthetic Chapter\nControl Objective\nProtect inputs.\nC1.2 Synthetic Controls\n"
        "Control introduction.\n# Description Level\n1.2.1 Verify that this requirement",
        "continues here.\n2\n1.2.2 Verify another requirement.\n3\nReferences\nA section reference.",
    ], "owasp-aisvs")
    controls = [c for c in chunks if c.control_ids]
    assert len(controls) == 1
    assert controls[0].control_ids == ["1.2.1", "1.2.2"]
    assert controls[0].pdf_pages == [1, 2]
    assert "continues here.\n2" in controls[0].body
    assert "requirement.\n3" in controls[0].body
    assert "C1.2 Synthetic Controls" in controls[0].text
    assert all(not c.control_ids for c in chunks if "A section reference." in c.body)
    assert report["coverage"]["uncovered_characters"] == 0


def test_oversized_control_repeats_id_and_stays_within_budget(tmp_path):
    _, _, _, _, chunks, report = build(tmp_path, [
        "C1 Synthetic Chapter\nControl Objective\nObjective.\nC1.2 Synthetic Controls\n"
        "1.2.1 Verify " + "the boundary. " * 350 + "\n3\n1.2.2 Verify a separate control.\n1",
    ], "owasp-aisvs")
    oversized = [c for c in chunks if c.control_ids == ["1.2.1"]]
    assert len(oversized) > 2
    assert all("Controls: 1.2.1" in c.text for c in oversized)
    assert all(len(c.text) <= 1600 for c in chunks)
    assert all(not ("1.2.1" in c.control_ids and "1.2.2" in c.control_ids) for c in chunks)
    assert report["coverage"]["overlap_characters"] > 0


@pytest.mark.parametrize("columns", ["GAI Risks", "Risks"])
def test_nist_rows_require_matching_table_and_keep_recommendations_intact(tmp_path, columns):
    text = ("GV-1.1-002 corresponds to an illustrative action, not a table row.\n"
            "GOVERN 1.1: Apply controls only to approved deployments.\n"
            f"Action ID Suggested Action {columns}\n"
            "GV-1.1-001 Verify approval before release.\nInformation Security\n"
            "GV-1.1-003 Retain the exception when the system is offline.\nData Privacy\n"
            "AI Actor Tasks: Governance\nGV-1.1-004 is a later reference.\n")
    *_, chunks, report = build(tmp_path, [text], "nist-genai-profile", ChunkConfig(max_characters=400))
    assert {control for c in chunks for control in c.control_ids} == {"GV-1.1-001", "GV-1.1-003"}
    for identifier, recommendation in [("GV-1.1-001", "Verify approval before release."),
                                       ("GV-1.1-003", "Retain the exception when the system is offline.")]:
        assert any(identifier in c.control_ids and recommendation in c.body for c in chunks)
    assert all(not c.control_ids for c in chunks if "later reference" in c.body)
    assert report["coverage"]["uncovered_characters"] == 0


def test_nist_long_row_repeats_identifier_and_provenanced_scope_across_pages(tmp_path):
    *_, pages, chunks, report = build(tmp_path, [
        "MEASURE 2.7: Evaluate controls before deployment\nunder the approved threat model.\n"
        "Action ID Suggested Action GAI Risks\nMS-2.7-001\n"
        + "Verify a synthetic control. " * 24,
        "Keep the exception for offline systems.\nInformation Security\n"
        "AI Actor Tasks: TEVV\nFinal notes.",
    ], "nist-genai-profile", ChunkConfig(max_characters=400))
    fragments = [c for c in chunks if c.control_ids == ["MS-2.7-001"]]
    assert len(fragments) > 2
    assert all("Controls: MS-2.7-001" in c.text and "approved threat model" in c.text for c in fragments)
    assert any("Keep the exception for offline systems." in c.body for c in fragments)
    assert all(len(c.text) <= 400 for c in chunks)
    assert all(not c.control_ids for c in chunks if "Final notes." in c.body)
    assert chunking.check_coverage(pages, chunks, report["excluded_spans"])["uncovered_characters"] == 0


@pytest.mark.parametrize("source_id", ["owasp-llm-top10", "owasp-aisvs", "owasp-agentic-top10", "ncsc-secure-ai"])
def test_nist_table_recognition_does_not_change_other_sources(tmp_path, source_id):
    *_, chunks, _ = build(tmp_path, [
        "MEASURE 2.7: A synthetic table.\nAction ID Suggested Action GAI Risks\n"
        "MS-2.7-001 A synthetic action.\nAI Actor Tasks: TEVV"], source_id)
    assert all(not c.control_ids and not c.headings for c in chunks)


def test_only_source_specific_edge_boilerplate_is_removed(tmp_path):
    lines = ["OWASP Top 10 for LLM Applications v2.0", "7genai.owasp.org", "Keep this line.",
             "Another line.", "genai.owasp.org", "A middle line.", "More body.",
             "genai.owasp.org/private", "Last body line.", "genai.owasp.org"]
    _, _, _, pages, chunks, report = build(tmp_path, ["\n".join(lines)])
    assert len(report["excluded_spans"]) == 3
    body = "".join(c.body for c in chunks)
    assert "\ngenai.owasp.org\n" in body
    assert "genai.owasp.org/private" in body
    covered = report["coverage"]
    assert covered["covered_characters"] + covered["excluded_characters"] == len(pages[0].text)
    assert {s["reason"] for s in report["excluded_spans"]} == {"publisher_url", "llm_running_title"}


@pytest.mark.parametrize("source_id,text", [
    ("owasp-agentic-top10", "Page 4\n\ngenai.owasp.org\n\nKeep this."),
    ("owasp-aisvs", "Keep this.\nOWASP AISVS 1.01 Artificial Intelligence Security Verification Standard 9"),
])
def test_other_document_footer_rules(tmp_path, source_id, text):
    *_, chunks, report = build(tmp_path, [text], source_id)
    assert report["excluded_spans"]
    assert "Keep this." in chunks[0].body


def test_wrapped_agentic_heading_and_toc_not_mistaken_for_body(tmp_path):
    *_, chunks, report = build(tmp_path, [
        "Table of Content\nASI01: Synthetic Risk 9\nDescription 9\n",
        "ASI01: Synthetic\nRisk\n\nDescription\nActual body.\n",
        "Project Supporters\nSynthetic supporters.",
    ], "owasp-agentic-top10")
    assert chunks[0].risk_id is None
    assert any(c.risk_id == "ASI01" and c.headings[0].text == "ASI01: Synthetic Risk" for c in chunks)
    assert all(c.risk_id is None for c in chunks if "Synthetic supporters." in c.body)
    assert report["coverage"]["uncovered_characters"] == 0


def test_appendix_controls_inventory_and_reference_headings(tmp_path):
    *_, chunks, report = build(tmp_path, [
        "Table of Contents\nAppendix C: Synthetic Coding Controls ........ 12\nAC.1 Synthetic Workflow ...... 12\n",
        "Appendix B: Synthetic Inventory\nAD.1 Synthetic Inventory Heading\nInventory body.\n",
        "Appendix C: Synthetic Coding Controls\nAC.1 Synthetic Workflow\n"
        "AC.1.1 Verify a synthetic workflow.\n1\nAC.1.2 Verify another workflow.\n2\n"
        "Mappings & References:\nAC.1.1: A reference to the control, not another requirement.",
    ], "owasp-aisvs")
    assert chunks[0].headings == []
    assert any("AD.1 Synthetic Inventory Heading" in h.text for c in chunks for h in c.headings)
    controls = [c for c in chunks if c.control_ids]
    assert len(controls) == 1 and controls[0].control_ids == ["AC.1.1", "AC.1.2"]
    assert all(not c.control_ids for c in chunks if "A reference to the control" in c.body)
    assert report["control_count"] == 2 and report["unassigned_control_ids"] == []


def test_reference_links_reset_scenario_subheading(tmp_path):
    *_, chunks, _ = build(tmp_path, [
        "LLM01:2025 Synthetic Risk\nDescription\nBody.\nExample Attack Scenarios\nScenario.\n"
        "Reference Links\nA source reference."])
    chunk = next(c for c in chunks if "A source reference" in c.body)
    assert chunk.headings[-1].text == "Reference Links"


def test_llm03_sample_attack_transition_across_pages_17_to_19(tmp_path):
    # Synthetic prose reproduces the observed edition's headings/page transitions;
    # no original document paragraphs are committed as fixtures.
    texts = ["Synthetic front matter."] * 14 + [
        "LLM03:2025 Supply Chain\nDescription\nSynthetic supply-chain introduction.",
        "Prevention and Mitigation Strategies\n" + "Synthetic mitigation guidance. " * 75,
        "Final synthetic mitigation.\nSample Attack Scenarios\n"
        "Scenario #1: Vulnerable Python Library\nA synthetic attack starts here and",
        "continues on the next page.\nScenario #2: Synthetic Model Attack\n" + "Synthetic attack detail. " * 100,
        "Scenario #3: Synthetic Deployment Attack\nA final synthetic attack.\nReference Links\nA reference.",
    ]
    *_, chunks, report = build(tmp_path, texts)
    mitigations = [c for c in chunks if c.risk_id == "LLM03"
                   and c.headings[-1].text == "Prevention and Mitigation Strategies"]
    scenarios = [c for c in chunks if c.risk_id == "LLM03"
                 and c.headings[-1].text == "Sample Attack Scenarios"]
    assert mitigations and len(scenarios) > 1
    assert all("Scenario #" not in c.body and "Sample Attack Scenarios" not in c.body for c in mitigations)
    assert any(c.pdf_pages == [17, 18] for c in scenarios)
    assert any(19 in c.pdf_pages for c in scenarios)
    assert all("Prevention and Mitigation Strategies" not in c.text for c in scenarios)
    assert next(c for c in chunks if "A reference." in c.body).headings[-1].text == "Reference Links"
    assert all(len(c.text) <= 1600 for c in chunks)
    assert report["coverage"]["uncovered_characters"] == 0


def test_fifo_pointer_is_rejected_by_cli_without_blocking(tmp_path):
    source, run = fixture_snapshot(tmp_path / "data/processed", ["Synthetic body."])
    pointer = run.parent.parent / "current.json"
    pointer.unlink()
    os.mkfifo(pointer)
    # A child timeout makes this regression fail safely if blocking reads return.
    code = """
import sys
from pathlib import Path
from app.ingestion import chunking
from app.ingestion.models import Source
project = Path(sys.argv[1])
source = Source.model_validate_json(sys.stdin.read())
chunking.PROJECT_ROOT = project
chunking.load_sources = lambda _: [source]
sys.argv = ["chunking"]
raise SystemExit(chunking.main())
"""
    result = subprocess.run([sys.executable, "-c", code, str(tmp_path)],
                            input=source.model_dump_json(), capture_output=True, text=True, timeout=5)
    assert result.returncode == 1 and result.stderr == ""
    assert json.loads(result.stdout) == {
        "source_id": source.source_id, "status": "failed", "error": "invalid_extraction_snapshot",
        "publication": {"committed": False},
    }
    assert not (run.parent.parent / "chunking").exists()


def test_deterministic_ids_and_repeated_text_positions(tmp_path):
    source, run, metadata, pages, chunks, _ = build(tmp_path, ["Repeated paragraph." * 200] * 2)
    again, _ = chunking.make_chunks(source, metadata, pages, ChunkConfig())
    assert [c.chunk_id for c in chunks] == [c.chunk_id for c in again]


    assert len({c.chunk_id for c in chunks}) == len(chunks)
    changed, _ = chunking.make_chunks(source, metadata, pages, ChunkConfig(max_characters=1500))
    assert not {c.chunk_id for c in chunks} & {c.chunk_id for c in changed}
    version = run.parent.parent
    other = run.with_name("2" * 32)
    run.rename(other)
    (version / "current.json").write_text(json.dumps({"run_id": other.name}))
    metadata2, pages2 = chunking.load_snapshot(source, tmp_path)
    again, _ = chunking.make_chunks(source, metadata2, pages2, ChunkConfig())
    assert [c.chunk_id for c in chunks] == [c.chunk_id for c in again]


def test_chunk_id_recomputes_from_stored_json_with_multidigit_page_keys(tmp_path):
    *_, chunks, _ = build(tmp_path, ["Synthetic page." for _ in range(12)])
    chunk = next(c for c in chunks if 9 in c.pdf_pages and 10 in c.pdf_pages)
    stored = json.loads(chunk.model_dump_json())
    chunk_id = stored.pop("chunk_id")
    assert hashlib.sha256(chunking.canonical(stored)).hexdigest() == chunk_id


def test_empty_pages_and_source_warning_propagation(tmp_path):
    source, run = fixture_snapshot(tmp_path, ["Some body.", "", "More body."])
    metadata = json.loads((run / "document.json").read_text())
    metadata["extraction"]["warnings"] = {"missing_font_support": 1}
    (run / "document.json").write_text(json.dumps(metadata))
    metadata, pages = chunking.load_snapshot(source, tmp_path)
    chunks, report = chunking.make_chunks(source, metadata, pages, ChunkConfig())
    assert report["empty_pages"] == [2]
    assert all(2 not in c.pdf_pages for c in chunks)
    assert chunks[0].source_warnings == {"missing_font_support": 1}


@pytest.mark.parametrize("mutation", [
    "hash", "source", "order", "normalization", "status", "missing", "extra", "warnings",
    "empty_summary", "quality", "limits", "metadata_list", "pointer_list", "pointer_traversal",
    "blank_line", "malformed_json", "page_symlink",
])
def test_invalid_snapshot_is_sanitized(tmp_path, mutation):
    source, run = fixture_snapshot(tmp_path, ["Synthetic secret sentinel.", "Second page."])
    metadata = json.loads((run / "document.json").read_text())
    pages = [json.loads(x) for x in (run / "pages.jsonl").read_text().splitlines()]
    if mutation == "hash": metadata["extraction"]["pages_sha256"] = "0" * 64
    elif mutation == "source": metadata["source"]["sha256"] = "b" * 64
    elif mutation == "order": pages[0]["pdf_page_number"] = 2
    elif mutation == "normalization": pages[0]["text"] = "tampered"
    elif mutation == "status": pages[0]["status"] = "no_text"
    elif mutation == "missing": pages.pop()
    elif mutation == "extra": pages.append(pages[-1])
    elif mutation == "warnings": pages[0]["warnings"] = {"Synthetic secret sentinel": 1}
    elif mutation == "empty_summary": metadata["extraction"]["empty_pages"] = [1]
    elif mutation == "quality": metadata["extraction"]["quality_review_required"] = True
    elif mutation == "limits": metadata["extraction"]["limits"]["pages"] = 1
    (run / "pages.jsonl").write_text("".join(json.dumps(p) + "\n" for p in pages))
    if mutation != "hash":
        metadata["extraction"]["pages_sha256"] = hashlib.sha256((run / "pages.jsonl").read_bytes()).hexdigest()
    (run / "document.json").write_text(json.dumps(metadata))
    if mutation == "metadata_list": (run / "document.json").write_text("[]")
    elif mutation == "pointer_list": (run.parent.parent / "current.json").write_text("[]")
    elif mutation == "pointer_traversal": (run.parent.parent / "current.json").write_text('{"run_id":"../sentinel"}')
    elif mutation == "blank_line":
        data = (run / "pages.jsonl").read_bytes() + b"\n"
        (run / "pages.jsonl").write_bytes(data)
        metadata["extraction"]["pages_sha256"] = hashlib.sha256(data).hexdigest()
        (run / "document.json").write_text(json.dumps(metadata))
    elif mutation == "malformed_json": (run / "document.json").write_text('{"sentinel":')
    elif mutation == "page_symlink":
        target = run / "other.jsonl"
        (run / "pages.jsonl").rename(target)
        (run / "pages.jsonl").symlink_to(target.name)
    with pytest.raises(ExtractionError) as error:
        chunking.load_snapshot(source, tmp_path)
    assert str(error.value) == "invalid_extraction_snapshot"


def test_coverage_and_provenance_corruption_fail_closed(tmp_path):
    _, _, _, pages, chunks, report = build(tmp_path, ["Keep every source character."])
    chunks[0].body = "X" + chunks[0].body[1:]
    with pytest.raises(ExtractionError, match="chunk_provenance_mismatch"):
        chunking.check_coverage(pages, chunks, report["excluded_spans"])
    with pytest.raises(ExtractionError, match="chunk_coverage_mismatch"):
        chunking.check_coverage(pages, [], [])


def test_size_fallback_and_overlap_progress(tmp_path):
    *_, chunks, report = build(tmp_path, ["x" * 5000], config=ChunkConfig(max_characters=256))
    assert all(0 < len(c.text) <= 256 for c in chunks)
    assert report["coverage"]["covered_characters"] == 5000
    assert report["coverage"]["overlap_characters"] > 0
    assert report["character_fallback_splits"] > 0


def test_zero_overlap_and_all_boilerplate_page_keep_coverage(tmp_path):
    *_, chunks, report = build(tmp_path, ["genai.owasp.org", "A paragraph. " * 300],
                               config=ChunkConfig(overlap_characters=0))
    assert all(1 not in c.pdf_pages for c in chunks)
    assert report["coverage"]["overlap_characters"] == 0
    assert report["coverage"]["uncovered_characters"] == 0


def test_heading_provenance_is_checked_separately_from_body(tmp_path):
    _, _, _, pages, chunks, report = build(tmp_path, ["LLM01:2025 Synthetic Risk\nDescription\nBody."])
    context = chunks[0].headings[0]
    chunks[0].headings[0] = context.model_copy(update={"text": "Invented heading"})
    # Keep rendered text internally consistent to exercise the source-span check.
    chunks[0].text = chunking.prefix_for(tuple(chunks[0].headings), []) + chunks[0].body
    with pytest.raises(ExtractionError, match="chunk_provenance_mismatch"):
        chunking.check_coverage(pages, chunks, report["excluded_spans"])


def test_span_models_reject_reversed_and_unequal_ranges():
    from app.ingestion.models import ChunkSpan, PageSpan
    with pytest.raises(ValidationError):
        PageSpan(pdf_page_number=1, start=5, end=4)
    with pytest.raises(ValidationError):
        ChunkSpan(pdf_page_number=1, start=0, end=5, body_start=0, body_end=4)


def test_snapshot_pointer_is_only_resolved_once(tmp_path, monkeypatch):
    source, run = fixture_snapshot(tmp_path, ["Original generation."])
    original = chunking.read_bounded
    version = run.parent.parent
    def change_pointer(path, limit):
        if path.name == "document.json":
            (version / "current.json").write_text('{"run_id":"22222222222222222222222222222222"}')
        return original(path, limit)
    monkeypatch.setattr(chunking, "read_bounded", change_pointer)
    _, pages = chunking.load_snapshot(source, tmp_path)
    assert pages[0].text == "Original generation."


def test_chunk_count_and_snapshot_byte_limits(tmp_path, monkeypatch):
    source, _ = fixture_snapshot(tmp_path, ["A paragraph. " * 300])
    monkeypatch.setattr(chunking, "CHUNK_LIMIT", 1)
    with pytest.raises(ExtractionError, match="chunk_count_limit"):
        chunking.chunk_document(source, tmp_path)
    monkeypatch.setattr(chunking, "INPUT_LIMIT", 10)
    with pytest.raises(ExtractionError, match="invalid_extraction_snapshot"):
        chunking.load_snapshot(source, tmp_path)


def test_heading_and_output_budgets_fail_without_publication(tmp_path, monkeypatch):
    source, _ = fixture_snapshot(tmp_path, ["LLM01:2025 " + "x" * 1500 + "\nDescription\nBody."])
    with pytest.raises(ExtractionError, match="heading_context_limit"):
        chunking.chunk_document(source, tmp_path)
    source, _ = fixture_snapshot(tmp_path / "other", ["Normal body."])
    monkeypatch.setattr(chunking, "OUTPUT_LIMIT", 10)
    with pytest.raises(ExtractionError, match="chunk_output_limit"):
        chunking.chunk_document(source, tmp_path / "other")
    directory = tmp_path / "other" / source.source_id / source.version / "chunking"
    assert not (directory / "current.json").exists()
    assert not list((directory / "runs").glob(".pending-*"))


def test_atomic_pairs_deterministic_output_and_extraction_unchanged(tmp_path):
    source, extraction = fixture_snapshot(tmp_path, ["A synthetic body. " * 200])
    before = {p.name: p.read_bytes() for p in extraction.iterdir()}
    first = chunking.chunk_document(source, tmp_path)
    directory = extraction.parent.parent / "chunking"
    old = selected(directory)
    second = chunking.chunk_document(source, tmp_path)
    new = selected(directory)
    assert old != new and first["status"] == second["status"] == "complete"
    for name in ("chunks.jsonl", "chunking.json"):
        assert (old / name).read_bytes() == (new / name).read_bytes()
    report = json.loads((new / "chunking.json").read_text())
    assert report["chunks_sha256"] == hashlib.sha256((new / "chunks.jsonl").read_bytes()).hexdigest()
    assert before == {p.name: p.read_bytes() for p in extraction.iterdir()}


def test_pre_commit_failure_preserves_old_chunk_pair(tmp_path, monkeypatch):
    source, extraction = fixture_snapshot(tmp_path, ["A synthetic body."])
    chunking.chunk_document(source, tmp_path)
    directory = extraction.parent.parent / "chunking"
    before = (directory / "current.json").read_bytes()
    def fail(*args):
        raise OSError("synthetic publication failure")
    monkeypatch.setattr(pdf.os, "replace", fail)
    with pytest.raises(OSError):
        chunking.chunk_document(source, tmp_path)
    assert (directory / "current.json").read_bytes() == before
    assert (selected(directory) / "chunks.jsonl").is_file()
    assert (selected(directory) / "chunking.json").is_file()


def test_post_commit_sync_uncertainty_is_not_reported_unpublished(tmp_path, monkeypatch):
    source, extraction = fixture_snapshot(tmp_path, ["A synthetic body."])
    directory = extraction.parent.parent / "chunking"
    original = pdf.sync_directory
    def fail_final(path):
        if path == directory:
            raise OSError("synthetic durability failure")
        original(path)
    monkeypatch.setattr(pdf, "sync_directory", fail_final)
    result = chunking.chunk_document(source, tmp_path)
    assert result["status"] == "published_durability_uncertain"
    assert result["publication"] == {"committed": True, "durability": "uncertain"}
    assert (selected(directory) / "chunks.jsonl").is_file()
    assert (selected(directory) / "chunking.json").is_file()


@pytest.mark.parametrize("statuses,exit_code", [(["complete"], 0),
    (["published_durability_uncertain"], 2), (["failed"], 1),
    (["published_durability_uncertain", "failed"], 1)])
def test_cli_exit_codes_and_sanitized_failures(tmp_path, monkeypatch, capsys, statuses, exit_code):
    source, _ = fixture_snapshot(tmp_path, ["Synthetic body."])
    monkeypatch.setattr(chunking, "load_sources", lambda _: [source] * len(statuses))
    values = iter(statuses)
    def run(*args):
        status = next(values)
        if status == "failed":
            raise ExtractionError("invalid_extraction_snapshot")
        return {"status": status}
    monkeypatch.setattr(chunking, "chunk_document", run)
    monkeypatch.setattr(sys, "argv", ["chunking"])
    assert chunking.main() == exit_code
    output = capsys.readouterr().out
    assert "Synthetic body" not in output and str(tmp_path) not in output


def test_unapproved_source_rejected_before_processing(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["chunking", "--source", "unapproved"])
    assert chunking.main() == 1
    assert json.loads(capsys.readouterr().out)["error"] == "source_not_approved"
