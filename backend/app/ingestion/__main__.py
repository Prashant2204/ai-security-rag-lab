"""Run with: python -m app.ingestion --input-root /your/local/knowledge-directory."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

from .models import ExtractionError, Limits, Source
from .pdf import checked_path, discard_stage, install_worker_limits, load_sources, publish, write_extraction

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def wait_for_worker(process, limits: Limits) -> None:
    """Watch a live process; kill it while running when a budget is exceeded."""
    deadline = time.monotonic() + limits.wall_seconds
    try:
        while process.poll() is None:
            if time.monotonic() >= deadline:
                raise ExtractionError("wall_time_limit")
            try:
                sample = subprocess.run(
                    ["/bin/ps", "-o", "rss=", "-p", str(process.pid)],
                    capture_output=True, text=True,
                    timeout=max(0.001, min(1, deadline - time.monotonic())),
                )
                if process.poll() is not None:
                    break
                if sample.returncode or not sample.stdout.strip():
                    raise ExtractionError("memory_monitor_unavailable")
                rss = int(sample.stdout.strip()) * 1024
                if rss > limits.memory_bytes:
                    raise ExtractionError("memory_limit")
            except subprocess.TimeoutExpired:
                code = "wall_time_limit" if time.monotonic() >= deadline else "memory_monitor_unavailable"
                raise ExtractionError(code) from None
            except (OSError, ValueError):
                raise ExtractionError("memory_monitor_unavailable") from None
            time.sleep(min(0.05, max(0, deadline - time.monotonic())))
    except BaseException:
        process.kill()
        process.wait()
        raise


def extract_document(source: Source, input_root: Path, processed_root: Path,
                     limits: Limits | None = None) -> dict:
    limits = limits or Limits()
    version = checked_path(processed_root, source.source_id + "/" + source.version)
    runs = checked_path(version, "runs")
    runs.mkdir(parents=True, exist_ok=True)
    checked_path(version, "current.json")
    stage = Path(tempfile.mkdtemp(prefix=".pending-", dir=runs))
    try:
        payload = {"source": source.model_dump(), "input_root": str(input_root.absolute()),
                   "stage": str(stage), "limits": limits.model_dump()}
        # Strip inherited credentials and environment configuration from the worker.
        environment = {"PATH": os.defpath, "PYTHONIOENCODING": "utf-8",
                       "PYTHONDONTWRITEBYTECODE": "1"}
        request = json.dumps(payload).encode()
        if len(request) > 1024 * 1024:
            raise ExtractionError("worker_request_limit")
        # A temporary input file avoids blocking on a pipe before monitoring starts.
        with tempfile.TemporaryFile() as request_file:
            request_file.write(request)
            request_file.seek(0)
            with subprocess.Popen(
                [sys.executable, "-m", "app.ingestion", "--worker"],
                cwd=PROJECT_ROOT / "backend", env=environment,
                stdin=request_file, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            ) as process:
                wait_for_worker(process, limits)
                response = process.stdout.read(8192)
                if process.returncode != 0:
                    raise ExtractionError("worker_resource_limit_or_failure")
        try:
            result = json.loads(response)
        except ValueError:
            raise ExtractionError("invalid_worker_response") from None
        if result.get("status") != "complete":
            raise ExtractionError(result.get("error", "worker_failed"), result.get("page"))
        publication = publish(stage, version)
        return {"source_id": source.source_id, "version": source.version, **result,
                "run_id": publication.run.name,
                "status": ("complete" if publication.durability == "confirmed"
                           else "published_durability_uncertain"),
                "publication": {"committed": True, "durability": publication.durability}}
    except BaseException:
        # Successful publication has moved the stage; no cleanup I/O is needed
        # after the commit point, where it could misreport a committed run as failed.
        discard_stage(stage)
        raise


def worker() -> int:
    try:
        payload = json.loads(sys.stdin.buffer.read(1024 * 1024))
        limits = Limits.model_validate(payload["limits"])
        install_worker_limits(limits)
        source = Source.model_validate(payload["source"])
        result = write_extraction(source, Path(payload["input_root"]), Path(payload["stage"]), limits)
    except ExtractionError as error:
        result = {"status": "failed", "error": error.code, "page": error.page}
    except Exception:
        result = {"status": "failed", "error": "worker_failed"}
    print(json.dumps(result))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract approved local PDFs without network access.")
    parser.add_argument("--input-root", required=True, type=Path)
    parser.add_argument("--source", action="append", help="Source ID; repeat to select several. Default: all approved PDFs.")
    args = parser.parse_args()
    try:
        sources = load_sources(PROJECT_ROOT / "data/sources.json")
        if args.source:
            known = {source.source_id for source in sources}
            if not set(args.source) <= known:
                raise ExtractionError("source_not_approved")
            sources = [source for source in sources if source.source_id in args.source]
    except ExtractionError as error:
        print(json.dumps({"status": "failed", "error": error.code}))
        return 1
    failed = False
    durability_uncertain = False
    for source in sources:
        try:
            result = extract_document(source, args.input_root, PROJECT_ROOT / "data/processed")
            if result["status"] == "published_durability_uncertain":
                durability_uncertain = True
        except ExtractionError as error:
            failed = True
            result = {"source_id": source.source_id, "status": "failed", "error": error.code,
                      "page": error.page, "publication": {"committed": False}}
        except OSError:
            failed = True
            result = {"source_id": source.source_id, "status": "failed", "error": "filesystem_error",
                      "publication": {"committed": False}}
        print(json.dumps(result))
    if failed:
        return 1
    return 2 if durability_uncertain else 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--worker"]:
        raise SystemExit(worker())
    raise SystemExit(main())
