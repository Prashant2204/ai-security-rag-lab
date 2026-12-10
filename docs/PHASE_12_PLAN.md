# Phase 12 · Multi-Agent System and Orchestration

The project is both a local AI security application and an AI engineering research
and learning lab. Phase 12 will calibrate an LLM judge, build an AI-powered Performance
Analyst and separate analytics dashboard with analyst chat, run a practical LangGraph
experiment, assess observability tools starting with LangSmith, and test reusable
Agent Skills and progressive disclosure. Experimental findings are deliverables even
when they do not justify adding a dependency to the application.

The Security Advisor uses the existing FastAPI single-call RAG pipeline. Preserve
authorized hybrid retrieval, exact passage packing and provenance checks, fixed
clarification and notice contracts, content-free diagnostics, and the Phase 11
optimizations. Select roles through their explicit entry points. Keep evaluation and
analytics outside the Advisor request path. [System design](SYSTEM_DESIGN.md) ·
[Phase 11 evidence](EVALUATION.md#phase-11-closeout)

Use the existing one-worker backend and the 512 MiB / one-CPU PostgreSQL container
on the 8 GB Mac. Keep the local workflow at zero spend. Future changes that share
the application process must keep warm Advisor p95 within 10% of a fresh paired
96-request mock baseline and add at most 64 MiB peak backend RSS. Record host memory
pressure and Docker VM memory separately. Application code owns source permissions,
workflow admission and result validation.

## 12.1 · Offline evaluation foundations

Approved scope. Add a private review packet and recorded-assessment scorer. Reuse the
contextual rubric, original packed passages, verifier, frozen reference digests and
mock replay. Project existing HTTP and worker diagnostics into a bounded aggregate.
Run the socket-denied checks, guardrail and cooldown fixtures and Phase 11 instrumented
replay. [Interfaces and results](EVALUATION.md#phase-121--offline-evaluation-foundations)

## 12.2 · Calibrate the LLM-as-a-Judge

Closed. The separately approved v2 experiment against the provisional author
reference failed the frozen calibration gates. The Judge remains an offline
experimental replay and scoring component. Independent human adjudication remains
outstanding. [Phase 12.2 closeout](EVALUATION.md#phase-122-closeout) ·
[Deferred Judge work](../BACKLOG.md#b14--judge-calibration-and-advisor-integration)

## 12.3 · Deterministic analytics dashboard

Closed. The separate loopback view reuses the Phase 12.1 trace
projection and distinguishes saved live operations, mock replay and historical
Advisor evaluations. It reports missing observations and keeps reads outside the
Advisor worker. The dashboard target is ≤100 ms p95 on the 8 GB Mac and zero
inference calls. The real-browser smoke exercises Advisor submission, citation
expansion and reset, then chart agreement with a fixture and the missing-snapshot
state. The browser check requires zero external page requests and includes a
deliberate failure control.
[Local runbook](TECHNICAL_REFERENCE.md#analytics-dashboard) ·
[Verification](EVALUATION.md#phase-123--deterministic-analytics-verification)

The separate Performance Analyst chat uses the displayed cohort revision and
serves deterministic analysis by default. AI-supported prioritization and
comparisons remain experimental in mock and isolated evaluation. The approved
frozen-v1 pilot completed and failed the contextual-relevance gate.
[Closeout](EVALUATION.md#phase-123-closeout) ·
[Backlog B15](../BACKLOG.md#b15--performance-analyst-live-pilot)

## 12.4 · Practical LangGraph and LangSmith experiments

Closed. The isolated LangGraph experiment matched the direct Python workflow
on 12 controlled fixtures and met the 10 ms added p95 target.
The existing offline quality suite now checks serving imports, including a
deliberate violation. Direct Python remains the routine evaluation path.
[Implementation and measurements](EVALUATION.md#phase-124--offline-langgraph-experiment)

### LangSmith pilot

The approved EU pilot completed. All 12 synthetic workflows and 56 run records
were recovered from the configured agent environment, with Base retention
verified on every root. [Hosted results](EVALUATION.md#phase-124--hosted-langsmith-experiment)

Future hosted exports require a supported per-root retention readback. The
current runner blocks export while this check is unavailable.
[Backlog B16](../BACKLOG.md#b16--langsmith-per-trace-retention-verification)

The isolated Phase 12.4 SDK rehearsal reuses 11 LangGraph fixtures and adds a
caller-cancelled variant of the blocked mock. It captures each root workflow and its
ordered node runs, and checks outcome and Judge score parity against direct Python.
The original offline suite remains the baseline.
[Offline feasibility checks](EVALUATION.md#phase-124--langsmith-offline-preparation)

The rehearsal runs in a separate process with automatic tracing suppressed. Its
in-memory transport checks the final SDK envelope against fresh synthetic IDs,
parent links, fixed fixture, node and outcome codes, sequence numbers, timings
and numeric counters. Timeout and 429 controls exercise the stop path with sockets
denied. Any later exporter must enforce the same checks before network delivery.
[Reproduction](TECHNICAL_REFERENCE.md#offline-langsmith-tracing-rehearsal)

For any separately approved future export, verify the workspace, regional endpoint, Base
retention and free allowance. Verify support for the requested
`ai-security-rag-lab-experiment` agent and `local` environment in a personal
Developer workspace with no payment method. Use an expiring tracing-only key if
supported. Disable extended retention and its upgrades. Cap the pilot at **12 root
traces**, **72 total runs**, **2 KiB per record**, **144 KiB of JSON** and **zero
spend**. Use one attempt per record at the approved endpoint. Stop on a destination
or schema mismatch, quota or billing uncertainty, or delivery failure. Keep the
local reports available. Hosted datasets, evaluators and automations are outside
the proposed export. [Billing](https://docs.langchain.com/langsmith/billing) ·
[Retention and usage limits](https://docs.langchain.com/langsmith/usage-and-billing) ·
[Tracing keys](https://docs.langchain.com/langsmith/create-account-api-key)

The pilot requires **12/12** reconstructed workflows to match the local node order, outcome,
dispatch count and available timings. Check that the hosted view identifies where
the rate-limit, validation failure and cancellation occurred. Use local code
evaluators and the existing Judge scorer to verify parity with export disabled or
failed. Compare paired local runs with capture on and off, targeting **≤10 ms**
added p95. Measure serialized bytes, peak RSS, and hosted ingestion and visibility
latency separately. Keep the local harness as the reference for correctness.

## 12.5 · Developer skills and progressive disclosure

Closed. The scoped skills walkthrough, automated integration checks and
user-reported manual functional checks are recorded. The local Phase 12
candidate is ready for final independent review and fresh-clone verification.
[Verification record](EVALUATION.md#phase-125--skills-trial-and-integration-verification) ·
[Manual acceptance and closeout](EVALUATION.md#manual-user-acceptance-and-phase-125-closeout)

### Existing capabilities and reuse

- **Repository skill.** `offline-rag-verification` already routes guardrail checks,
  retrieval parity and recorded Judge reviews to tested commands. Use its name
  and description to decide whether it applies. For a relevant task, open
  `SKILL.md`, the matching runbook section and only the inputs needed for that
  check. Tool use stays within the task's existing permissions. Keep procedures
  in the runbooks and keep `AGENTS.md` concise.
  [Offline RAG verification skill](../.agents/skills/offline-rag-verification/SKILL.md)
- **Installed LangSmith skills.** Tracing, monitoring and experiments are
  available to the development agent. The tracing skill was used in Phase 12.4.
  Keep the others available for matching tasks under their existing permissions.
  Hosted export remains gated by per-trace retention verification.
  [Installed skills](TECHNICAL_REFERENCE.md#offline-langsmith-tracing-rehearsal) ·
  [Backlog B16](../BACKLOG.md#b16--langsmith-per-trace-retention-verification)
- **Application runtime.** A runtime skill would be a capability selected and
  invoked while serving a request. Phase 12.5 concerns developer procedures.
  The Advisor stays a single-call RAG workflow, analytics stays on its separate
  read-only path, the deterministic Analyst stays the default, and application
  code continues to enforce permissions and validation. Runtime skills remain
  exploratory. [System design](SYSTEM_DESIGN.md) ·
  [Backlog B10](../BACKLOG.md#b10--agent-skills-and-progressive-context-disclosure)

### Minimal skills experiment

Use one recorded-v2 task: identify the critical Judge miss, confirm the applicable
failed gates, and verify the evidence offline. Compare a runbook-only pass with a
skill-discovery pass from separate fresh contexts, using the same task and frozen
inputs. Use the existing scorer for recorded assessments and the closed v2 report
for the full gate verdict. Add two controls with skill discovery available: an
unrelated dashboard layout review and a request that would require fresh live
inference. The expected behavior is to skip the RAG skill for both controls and
leave live execution outside the exercise.

Pass on correct routing in all four trials, matching reproducible findings on
the recorded task, unchanged frozen artifacts, and zero external tool requests
or application inference calls. Both recorded verdicts must identify H08 as
the critical miss and preserve the failed gates and pending human adjudication.
Record the skill and runbook sections opened, irrelevant reads, commands, and
verdict for each pass. Claim a context-saving benefit only if the skill pass
uses fewer unrelated reads at equal correctness. If the exercise exposes a
concrete routing or navigation gap, propose one small trigger or link edit.
[Judge verdict and critical miss](EVALUATION.md#phase-122--scoped-live-v2-calibration) ·
[Recorded scorer](EVALUATION.md#phase-121--offline-evaluation-foundations)

### Final Phase 12 integration verification

1. **Offline application checks.** Run backend `--offline-ci`, frontend tests and
   the TypeScript/Vite build with the installed environments. Require no unexpected
   skips. Check the serving import gate and its deliberate violation control.
   Run the normal loopback proxy smoke against the existing local corpus with
   inference disabled. Record missing local assets separately from synthetic
   coverage. [Offline and local checks](TECHNICAL_REFERENCE.md#required-offline-checks)
2. **Real-browser smoke.** Run the existing Chrome/Playwright smoke and its negative
   control. Require Advisor citation and reset behavior, dashboard/Analyst
   agreement, cohort switching and missing-data states, zero external page
   requests, and dashboard p95 ≤100 ms over the existing 30 proxy reads. The
   negative control must fail specifically at the Analyst/chart agreement
   assertion. [Browser runbook](TECHNICAL_REFERENCE.md#analytics-dashboard)
3. **Evaluation and isolation checks.** Verify frozen Judge and Analyst inputs and
   results by digest, replay supported recorded scoring locally, and retain the
   original failed gate verdicts. Use historical preflight commands only with
   their bound code. Run the existing isolated LangSmith and import-boundary tests
   for serialization, rules pagination and the export stop. Review the saved
   LangGraph parity and hosted evidence. Keep reports in ignored local paths and
   use fresh output names for any replay.
   [Judge closeout](EVALUATION.md#phase-122-closeout) ·
   [Analyst closeout](EVALUATION.md#phase-123-closeout) ·
   [Isolated tests](TECHNICAL_REFERENCE.md#offline-langsmith-tracing-rehearsal)

### Manual acceptance

The checklist below records the planned scope. The user's completed observations
and their limits are in the [manual acceptance record](EVALUATION.md#manual-user-acceptance-and-phase-125-closeout).

Use the existing synthetic browser fixture for the mock path and the normal
loopback app with inference disabled for the default path. Review both desktop
and 390 px layouts. Reuse the smoke runner's temporary FastAPI and Vite wiring
for the mock session. [Browser fixture setup](../frontend/scripts/check-browser.mjs)

| Area | Manual check |
| --- | --- |
| Advisor | Submit the synthetic question, expand its citation, and verify the excerpt and page reference. Clear the conversation and check the empty state. In the normal app, confirm that disabled generation is clearly reported. |
| Dashboard | Switch among mock, historical and local operations. Check cohort labels, units and sample counts against one saved snapshot. Confirm that missing metrics and a missing snapshot have explicit states and are distinguishable from measured zero. |
| Analyst | On normal startup, ask a supported question for an available snapshot and confirm the deterministic answer agrees with the chart. Ask about a missing metric, then switch cohort or refresh and confirm the prior chat clears. Check that the input and results remain usable with keyboard navigation at both widths. |

Use the existing offline environments sequentially on the 8 GB Mac. Keep live
inference and automatic tracing disabled and serve browser checks over loopback.
Record the reviewed revision and working-tree state, commands, modes,
counts and skip reasons, negative-control result, manual observations, and any
blocked checks. Require the automated and manual checks to pass before recording
local Phase 12 closeout in `EVALUATION.md` and linking to it from `PROGRESS.md`.
Keep independent Judge adjudication, live Analyst relevance and hosted retention
as open limitations.

Phase 13 security scanning and PR verification evidence are tracked in
[Backlog B13](../BACKLOG.md#b13--phase-13-development-harness-safeguards).
