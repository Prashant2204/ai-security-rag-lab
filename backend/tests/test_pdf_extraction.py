"""Synthetic, locally generated PDFs; no downloaded source content is committed."""

import hashlib
import json
import logging
import os
from pathlib import Path
import subprocess
import sys
import zlib

import pytest
from pydantic import ValidationError
from pypdf import PdfWriter
from pypdf.errors import LimitReachedError
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from app.ingestion.__main__ import extract_document, wait_for_worker
from app.ingestion.models import ExtractionError, Limits, Source
from app.ingestion.pdf import (
    checked_path, configure_parser, current_output, load_sources,
    normalize_text, publish, read_pdf_bytes, write_extraction,
)


def make_pdf(path: Path, texts=("First page", "Second page"), encrypted=False):
    writer = PdfWriter()
    for text in texts:
        page = writer.add_blank_page(width=300, height=400)
        if text:
            font = DictionaryObject({
                NameObject("/Type"): NameObject("/Font"),
                NameObject("/Subtype"): NameObject("/Type1"),
                NameObject("/BaseFont"): NameObject("/Helvetica"),
            })
            page[NameObject("/Resources")] = DictionaryObject({
                NameObject("/Font"): DictionaryObject({NameObject("/F1"): font}),
            })
            stream = DecodedStreamObject()
            stream.set_data(f"BT /F1 12 Tf 20 300 Td ({text}) Tj ET".encode("ascii"))
            page[NameObject("/Contents")] = writer._add_object(stream)
    if encrypted:
        writer.encrypt("synthetic-fixture-only")
    writer.write(path)
    return Source(
        source_id="test-source", version="1.0", title="Synthetic test document",
        canonical_url="https://example.org/source", language="en", publication_date=None,
        attribution_project="Test project", license={"spdx_id": "MIT"},
        redistribution="not_approved_by_project", input_relative_path=path.name,
        sha256=hashlib.sha256(path.read_bytes()).hexdigest(), page_count=len(texts),
    )


def run_inline(tmp_path, source, limits=None):
    stage = tmp_path / "stage"
    stage.mkdir()
    result = write_extraction(source, tmp_path, stage, limits or Limits())
    pages = [json.loads(line) for line in (stage / "pages.jsonl").read_text().splitlines()]
    document = json.loads((stage / "document.json").read_text())
    return result, pages, document


def test_page_order_metadata_originals_and_normalization(tmp_path):
    source = make_pdf(tmp_path / "source.pdf")
    before = (tmp_path / "source.pdf").read_bytes()
    result, pages, document = run_inline(tmp_path, source)
    assert [p["pdf_page_number"] for p in pages] == [1, 2]
    assert [p["text"] for p in pages] == ["First page", "Second page"]
    assert all(p["original_text"] and p["page_label"] is None for p in pages)
    assert document["source"]["sha256"] == source.sha256
    assert document["source"]["license"] == source.license
    assert document["source"]["redistribution"] == "not_approved_by_project"
    assert result["pages_sha256"] == hashlib.sha256((tmp_path / "stage/pages.jsonl").read_bytes()).hexdigest()
    assert (tmp_path / "source.pdf").read_bytes() == before


def test_normalization_preserves_structure_and_identifiers():
    assert normalize_text("  C1.2 e\u0301  \r\n\r\n\r\nKeep-\r\nthis\x00  \n") == "C1.2 é\n\nKeep-\nthis"


def test_empty_page_keeps_original_number(tmp_path):
    source = make_pdf(tmp_path / "source.pdf", ("First", "", "Third"))
    result, pages, _ = run_inline(tmp_path, source)
    assert result["empty_pages"] == [2]
    assert result["quality_review_required"] is True
    assert pages[1]["status"] == "no_text"
    assert pages[2]["pdf_page_number"] == 3


def test_all_empty_pages_fail(tmp_path):
    source = make_pdf(tmp_path / "source.pdf", ("",))
    with pytest.raises(ExtractionError, match="no_extractable_text"):
        run_inline(tmp_path, source)


@pytest.mark.parametrize("payload,code", [(b"not a PDF", "invalid_pdf_signature"),
                                         (b"%PDF-1.7\nbroken", "pdf_extraction_failed")])
def test_invalid_and_malformed_pdf(tmp_path, payload, code):
    source = make_pdf(tmp_path / "source.pdf")
    (tmp_path / "source.pdf").write_bytes(payload)
    source = source.model_copy(update={"sha256": hashlib.sha256(payload).hexdigest()})
    with pytest.raises(ExtractionError, match=code):
        run_inline(tmp_path, source)


def test_encrypted_pdf_is_not_decrypted(tmp_path):
    source = make_pdf(tmp_path / "source.pdf", encrypted=True)
    with pytest.raises(ExtractionError, match="encrypted_pdf"):
        run_inline(tmp_path, source)


def test_hash_mismatch(tmp_path):
    source = make_pdf(tmp_path / "source.pdf").model_copy(update={"sha256": "0" * 64})
    with pytest.raises(ExtractionError, match="hash_mismatch"):
        read_pdf_bytes(tmp_path, source, Limits())


def test_file_limit_precedes_parser(tmp_path, monkeypatch):
    source = make_pdf(tmp_path / "source.pdf")
    monkeypatch.setattr("pypdf.PdfReader", lambda *args, **kwargs: pytest.fail("Parser must not run"))
    with pytest.raises(ExtractionError, match="file_size_limit"):
        run_inline(tmp_path, source, Limits(file_bytes=10))


@pytest.mark.parametrize("value", ["../source.pdf", "/source.pdf", "source.txt"])
def test_unsafe_manifest_input_paths(value, tmp_path):
    data = make_pdf(tmp_path / "source.pdf").model_dump()
    with pytest.raises(ValidationError):
        Source.model_validate({**data, "input_relative_path": value})


def test_symlink_input_or_parent_is_rejected(tmp_path):
    source = make_pdf(tmp_path / "source.pdf")
    (tmp_path / "link.pdf").symlink_to(tmp_path / "source.pdf")
    with pytest.raises(ExtractionError, match="symlink_not_allowed"):
        read_pdf_bytes(tmp_path, source.model_copy(update={"input_relative_path": "link.pdf"}), Limits())
    (tmp_path / "link").symlink_to(tmp_path, target_is_directory=True)
    with pytest.raises(ExtractionError, match="symlink_not_allowed"):
        checked_path(tmp_path / "link", "source.pdf")


def test_non_regular_input_is_rejected_without_waiting(tmp_path):
    import os

    source = make_pdf(tmp_path / "source.pdf")
    os.mkfifo(tmp_path / "pipe.pdf")
    with pytest.raises(ExtractionError, match="not_a_regular_file"):
        read_pdf_bytes(tmp_path, source.model_copy(update={"input_relative_path": "pipe.pdf"}), Limits())


def test_declared_page_count_must_match(tmp_path):
    source = make_pdf(tmp_path / "source.pdf").model_copy(update={"page_count": 1})
    with pytest.raises(ExtractionError, match="page_count_mismatch"):
        run_inline(tmp_path, source)


def test_page_limit_applies_inside_parser(tmp_path):
    source = make_pdf(tmp_path / "source.pdf")
    with pytest.raises(ExtractionError, match="parser_resource_limit|page_limit"):
        run_inline(tmp_path, source, Limits(pages=1))


def test_decompression_limit_is_enforced_during_decoding():
    from pypdf.filters import FlateDecode

    bomb = zlib.compress(b"A" * 100_000)
    with configure_parser(Limits(stream_bytes=1024)):
        with pytest.raises(LimitReachedError):
            FlateDecode.decode(bomb)


def test_page_text_limit(tmp_path):
    source = make_pdf(tmp_path / "source.pdf")
    with pytest.raises(ExtractionError, match="page_text_limit"):
        run_inline(tmp_path, source, Limits(page_characters=3))


def test_output_budget_checked_before_write(tmp_path):
    source = make_pdf(tmp_path / "source.pdf")
    with pytest.raises(ExtractionError, match="output_limit"):
        run_inline(tmp_path, source, Limits(output_bytes=10))
    assert (tmp_path / "stage/pages.jsonl").stat().st_size == 0


def test_page_failure_reports_page_number_without_raw_error(tmp_path, monkeypatch):
    from pypdf._page import PageObject

    source = make_pdf(tmp_path / "source.pdf")
    original = PageObject.extract_text
    calls = 0

    def fail_second(self, *args, **kwargs):
        nonlocal calls
        calls += 1
        if calls == 2:
            raise ValueError("sensitive document detail")
        return original(self, *args, **kwargs)

    monkeypatch.setattr(PageObject, "extract_text", fail_second)
    with pytest.raises(ExtractionError) as error:
        run_inline(tmp_path, source)
    assert error.value.code == "pdf_extraction_failed" and error.value.page == 2
    assert "sensitive" not in str(error.value)
    assert not (tmp_path / "stage/document.json").exists()


def test_warnings_are_counted_without_raw_messages(tmp_path, monkeypatch):
    from pypdf._page import PageObject

    source = make_pdf(tmp_path / "source.pdf")
    original = PageObject.extract_text

    def noisy(self, *args, **kwargs):
        logging.getLogger("pypdf").warning("private document detail")
        return original(self, *args, **kwargs)

    monkeypatch.setattr(PageObject, "extract_text", noisy)
    result, pages, document = run_inline(tmp_path, source)
    assert result["warnings"] == {"pdf_parser_warning": 2}
    assert result["quality_review_required"] is True
    assert pages[0]["warnings"] == {"pdf_parser_warning": 1}
    assert "private document detail" not in json.dumps(document)


def make_stage(version: Path, marker: str):
    runs = version / "runs"
    runs.mkdir(parents=True, exist_ok=True)
    stage = runs / (".pending-" + marker)
    stage.mkdir()
    for name in ["document.json", "pages.jsonl"]:
        (stage / name).write_text(marker)
    return stage


def test_atomic_snapshot_old_reader_survives_new_publication(tmp_path):
    first = publish(make_stage(tmp_path, "first"), tmp_path)
    old_reader = current_output(tmp_path)
    second = publish(make_stage(tmp_path, "second"), tmp_path)
    assert first.durability == second.durability == "confirmed"
    assert current_output(tmp_path) == second.run
    assert old_reader == first.run
    assert [(old_reader / name).read_text() for name in ["document.json", "pages.jsonl"]] == ["first", "first"]


def test_failed_pointer_replacement_preserves_both_old_files(tmp_path, monkeypatch):
    first = publish(make_stage(tmp_path, "first"), tmp_path).run
    stage = make_stage(tmp_path, "second")

    def fail(*args):
        raise OSError("simulated pointer failure")

    monkeypatch.setattr("app.ingestion.pdf.os.replace", fail)
    with pytest.raises(OSError):
        publish(stage, tmp_path)
    assert current_output(tmp_path) == first
    assert [(first / name).read_text() for name in ["document.json", "pages.jsonl"]] == ["first", "first"]


@pytest.mark.parametrize("sync_target", ["run", "runs"])
def test_sync_failure_before_commit_preserves_old_pointer(tmp_path, monkeypatch, sync_target):
    from app.ingestion import pdf

    first = publish(make_stage(tmp_path, "first"), tmp_path).run
    pointer_before = (tmp_path / "current.json").read_bytes()
    real_sync = pdf.sync_directory

    def fail_before_commit(path):
        if (sync_target == "run" and path.parent == tmp_path / "runs") or (
            sync_target == "runs" and path == tmp_path / "runs"
        ):
            raise OSError("synthetic sync failure")
        real_sync(path)

    monkeypatch.setattr(pdf, "sync_directory", fail_before_commit)
    with pytest.raises(OSError):
        publish(make_stage(tmp_path, "second"), tmp_path)
    assert (tmp_path / "current.json").read_bytes() == pointer_before
    assert current_output(tmp_path) == first
    assert [(first / name).read_text() for name in ["document.json", "pages.jsonl"]] == ["first", "first"]


def test_sync_failure_after_commit_reports_uncertain_complete_run(tmp_path, monkeypatch):
    from app.ingestion import pdf

    first = publish(make_stage(tmp_path, "first"), tmp_path).run
    real_sync = pdf.sync_directory

    def fail_after_commit(path):
        if path == tmp_path:
            raise OSError("synthetic private diagnostic")
        real_sync(path)

    monkeypatch.setattr(pdf, "sync_directory", fail_after_commit)
    result = publish(make_stage(tmp_path, "second"), tmp_path)
    assert result.durability == "uncertain"
    assert result.run == current_output(tmp_path) and result.run != first
    assert [(result.run / name).read_text() for name in ["document.json", "pages.jsonl"]] == ["second", "second"]
    assert [(first / name).read_text() for name in ["document.json", "pages.jsonl"]] == ["first", "first"]


def test_failed_worker_cannot_replace_existing_snapshot(tmp_path):
    source = make_pdf(tmp_path / "source.pdf")
    output = tmp_path / "output"
    extract_document(source, tmp_path, output)
    version = output / "test-source/1.0"
    first = current_output(version)
    original = {name: (first / name).read_bytes() for name in ["document.json", "pages.jsonl"]}
    with pytest.raises(ExtractionError, match="hash_mismatch"):
        extract_document(source.model_copy(update={"sha256": "0" * 64}), tmp_path, output)
    assert current_output(version) == first
    assert all((first / name).read_bytes() == data for name, data in original.items())
    assert not list((version / "runs").glob(".pending-*"))


def test_output_symlink_is_rejected(tmp_path):
    source = make_pdf(tmp_path / "source.pdf")
    output = tmp_path / "output"
    output.symlink_to(tmp_path, target_is_directory=True)
    with pytest.raises(ExtractionError, match="symlink_not_allowed"):
        extract_document(source, tmp_path, output)


@pytest.mark.parametrize("limits,code", [(Limits(wall_seconds=0.15), "wall_time_limit"),
                                         (Limits(memory_bytes=1), "memory_limit")])
def test_live_worker_is_killed_when_resource_budget_exceeded(limits, code):
    with subprocess.Popen([sys.executable, "-c", "import time; time.sleep(10)"]) as process:
        with pytest.raises(ExtractionError, match=code):
            wait_for_worker(process, limits)
        assert process.poll() is not None


def test_memory_monitor_failure_stops_worker(monkeypatch):
    with subprocess.Popen([sys.executable, "-c", "import time; time.sleep(10)"]) as process:
        def unavailable(*args, **kwargs):
            raise FileNotFoundError()

        monkeypatch.setattr("app.ingestion.__main__.subprocess.run", unavailable)
        with pytest.raises(ExtractionError, match="memory_monitor_unavailable"):
            wait_for_worker(process, Limits())
        assert process.poll() is not None


def test_worker_does_not_inherit_credentials(tmp_path, monkeypatch):
    source = make_pdf(tmp_path / "source.pdf")
    monkeypatch.setenv("GITHUB_TOKEN", "synthetic-fixture-only")
    original = subprocess.Popen
    seen = []

    def capture(*args, **kwargs):
        if kwargs.get("env") is not None:
            seen.append(kwargs["env"])
        return original(*args, **kwargs)

    monkeypatch.setattr("app.ingestion.__main__.subprocess.Popen", capture)
    extract_document(source, tmp_path, tmp_path / "output")
    assert seen and all("GITHUB_TOKEN" not in env and "HOME" not in env for env in seen)


def test_worker_denies_network_and_child_processes():
    code = """
from app.ingestion.pdf import install_worker_limits
from app.ingestion.models import Limits
import socket, subprocess
install_worker_limits(Limits())
denied = 0
for action in [lambda: socket.socket(), lambda: subprocess.run(['/usr/bin/true'])]:
    try: action()
    except PermissionError: denied += 1
assert denied == 2
"""
    assert subprocess.run([sys.executable, "-c", code], capture_output=True).returncode == 0


def test_worker_cpu_and_file_limits_are_installed():
    code = """
import resource
from app.ingestion.pdf import install_worker_limits
from app.ingestion.models import Limits
limits = Limits(cpu_seconds=1, output_bytes=4096)
install_worker_limits(limits)
assert resource.getrlimit(resource.RLIMIT_CPU) == (1, 1)
assert resource.getrlimit(resource.RLIMIT_FSIZE) == (4096, 4096)
assert resource.getrlimit(resource.RLIMIT_CORE) == (0, 0)
"""
    assert subprocess.run([sys.executable, "-c", code], capture_output=True).returncode == 0


def test_cpu_limit_actually_stops_busy_worker():
    code = """
from app.ingestion.pdf import install_worker_limits
from app.ingestion.models import Limits
install_worker_limits(Limits(cpu_seconds=1))
while True: pass
"""
    result = subprocess.run([sys.executable, "-c", code], capture_output=True, timeout=5)
    assert result.returncode < 0


def test_file_limit_actually_stops_oversized_write(tmp_path):
    code = """
import errno, sys
from app.ingestion.pdf import install_worker_limits
from app.ingestion.models import Limits
install_worker_limits(Limits(output_bytes=4096))
try:
    with open(sys.argv[1], 'wb', buffering=0) as output:
        while True: output.write(b'x' * 1024)
except OSError as error:
    assert error.errno == errno.EFBIG
"""
    path = tmp_path / "bounded-output"
    result = subprocess.run([sys.executable, "-c", code, str(path)], capture_output=True, timeout=5)
    assert result.returncode == 0 and path.stat().st_size <= 4096


def test_live_memory_growth_is_stopped():
    code = "import time; time.sleep(0.1); data=bytearray(80*1024*1024); time.sleep(10)"
    with subprocess.Popen([sys.executable, "-c", code]) as process:
        with pytest.raises(ExtractionError, match="memory_limit"):
            wait_for_worker(process, Limits(memory_bytes=40 * 1024 * 1024))
        assert process.poll() is not None


def test_text_visitor_stops_page_before_extraction_returns(tmp_path, monkeypatch):
    from pypdf._page import PageObject

    source = make_pdf(tmp_path / "source.pdf")
    finished = []

    def oversized(self, visitor_text, **kwargs):
        visitor_text("too much text", None, None, None, None)
        finished.append(True)
        return "unreachable"

    monkeypatch.setattr(PageObject, "extract_text", oversized)
    with pytest.raises(ExtractionError, match="page_text_limit"):
        run_inline(tmp_path, source, Limits(page_characters=3))
    assert not finished


def test_explicit_pdf_labels_are_preserved_without_guessing(tmp_path):
    from pypdf import PdfReader

    source = make_pdf(tmp_path / "source.pdf")
    writer = PdfWriter(clone_from=tmp_path / "source.pdf")
    writer.set_page_label(0, 1, prefix="appendix-")
    writer.write(tmp_path / "source.pdf")
    source = source.model_copy(update={"sha256": hashlib.sha256((tmp_path / "source.pdf").read_bytes()).hexdigest()})
    _, pages, _ = run_inline(tmp_path, source)
    labels = PdfReader(tmp_path / "source.pdf").page_labels
    assert [page["page_label"] for page in pages] == labels


def make_manifest(source):
    data = source.model_dump()
    artifact = {key: data[key] for key in ["version", "canonical_url", "language", "publication_date", "license", "page_count"]}
    artifact.update(format="application/pdf", approval={"local_development": True},
                    files=[{"input_relative_path": source.input_relative_path, "sha256": source.sha256}])
    record = {key: data[key] for key in ["source_id", "title", "attribution_project"]}
    record.update(approval={"redistribution": "not_approved_by_project"}, artifacts=[artifact])
    return {"schema_version": "1.0", "sources": [record]}


def test_manifest_requires_explicit_pdf_approval(tmp_path):
    data = make_manifest(make_pdf(tmp_path / "source.pdf"))
    manifest = tmp_path / "sources.json"
    manifest.write_text(json.dumps(data))
    assert load_sources(manifest)[0].version == "1.0"
    data["sources"][0]["artifacts"][0]["approval"]["local_development"] = "false"
    manifest.write_text(json.dumps(data))
    with pytest.raises(ExtractionError, match="invalid_manifest"):
        load_sources(manifest)


@pytest.mark.parametrize(("keys", "value"), [
    ((), None), ((), []), ((), "synthetic-private-marker"),
    (("sources",), None), (("sources",), {}), (("sources",), []),
    (("sources", 0), None), (("sources", 0), []),
    (("sources", 0), "synthetic-private-marker"),
    (("sources", 0, "artifacts"), None), (("sources", 0, "artifacts"), {}),
    (("sources", 0, "artifacts", 0), None), (("sources", 0, "artifacts", 0), []),
    (("sources", 0, "artifacts", 0), "synthetic-private-marker"),
    (("sources", 0, "approval"), None), (("sources", 0, "approval"), []),
    (("sources", 0, "artifacts", 0, "approval"), None),
    (("sources", 0, "artifacts", 0, "approval"), []),
    (("sources", 0, "artifacts", 0, "files"), None),
    (("sources", 0, "artifacts", 0, "files"), {}),
    (("sources", 0, "artifacts", 0, "files"), []),
    (("sources", 0, "artifacts", 0, "files", 0), None),
    (("sources", 0, "artifacts", 0, "files", 0), []),
    (("sources", 0, "artifacts", 0, "files", 0), "synthetic-private-marker"),
])
def test_malformed_manifest_containers_are_sanitized_in_loader_and_cli(
    tmp_path, monkeypatch, capsys, keys, value,
):
    from app.ingestion import __main__ as cli

    data = make_manifest(make_pdf(tmp_path / "source.pdf"))
    if keys:
        parent = data
        for key in keys[:-1]:
            parent = parent[key]
        parent[keys[-1]] = value
    else:
        data = value
    (tmp_path / "data").mkdir()
    manifest = tmp_path / "data/sources.json"
    manifest.write_text(json.dumps(data))
    with pytest.raises(ExtractionError) as error:
        load_sources(manifest)
    assert error.value.code == "invalid_manifest"

    monkeypatch.setattr(cli, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(sys, "argv", ["ingestion", "--input-root", str(tmp_path)])
    assert cli.main() == 1
    captured = capsys.readouterr()
    assert json.loads(captured.out) == {"status": "failed", "error": "invalid_manifest"}
    assert captured.err == "" and "synthetic-private-marker" not in captured.out
    assert str(tmp_path) not in captured.out


@pytest.mark.parametrize("payload", [b"{", b"\xff", b'[' * 2000 + b'0' + b']' * 2000])
def test_invalid_json_encoding_and_depth_are_sanitized(tmp_path, payload):
    manifest = tmp_path / "sources.json"
    manifest.write_bytes(payload)
    with pytest.raises(ExtractionError, match="invalid_manifest"):
        load_sources(manifest)


@pytest.mark.parametrize("after_commit", [False, True])
def test_cli_distinguishes_failed_and_committed_uncertain_publication(
    tmp_path, monkeypatch, capsys, after_commit,
):
    from app.ingestion import __main__ as cli, pdf

    source = make_pdf(tmp_path / "source.pdf")
    output = tmp_path / "processed"
    version = output / source.source_id / source.version
    real_extract = cli.extract_document
    real_extract(source, tmp_path, output)
    old = current_output(version)
    old_pair = {name: (old / name).read_bytes() for name in ["document.json", "pages.jsonl"]}
    real_sync = pdf.sync_directory

    def sync_failure(path):
        if (after_commit and path == version) or (not after_commit and path.parent == version / "runs"):
            raise OSError("synthetic-private-marker")
        real_sync(path)

    monkeypatch.setattr(pdf, "sync_directory", sync_failure)
    monkeypatch.setattr(cli, "load_sources", lambda path: [source])
    monkeypatch.setattr(cli, "extract_document", lambda s, root, unused: real_extract(s, root, output))
    monkeypatch.setattr(sys, "argv", ["ingestion", "--input-root", str(tmp_path)])
    assert cli.main() == (2 if after_commit else 1)
    captured = capsys.readouterr()
    result = json.loads(captured.out)
    assert captured.err == "" and "synthetic-private-marker" not in captured.out
    assert result["publication"]["committed"] is after_commit
    assert all((old / name).read_bytes() == content for name, content in old_pair.items())
    if after_commit:
        assert result["status"] == "published_durability_uncertain"
        assert result["publication"]["durability"] == "uncertain"
        run = current_output(version)
        assert run != old and run.name == result["run_id"]
        document = json.loads((run / "document.json").read_bytes())
        assert hashlib.sha256((run / "pages.jsonl").read_bytes()).hexdigest() == document["extraction"]["pages_sha256"]
    else:
        assert result["status"] == "failed" and result["error"] == "filesystem_error"
        assert current_output(version) == old


def test_cli_failure_exit_code_takes_precedence_over_uncertain_publication(
    tmp_path, monkeypatch, capsys,
):
    from app.ingestion import __main__ as cli

    first = make_pdf(tmp_path / "source.pdf")
    second = first.model_copy(update={"source_id": "second-source"})
    monkeypatch.setattr(cli, "load_sources", lambda path: [first, second])

    def mixed_results(source, *args):
        if source.source_id == "second-source":
            raise ExtractionError("hash_mismatch")
        return {"status": "published_durability_uncertain", "publication": {"committed": True}}

    monkeypatch.setattr(cli, "extract_document", mixed_results)
    monkeypatch.setattr(sys, "argv", ["ingestion", "--input-root", str(tmp_path)])
    assert cli.main() == 1
    reports = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    assert [r["status"] for r in reports] == ["published_durability_uncertain", "failed"]


def test_output_pointer_cannot_escape_run_directory(tmp_path):
    (tmp_path / "current.json").write_text(json.dumps({"run_id": "../../elsewhere"}))
    with pytest.raises(ExtractionError, match="invalid_output_pointer"):
        current_output(tmp_path)


@pytest.mark.parametrize("content", [
    b"", b"{", b"[]", b"null", b'"not-an-object"', b"1", b"{}", b"\xff",
    b'{"run_id":null}', b'{"run_id":42}', b'{"run_id":[]}', b'{"run_id":"../outside"}',
    b'{"run_id":"' + b"a" * 32 + b'"}' + b" " * 1024,
])
def test_malformed_pointer_errors_are_sanitized(tmp_path, content):
    (tmp_path / "current.json").write_bytes(content)
    with pytest.raises(ExtractionError) as error:
        current_output(tmp_path)
    assert str(error.value) == "invalid_output_pointer"


@pytest.mark.parametrize("kind", ["missing", "directory", "symlink", "broken_symlink"])
def test_nonregular_or_missing_pointer_is_rejected(tmp_path, kind):
    pointer = tmp_path / "current.json"
    if kind == "directory":
        pointer.mkdir()
    elif kind in {"symlink", "broken_symlink"}:
        if kind == "symlink":
            (tmp_path / "target.json").write_text('{"run_id":"' + "a" * 32 + '"}')
        pointer.symlink_to("target.json")
    with pytest.raises(ExtractionError) as error:
        current_output(tmp_path)
    assert str(error.value) == "invalid_output_pointer"


def test_pointer_at_exact_byte_limit_is_accepted(tmp_path):
    run = publish(make_stage(tmp_path, "content"), tmp_path).run
    pointer = tmp_path / "current.json"
    data = pointer.read_bytes()
    pointer.write_bytes(data + b" " * (1024 - len(data)))
    assert current_output(tmp_path) == run


def test_pointer_open_rejects_symlink_swapped_after_path_check(tmp_path, monkeypatch):
    pointer = tmp_path / "current.json"
    pointer.write_text("{}")
    target = tmp_path / "target.json"
    target.write_text("{}")
    original_open = os.open

    def replace_before_open(path, flags, *args, **kwargs):
        if path == pointer:
            assert flags & os.O_NOFOLLOW and flags & os.O_NONBLOCK
            pointer.unlink()
            pointer.symlink_to(target.name)
        return original_open(path, flags, *args, **kwargs)

    monkeypatch.setattr("app.ingestion.pdf.os.open", replace_before_open)
    with pytest.raises(ExtractionError, match="invalid_output_pointer"):
        current_output(tmp_path)
    assert target.read_text() == "{}"
