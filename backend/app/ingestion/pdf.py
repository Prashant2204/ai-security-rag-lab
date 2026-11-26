"""PDF worker, input validation, and publication of consistent output snapshots."""

from collections import Counter
from contextlib import contextmanager
import hashlib
from io import BytesIO
import json
import logging
import os
from pathlib import Path
import re
import resource
import shutil
import stat
import sys
import unicodedata
from uuid import uuid4
import warnings

from .models import ExtractionError, Limits, PageRecord, PublicationResult, Source


def checked_path(root: Path, relative: str) -> Path:
    """Reject traversal and existing symlinks, including in the root's parents."""
    root = root.absolute()
    parts = Path(relative).parts
    if Path(relative).is_absolute() or ".." in parts:
        raise ExtractionError("unsafe_path")
    candidate = root / relative
    for part in [candidate, *candidate.parents]:
        if part.is_symlink():
            raise ExtractionError("symlink_not_allowed")
    if not candidate.resolve().is_relative_to(root.resolve()):
        raise ExtractionError("unsafe_path")
    return candidate


def read_bounded(path: Path, limit: int) -> bytes:
    """Read a bounded regular file without following a final symlink or blocking on a FIFO."""
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    try:
        info = os.fstat(descriptor)
        if not stat.S_ISREG(info.st_mode) or info.st_size > limit:
            raise ExtractionError("invalid_output_snapshot")
        # Keep descriptor ownership here, including when fdopen or validation fails.
        with os.fdopen(descriptor, "rb", closefd=False) as handle:
            data = handle.read(limit + 1)
        if len(data) > limit:
            raise ExtractionError("invalid_output_snapshot")
        return data
    finally:
        os.close(descriptor)


def manifest_object(value: object) -> dict:
    """Check containers before calling .get() or looking up nested fields."""
    if not isinstance(value, dict):
        raise ExtractionError("invalid_manifest")
    return value


def manifest_list(value: object) -> list:
    if not isinstance(value, list):
        raise ExtractionError("invalid_manifest")
    return value


def load_sources(manifest: Path) -> list[Source]:
    try:
        if manifest.is_symlink() or manifest.stat().st_size > 1024 * 1024:
            raise ExtractionError("invalid_manifest")
        data = manifest_object(json.loads(manifest.read_bytes()))
        if data["schema_version"] != "1.0":
            raise ExtractionError("invalid_manifest")
        selected = []
        for source_value in manifest_list(data["sources"]):
            source = manifest_object(source_value)
            approval = manifest_object(source["approval"])
            for artifact_value in manifest_list(source["artifacts"]):
                artifact = manifest_object(artifact_value)
                artifact_approval = manifest_object(artifact.get("approval", {}))
                files = None
                if "files" in artifact:
                    files = [manifest_object(value) for value in manifest_list(artifact["files"])]
                if artifact_approval.get("local_development") is not True:
                    continue
                if artifact.get("format") != "application/pdf" or files is None or len(files) != 1:
                    raise ExtractionError("invalid_manifest")
                selected.append(Source(
                    **{key: artifact[key] for key in
                       ["version", "canonical_url", "language", "publication_date", "license", "page_count"]},
                    **{key: source[key] for key in ["source_id", "title", "attribution_project"]},
                    publisher=source.get("publisher", ""),
                    copyright_notice=source.get("copyright_notice"),
                    redistribution=approval["redistribution"],
                    input_relative_path=files[0]["input_relative_path"],
                    sha256=files[0]["sha256"],
                ))
        if not selected or len({s.source_id for s in selected}) != len(selected):
            raise ExtractionError("invalid_manifest")
        return selected
    except ExtractionError:
        raise
    except (OSError, ValueError, KeyError, TypeError, RecursionError):
        raise ExtractionError("invalid_manifest") from None


def normalize_text(text: str) -> str:
    text = unicodedata.normalize("NFC", text.replace("\x00", ""))
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = "\n".join(line.rstrip() for line in text.split("\n"))
    return re.sub(r"\n{3,}", "\n\n", text).strip()


class WarningCounter(logging.Handler):
    """Keep fixed categories/counts; never persist raw, potentially sensitive logs."""

    def __init__(self):
        super().__init__(logging.WARNING)
        self.total = Counter()
        self.page = Counter()

    def emit(self, record):
        template = str(record.msg)
        if "wrong pointing object" in template:
            category = "repaired_object_reference"
        elif "fontTools is required" in template:
            category = "missing_font_support"
        else:
            category = "pdf_parser_warning"
        self.add(category)

    def add(self, category):
        self.total[category] += 1
        self.page[category] += 1


@contextmanager
def capture_warnings():
    logger = logging.getLogger("pypdf")
    old = logger.handlers[:], logger.propagate, logger.level
    counter = WarningCounter()
    logger.handlers, logger.propagate, logger.level = [counter], False, logging.WARNING
    with warnings.catch_warnings():
        previous = warnings.showwarning
        warnings.showwarning = lambda *args, **kwargs: counter.add("python_warning")
        warnings.simplefilter("always")
        try:
            yield counter
        finally:
            warnings.showwarning = previous
            logger.handlers, logger.propagate, logger.level = old


def configure_parser(limits: Limits):
    """These budgets apply inside decoding/tree traversal, not after allocation."""
    import pypdf

    settings = {}
    for field in ["maximum_declared_stream_length", "array_based_stream_maximum_output_length",
                  "zlib_maximum_output_length", "lzw_maximum_output_length",
                  "run_length_maximum_output_length", "brotli_maximum_output_length",
                  "image_maximum_buffer_size"]:
        settings[field] = limits.stream_bytes
    return pypdf.apply_configuration(
        **settings, page_tree_maximum_page_entries=limits.pages * 128,
        page_tree_maximum_entries=limits.pages * 4 + 32, page_tree_maximum_depth=32,
        stream_decoding_work_maximum_length=32 * 1024 * 1024,
        xform_maximum_invocations_per_extraction=1000, jbig2dec_binary=None,
    )


def read_pdf_bytes(root: Path, source: Source, limits: Limits) -> bytes:
    path = checked_path(root, source.input_relative_path)
    # NOFOLLOW also rejects a final-component symlink swapped after validation.
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(descriptor, "rb") as handle:
        info = os.fstat(handle.fileno())
        if not stat.S_ISREG(info.st_mode):
            raise ExtractionError("not_a_regular_file")
        if info.st_size > limits.file_bytes:
            raise ExtractionError("file_size_limit")
        content = handle.read(limits.file_bytes + 1)
    if len(content) > limits.file_bytes:
        raise ExtractionError("file_size_limit")
    if not content.startswith(b"%PDF-"):
        raise ExtractionError("invalid_pdf_signature")
    if hashlib.sha256(content).hexdigest() != source.sha256:
        raise ExtractionError("hash_mismatch")
    return content


def write_extraction(source: Source, input_root: Path, stage: Path, limits: Limits) -> dict:
    """Called only in a resource-limited worker (direct calls are for unit tests)."""
    import pypdf
    from pypdf.errors import LimitReachedError

    current_page = None
    try:
        content = read_pdf_bytes(input_root, source, limits)
        with configure_parser(limits), capture_warnings() as recorded:
            reader = pypdf.PdfReader(BytesIO(content), strict=False)
            if reader.is_encrypted:
                raise ExtractionError("encrypted_pdf")
            declared_count = reader.trailer["/Root"]["/Pages"].get("/Count", 0)
            if isinstance(declared_count, int) and declared_count > limits.pages:
                raise ExtractionError("page_limit")
            count = len(reader.pages)
            if count > limits.pages:
                raise ExtractionError("page_limit")
            if count != source.page_count:
                raise ExtractionError("page_count_mismatch")
            explicit_labels = "/PageLabels" in reader.trailer["/Root"]
            labels = reader.page_labels if explicit_labels else None
            written, empty = 0, []
            digest = hashlib.sha256()
            with (stage / "pages.jsonl").open("xb") as output:
                for index, page in enumerate(reader.pages):
                    current_page = index + 1
                    if current_page > limits.pages:
                        raise ExtractionError("page_limit", current_page)
                    recorded.page.clear()
                    visited_characters = 0

                    def limit_text(text, *args):
                        nonlocal visited_characters
                        visited_characters += len(text)
                        if visited_characters > limits.page_characters:
                            raise ExtractionError("page_text_limit", current_page)

                    original = page.extract_text(visitor_text=limit_text) or ""
                    if len(original) > limits.page_characters:
                        raise ExtractionError("page_text_limit", current_page)
                    text = normalize_text(original)
                    if not text:
                        empty.append(current_page)
                    record = PageRecord(
                        source_id=source.source_id, version=source.version,
                        document_sha256=source.sha256, pdf_page_number=current_page,
                        page_label=labels[index] if labels else None,
                        original_text=original, text=text,
                        status="ok" if text else "no_text", warnings=dict(recorded.page),
                    )
                    line = (record.model_dump_json() + "\n").encode()
                    if written + len(line) > limits.output_bytes:
                        raise ExtractionError("output_limit", current_page)
                    output.write(line)
                    digest.update(line)
                    written += len(line)
                output.flush()
                os.fsync(output.fileno())
            if len(empty) == count:
                raise ExtractionError("no_extractable_text")
            summary = {"status": "complete", "page_count": count, "empty_pages": empty,
                       "warnings": dict(recorded.total), "pages_sha256": digest.hexdigest(),
                       "quality_review_required": bool(empty or recorded.total)}
            metadata = {"schema_version": "1.0", "source": source.model_dump(),
                        "extraction": {"library": "pypdf", "version": pypdf.__version__,
                                       "normalization": "NFC, LF, no NULs, trim line ends, at most one blank line",
                                       "limits": limits.model_dump(), **summary}}
            data = (json.dumps(metadata, ensure_ascii=False, indent=2) + "\n").encode()
            if written + len(data) > limits.output_bytes:
                raise ExtractionError("output_limit")
            with (stage / "document.json").open("xb") as output:
                output.write(data)
                output.flush()
                os.fsync(output.fileno())
            return summary
    except ExtractionError:
        raise
    except LimitReachedError:
        raise ExtractionError("parser_resource_limit", current_page) from None
    except MemoryError:
        raise ExtractionError("memory_limit", current_page) from None
    except Exception:
        raise ExtractionError("pdf_extraction_failed", current_page) from None


def install_worker_limits(limits: Limits) -> None:
    """CPU/file limits are OS-enforced; the parent also watches time and RSS."""
    resource.setrlimit(resource.RLIMIT_CPU, (limits.cpu_seconds, limits.cpu_seconds))
    resource.setrlimit(resource.RLIMIT_FSIZE, (limits.output_bytes, limits.output_bytes))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    if sys.platform.startswith("linux"):
        resource.setrlimit(resource.RLIMIT_AS, (limits.memory_bytes, limits.memory_bytes))

    def reject_external_execution(event, args):
        if event in {"socket.__new__", "subprocess.Popen", "os.system", "os.exec", "os.posix_spawn"}:
            raise PermissionError("Worker network/process access is disabled")

    sys.addaudithook(reject_external_execution)


def sync_directory(path: Path) -> None:
    descriptor = os.open(path, os.O_RDONLY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def publish(stage: Path, version_directory: Path) -> PublicationResult:
    """Pointer replacement commits publication; its final sync confirms durability."""
    run_id = uuid4().hex
    run = version_directory / "runs" / run_id
    os.rename(stage, run)
    sync_directory(run)
    sync_directory(run.parent)
    pointer = version_directory / (".current-" + run_id + ".tmp")
    try:
        with pointer.open("x", encoding="utf-8") as handle:
            json.dump({"run_id": run_id}, handle)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(pointer, version_directory / "current.json")
    except BaseException:
        # Before replacement, no new run is selected. Cleanup must not mask the error.
        try:
            pointer.unlink(missing_ok=True)
        except OSError:
            pass
        raise

    # Commit point passed: never report this complete, visible run as unpublished,
    # or roll the pointer back over a concurrent publication.
    try:
        sync_directory(version_directory)
    except OSError:
        return PublicationResult(run=run, durability="uncertain")
    # Old runs stay available to readers that already resolved the old pointer.
    return PublicationResult(run=run, durability="confirmed")


def current_output(version_directory: Path) -> Path:
    """Resolve the pointer once, then read both files from the returned directory."""
    try:
        pointer = checked_path(version_directory, "current.json")
        data = json.loads(read_bounded(pointer, 1024))
        if not isinstance(data, dict):
            raise ValueError()
        run_id = data.get("run_id", "")
        if not isinstance(run_id, str) or not re.fullmatch(r"[0-9a-f]{32}", run_id):
            raise ValueError()
    except (OSError, ValueError, RecursionError, ExtractionError):
        raise ExtractionError("invalid_output_pointer") from None
    run = checked_path(version_directory, "runs/" + run_id)
    for name in ["document.json", "pages.jsonl"]:
        if not checked_path(run, name).is_file():
            raise ExtractionError("invalid_output_snapshot")
    return run


def discard_stage(stage: Path) -> None:
    """Only remove the temporary directory created by this extraction attempt."""
    if stage.exists():
        shutil.rmtree(stage)
