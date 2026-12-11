"""Read only the bounded, content-free local analytics snapshots."""

from hashlib import sha256
from pathlib import Path
from typing import Annotated, Literal, get_args

from pydantic import AwareDatetime, Field, StringConstraints, model_validator

from app.generation import diagnostics
from app.ingestion.pdf import ExtractionError, read_bounded

from .common_schemas import ErrorDetail, StrictModel, Usage

Cohort = Literal["local_operational", "mock", "archived_live"]
COHORTS = get_args(Cohort)
SNAPSHOT_DIRECTORY = Path(__file__).resolve().parents[3] / "data/evaluation/analytics"
MAX_SNAPSHOT_BYTES = 256 * 1024
Samples = Annotated[int, Field(ge=0, le=10_000)]
Measurement = Annotated[float, Field(ge=0, le=86_400_000)]
StatusCode = Annotated[str, StringConstraints(pattern=r"^[1-5][0-9]{2}$")]


class Distribution(StrictModel):
    count: Samples
    median: Measurement | None
    p95: Measurement | None
    min: Measurement | None = None
    max: Measurement | None = None

    @model_validator(mode="after")
    def consistent(self):
        values = (self.min, self.median, self.p95, self.max)
        if self.count == 0:
            if any(value is not None for value in values):
                raise ValueError("unexpected_measurement")
        elif any(value is None for value in values) or list(values) != sorted(values):
            raise ValueError("invalid_distribution")
        return self


class TraceSummary(StrictModel):
    schema_version: Literal[1]
    cohort: Cohort
    http_records: Samples
    worker_records: Samples
    joined: Samples
    http_without_worker: Samples
    http_success_without_worker: Samples
    worker_without_http: Samples
    dispatches: Samples
    cooldown_preflight: Samples
    cooldown_admission: Samples
    post_response_rejection: Samples
    provider_status: dict[StatusCode, Samples]
    http_errors: dict[str, Samples]
    worker_errors: dict[str, Samples]
    latency_ms: dict[str, Distribution]
    estimated_tokens: dict[str, Distribution]
    reported_tokens: dict[str, Distribution]

    @model_validator(mode="after")
    def consistent(self):
        if (self.http_records + self.worker_records > 10_000
                or self.joined + self.http_without_worker != self.http_records
                or self.joined + self.worker_without_http != self.worker_records
                or self.http_success_without_worker > self.http_without_worker
                or self.dispatches + self.cooldown_preflight + self.cooldown_admission > self.joined
                or self.post_response_rejection > self.provider_status.get("200", 0)
                or sum(self.provider_status.values()) > self.dispatches
                or sum(self.http_errors.values()) > self.http_records
                or sum(self.worker_errors.values()) > self.joined):
            raise ValueError("inconsistent_trace_counts")
        if (self.http_errors.keys() - set(get_args(ErrorDetail.model_fields["code"].annotation))
                or self.worker_errors.keys() - diagnostics._FAILURE_CODES):
            raise ValueError("unexpected_error_category")
        http_metrics = {"http_ms", "intake_ms"}
        worker_metrics = {"worker_ms", *(f"{stage}_ms" for stage in diagnostics._STAGES)}
        if (self.latency_ms.keys() != http_metrics | worker_metrics | {"provider_call_ms"}
                or self.estimated_tokens.keys() != {"input_tokens", "completion_allowance"}
                or self.reported_tokens.keys() != Usage.model_fields.keys()):
            raise ValueError("unexpected_trace_metric")
        if (any(self.latency_ms[key].count > self.http_records for key in http_metrics)
                or any(self.latency_ms[key].count > self.joined for key in worker_metrics)
                or any(series.count > self.dispatches for series in (
                    self.latency_ms["provider_call_ms"], *self.estimated_tokens.values(),
                    *self.reported_tokens.values()))):
            raise ValueError("inconsistent_sample_counts")
        return self


class CaptureWindow(StrictModel):
    start: AwareDatetime
    end: AwareDatetime

    @model_validator(mode="after")
    def chronological(self):
        if self.end < self.start:
            raise ValueError("invalid_capture_window")
        return self


class ReplayResources(StrictModel):
    """Measurements from the same warm Phase 11 replay as the trace summary."""

    python_cpu_ms: Distribution
    encoder_calls: Distribution
    python_rss_mib: Measurement | None
    postgres_memory_mib: Measurement | None
    postgres_batch_cpu_ms: Measurement | None


class AnalyticsSnapshot(StrictModel):
    summary: TraceSummary
    window: CaptureWindow | None
    replay_resources: ReplayResources | None

    @model_validator(mode="after")
    def bound_resources(self):
        if self.replay_resources is not None and (
            self.summary.cohort != "mock"
            or self.replay_resources.python_cpu_ms.count > self.summary.joined
            or self.replay_resources.encoder_calls.count > self.summary.joined
        ):
            raise ValueError("inconsistent_replay_resources")
        return self


def read_snapshot(directory: Path, cohort: Cohort) -> tuple[Literal["missing", "invalid", "available"],
                                                           AnalyticsSnapshot | None, str | None]:
    """Validate a fixed cohort file and identify the exact bytes that were read."""
    if cohort not in COHORTS:
        return "invalid", None, None
    try:
        raw = read_bounded(directory / f"{cohort}.json", MAX_SNAPSHOT_BYTES)
        snapshot = AnalyticsSnapshot.model_validate_json(raw)
        if snapshot.summary.cohort != cohort:
            raise ValueError("mismatched_cohort")
    except FileNotFoundError:
        return "missing", None, None
    except (OSError, ExtractionError, ValueError, RecursionError):
        return "invalid", None, None
    return "available", snapshot, sha256(raw).hexdigest()


def read_dashboard(directory: Path = SNAPSHOT_DIRECTORY) -> dict:
    snapshots = {}
    for cohort in COHORTS:
        status, snapshot, revision = read_snapshot(directory, cohort)
        snapshots[cohort] = {"status": status}
        if snapshot is not None:
            snapshots[cohort].update(revision=revision, snapshot=snapshot.model_dump(mode="json"))
    return {"schema_version": 1, "cohorts": snapshots}
