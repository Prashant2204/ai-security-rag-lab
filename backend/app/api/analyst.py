"""Resolve local questions to snapshot facts and eligible investigation steps."""

from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from pydantic import Field

from .analytics import AnalyticsSnapshot, CaptureWindow, Cohort, Distribution, read_snapshot
from .schemas import StrictModel


class AnalystRequest(StrictModel):
    cohort: Cohort
    revision: str = Field(pattern=r"^[a-f0-9]{64}$")
    question: str = Field(min_length=1, max_length=512)


class Fact(StrictModel):
    key: str
    label: str
    value: float | None
    unit: Literal["ms", "tokens", "events", "calls", "MiB"]
    samples: int


class Step(StrictModel):
    title: str
    action: str
    evidence: tuple[str, ...]


class Comparison(StrictModel):
    first: str
    second: str
    relation: Literal["higher", "lower"]


class AnalystAnswer(StrictModel):
    status: Literal["answered", "unsupported_question", "snapshot_missing", "snapshot_invalid",
                    "snapshot_changed", "no_measurements"]
    cohort: Cohort
    revision: str
    window: CaptureWindow | None = None
    mode: Literal["deterministic", "mock_ai", "fallback"] = "deterministic"
    fallback_reason: Literal["provider_timeout", "provider_rate_limited", "provider_failed",
                             "invalid_explanation", "budget_exceeded"] | None = None
    summary: str = ""
    facts: tuple[Fact, ...] = ()
    steps: tuple[Step, ...] = ()
    comparison: Comparison | None = None


LATENCY = ("http_p50", "http_p95", "retrieval_p95", "packing_p95", "provider_p95")
FAILURES = ("http_errors", "missing_worker", "provider_429", "preflight_cooldown",
            "admission_cooldown", "post_response_rejections")
TOKENS = ("estimated_input", "completion_allowance", "reported_total", "reported_prompt")
SECURITY = ("privacy_blocks", "citation_rejections")
RESOURCES = ("python_cpu", "encoder_calls", "rss", "db_cpu")
TOPICS = {
    "triage": (
        LATENCY + FAILURES + TOKENS + SECURITY + RESOURCES,
        "Look for a measurable signal in the selected capture and test it on a matched replay.",
    ),
    "latency": (
        LATENCY,
        "Stage timings may overlap and their sample counts can differ. Use them to choose where to profile.",
    ),
    "failures": (
        FAILURES,
        "Provider rate limits, local cooldowns and application rejections describe different stages of a request.",
    ),
    "tokens": (
        TOKENS,
        "Estimated input and completion allowance describe the request budget. Reported counts describe observed usage.",
    ),
    "security": (
        SECURITY,
        "These counts record selected block reasons in matched worker traces. They do not measure control coverage.",
    ),
    "resources": (
        RESOURCES,
        "Resource measurements describe the selected warm replay. Repeat the same workload to test an efficiency change.",
    ),
}
QUESTIONS = {
    "what should i investigate first": "triage",
    "summarize the capture": "triage",
    "where is the latency": "latency",
    "what is the end to end p95 latency": "latency",
    "why did requests fail": "failures",
    "explain rate limits and cooldowns": "failures",
    "how many tokens did we use": "tokens",
    "explain token usage": "tokens",
    "what security controls blocked requests": "security",
    "explain security blocks": "security",
    "how efficient was the replay": "resources",
    "explain resource usage": "resources",
}


def _facts(snapshot: AnalyticsSnapshot) -> dict[str, Fact]:
    trace = snapshot.summary
    replay = snapshot.replay_resources
    facts = {}

    def measure(key, label, unit, value, samples):
        facts[key] = Fact(key=key, label=label, unit=unit,
                          value=value if samples else None, samples=samples)

    def distribution(key, label, unit, series: Distribution | None, quantile="median"):
        measure(key, label, unit, getattr(series, quantile) if series else None, series.count if series else 0)

    latency = trace.latency_ms
    distribution("http_p50", "HTTP end-to-end p50", "ms", latency["http_ms"])
    distribution("http_p95", "HTTP end-to-end p95", "ms", latency["http_ms"], "p95")
    distribution("retrieval_p95", "Retrieval p95", "ms", latency["retrieval_ms"], "p95")
    distribution("packing_p95", "Evidence packing p95", "ms", latency["packing_ms"], "p95")
    distribution("provider_p95", "Provider call p95", "ms", latency["provider_call_ms"], "p95")
    measure("http_errors", "Recorded HTTP errors", "events", sum(trace.http_errors.values()), trace.http_records)
    measure("missing_worker", "HTTP traces without a worker trace", "events", trace.http_without_worker, trace.http_records)
    measure("provider_429", "Provider HTTP 429", "events", trace.provider_status.get("429", 0), sum(trace.provider_status.values()))
    measure("preflight_cooldown", "Cooldown at preflight", "events", trace.cooldown_preflight, trace.joined)
    measure("admission_cooldown", "Cooldown at admission", "events", trace.cooldown_admission, trace.joined)
    measure("post_response_rejections", "Rejected after provider HTTP 200", "events",
            trace.post_response_rejection, trace.provider_status.get("200", 0))
    distribution("estimated_input", "Median estimated input", "tokens", trace.estimated_tokens["input_tokens"])
    distribution("completion_allowance", "Median requested completion allowance", "tokens",
                 trace.estimated_tokens["completion_allowance"])
    distribution("reported_total", "Median reported total", "tokens", trace.reported_tokens["total_tokens"])
    distribution("reported_prompt", "Median reported prompt", "tokens", trace.reported_tokens["prompt_tokens"])
    measure("privacy_blocks", "Outbound privacy blocks", "events", trace.worker_errors.get("outbound_sensitive_data", 0), trace.joined)
    measure("citation_rejections", "Invalid citation rejections", "events", trace.worker_errors.get("invalid_citation", 0), trace.joined)
    distribution("python_cpu", "Median Python CPU per request", "ms", replay.python_cpu_ms if replay else None)
    distribution("encoder_calls", "Median encoder calls per request", "calls", replay.encoder_calls if replay else None)
    rss = replay.python_rss_mib if replay else None
    db_cpu = replay.postgres_batch_cpu_ms if replay else None
    measure("rss", "Python RSS after batch", "MiB", rss, int(rss is not None))
    measure("db_cpu", "PostgreSQL container CPU over batch", "ms", db_cpu, int(db_cpu is not None))
    return facts


# The model can choose and order checks. Each check requires specific observations
# before it becomes eligible, and its displayed wording is owned by the application.
CHECKS = {
    "profile_tail": Step(title="Profile the request tail",
        action="Replay the same workload and compare stage measurements on the slowest requests. Compare the median and p95 on the same sample.",
        evidence=("http_p50", "http_p95")),
    "isolate_provider": Step(title="Isolate provider and retrieval time",
        action="Compare matching turns with an immediate mock provider and with recorded provider timing. Check whether the end-to-end tail tracks provider or local work.",
        evidence=("http_p95", "provider_p95", "retrieval_p95")),
    "profile_packing": Step(title="Measure retrieval and packing separately",
        action="Repeat matched turns with the same evidence budget. Profile retrieval and packing separately before changing either stage.",
        evidence=("retrieval_p95", "packing_p95")),
    "verify_rate_admission": Step(title="Audit rate admission and cooldown",
        action="Replay a provider rate limit and verify that later turns are blocked at the expected gate. Count dispatched 429s and locally blocked attempts separately.",
        evidence=("provider_429", "preflight_cooldown", "admission_cooldown")),
    "verify_cooldown": Step(title="Check both local cooldown gates",
        action="Replay the same cooldown window and confirm preflight and final admission block independently.",
        evidence=("preflight_cooldown", "admission_cooldown")),
    "check_trace_coverage": Step(title="Resolve unmatched request traces",
        action="Check that the capture contains both HTTP and worker events for the evaluation window. Some HTTP rejections intentionally have no worker event.",
        evidence=("missing_worker", "http_errors")),
    "replay_validation": Step(title="Replay post-response verification",
        action="Use a synthetic provider success to reproduce application rejections and inspect fixed verification reason counts offline.",
        evidence=("post_response_rejections", "http_errors")),
    "reconcile_budget": Step(title="Reconcile reservations and observed use",
        action="On paired requests, compare estimated input and completion allowance against reported use. Keep the two distributions separate when coverage differs.",
        evidence=("estimated_input", "completion_allowance", "reported_total")),
    "profile_prompt_usage": Step(title="Measure prompt usage on matched turns",
        action="Compare reported prompt and total counts on identical workloads before testing prompt changes. Check evidence coverage after each change.",
        evidence=("reported_prompt", "reported_total")),
    "replay_privacy": Step(title="Verify outbound privacy blocks",
        action="Exercise a synthetic privacy block and confirm it stops before dispatch.",
        evidence=("privacy_blocks",)),
    "replay_citations": Step(title="Verify citation rejections",
        action="Replay an invalid citation with a mock provider and confirm the application withholds the answer.",
        evidence=("citation_rejections",)),
    "pair_encoder_cpu": Step(title="Pair encoder reuse with Python CPU",
        action="Run matched cold and warm turns and track encoder calls and CPU alongside retrieval parity.",
        evidence=("encoder_calls", "python_cpu")),
    "compare_batch_resources": Step(title="Repeat the batch resource measurement",
        action="Keep batch size fixed and sample Python memory and PostgreSQL CPU over paired runs. These are measurements of different resources.",
        evidence=("rss", "db_cpu")),
}
POSITIVE_SIGNALS = {
    "verify_rate_admission": ("provider_429",),
    "verify_cooldown": ("preflight_cooldown", "admission_cooldown"),
    "check_trace_coverage": ("missing_worker",),
    "replay_validation": ("post_response_rejections",),
    "replay_privacy": ("privacy_blocks",),
    "replay_citations": ("citation_rejections",),
}


@dataclass(frozen=True)
class PreparedAnalysis:
    answer: AnalystAnswer
    intent: str
    checks: dict[str, Step]


def prepare_analysis(directory: Path, request: AnalystRequest) -> PreparedAnalysis:
    status, snapshot, revision = read_snapshot(directory, request.cohort)
    context = {"cohort": request.cohort, "revision": request.revision}
    if snapshot is None:
        answer = AnalystAnswer(status="snapshot_missing" if status == "missing" else "snapshot_invalid", **context)
        return PreparedAnalysis(answer, "", {})
    if revision != request.revision:
        return PreparedAnalysis(AnalystAnswer(status="snapshot_changed", **context), "", {})
    question = " ".join(request.question.casefold().split()).rstrip("?").strip()
    intent = QUESTIONS.get(question)
    if intent is None:
        return PreparedAnalysis(AnalystAnswer(status="unsupported_question", window=snapshot.window, **context), "", {})

    keys, summary = TOPICS[intent]
    all_facts = _facts(snapshot)
    facts = {key: all_facts[key] for key in keys}
    observed = {key for key, fact in facts.items() if fact.value is not None}
    checks = {
        key: step for key, step in CHECKS.items()
        if observed.issuperset(step.evidence)
        and (key not in POSITIVE_SIGNALS or any(facts[item].value for item in POSITIVE_SIGNALS[key]))
    }
    if "verify_rate_admission" in checks:
        # A combined check already covers both cooldown gates.
        checks.pop("verify_cooldown", None)
    steps = (next(iter(checks.values())),) if checks else ()
    answer = AnalystAnswer(status="answered" if observed else "no_measurements", window=snapshot.window,
                           summary=summary, facts=tuple(facts.values()), steps=steps, **context)
    return PreparedAnalysis(answer, intent, checks)
