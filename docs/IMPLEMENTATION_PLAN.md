# Implementation Plan — MVP v1.0

Phases 0–5 are complete and the functional local MVP is published as source.
Phase 5.5 is complete and independently approved, addressing all nine technical debt findings. Detailed implementation
history, approvals and dated measurements remain in [PROGRESS.md](PROGRESS.md);
[current architecture](SYSTEM_DESIGN.md) and [operator reference](TECHNICAL_REFERENCE.md)
describe the application rather than intermediate milestone behavior.

## Completed milestones

| Phase | Delivered scope |
| --- | --- |
| 0 — Foundation | React/Vite/TypeScript/Tailwind, FastAPI, environment templates and basic checks |
| 1 — Ingestion | Exact reviewed sources, bounded PDF workers, immutable snapshots, section/control-aware chunks and original provenance |
| 2 — Embeddings/retrieval | Pinned local BGE, TOC-only input views, complete-batch vectors, validated memory index, semantic query CLI and frozen benchmark |
| 3 — Basic RAG | One ChatGroq call, privacy/source gates, independent provenance, request-local passage citations, partial/insufficient answers and safe failures |
| 4 — Persistence/API | Checksum migrations/import (4.1), exact PostgreSQL retrieval (4.2), shared-resource FastAPI lifecycle (4.3); completed in `388aafa` |
| 5 — Frontend | Responsive display-only chat, three examples, citations, privacy/context notices and connection/error states |

The controlled private interactive extension adds default-off backend opt-in,
fixed exact-source authorization, 65-second provider-attempt spacing and 20 attempts
per process/session. It does not introduce conversational context. See
[LOCAL_INFERENCE.md](LOCAL_INFERENCE.md) for its scope and operator steps.

Historical Phase 5 verification: 723 backend and 37 frontend tests passed, plus
TypeScript/build checks; three live smoke tests were user-reported. The frozen
retrieval baseline remains Hit@5 93.33%, MRR@5 0.6333 (below 0.75), provenance
integrity 100%. Incomplete equivalent-evidence labels and limited semantic/security
evaluation remain accepted limitations. Preserve original labels/reports; no adjusted
held-out score or fresh-blind-test claim. See [methodology](../backend/evaluation/README.md).

## Phase 5.5 — Technical debt fix and code simplification (completed)

### Phase 5.5.1 — Approved findings 1–5

- Move shared fixtures to pytest discovery and plain helpers out of test modules, preserving fixture scope and network denial.
- Reuse one RSS reporter; remove the tests-only embedding convenience method while retaining source preprocessing and token/provenance regressions.
- Replace the legacy live-gate constant with an explicit settings default; test authorization behavior rather than repeated constant identity.
- Consolidate current architecture/security documentation; preserve historical decisions, measurements, limitations, setup commands and source notices through canonical links.
- Simplify redundant agent wording and rename Repository standards.

Implementation and regression results are recorded in PROGRESS.md. Phase 5.5.1
passed independent review and is complete.

### Phase 5.5.2 — Approved findings 6–8

- Isolate historical fixed-case evaluation behind explicit entry points, retaining bounded pre-rejection observations and scoped citation diagnostics.
- Share plain corpus association validation between memory indexing and database import/startup; construct the search store only for memory retrieval.
- Share original reference loading without replacing independent filesystem provenance with retrieved metadata.
- Check dependencies and run targeted regressions after each change. Add permanent debt-prevention guidance to AGENTS.md and correct the in-memory retrieval section label.

Phase 5.5.2 passed independent review and is complete.

### Phase 5.5.3 — Finding 9 and final regression verification

- Allow offline startup with `GROQ_API_KEY` absent/empty; require valid backend credential configuration before enabling inference or constructing provider clients.
- Preserve strict opt-in, exact source authorization, privacy, citation verification and provider controls; prevent SDK credential fallback.
- Remove offline placeholder-key instructions and document the difference between local credential validation and provider authentication.
- Run the complete backend/frontend suites once, TypeScript/build/dependency checks, both retrieval backends against frozen baselines, and real-resource offline startup/unauthorized-call checks.

Results and consistent combined backend/frontend metrics are recorded in PROGRESS.md.
Phase 5.5.3 and the complete Phase 5.5 passed final independent review with no
outstanding findings. Finalization and normal push to main are authorized.

## Phase 6 — Developer security advisor (implementation complete; AI quality acceptance unresolved)

- Add application context and follow-up handling without persistent conversation history.
- Provide contextual controls, implementation guidance, checklists and suggested tests.

**Implementation milestone complete.** Independent review approved Phase 6.3 and
its focused fixes, followed by the final generation-contract/diagnostic/security
review and five-call evaluation readiness with no blocking findings. This approves
the implementation and evaluation controls, not successful overall AI quality.
The user approved milestone finalization and normal source commit/push on 2026-11-30.

Phase 6.1 capability analysis and Phase 6.2 four-attempt baseline are complete;
[the evaluation record](PHASE_6_EVALUATION_PLAN.md) preserves source mappings and results.
Phase 6.3 implements contextual/test instructions, a fixed-code clarification path
and bounded ephemeral client context through the existing stateless RAG API. It and
the focused P2/P3 fixes passed independent review and user acceptance. The user
approved Phase 6.4's eight-attempt / 54,349-token ceiling and freshly confirmed
account conditions. Execution stopped after seven attempts: six verified responses,
then reset rejected with `invalid_answer`; S5 remains held under the agreed stop
rule. Actual S4 history transport/correction worked, but applicability, clarification
and test grounding remain mixed. No overall live-quality acceptance or completed
eight-input result is claimed. The subsequent approved corrective batch aligns the
existing generation contract and adds private fixed verifier diagnostics. The final
offline investigation retains top-five retrieval: missing S1/S3 controls rank 24–238,
and top-ten expansion neither recovers them nor fits provider budgets. Phase 6
retrieval work is closed; remaining coverage/semantic limitations move to Phase 7.
The final approved five-input assessment stopped after four calls: S1/S2/S3 verified,
then reset failed with `answer_needs_context_shape`; S5 was not dispatched. S2 now
includes concrete tests, but grounding remains mixed; S1/S3 contextual and clarification
failures persist. Actual usage was 12,296 tokens; no further Phase 6 optimization or
automatic continuation is planned. Existing conversation evidence is reused. Overall
quality acceptance remains unresolved. Inference is off; additional implementation,
live evaluation or public hosting requires separate approval.

## Phase 7 — Evaluation and security (planned)

- Evaluate semantic support, completeness, false refusals and adversarial behavior against the [acceptance targets](SECURITY_AND_EVALUATION.md#target-acceptance-criteria).
- Compare RAG with a standard LLM baseline, preserving independent final cases and the existing frozen benchmark.
- Address the documented wording qualification, extraction/retention limitations and demonstrated weaknesses before making broader claims.
- Close final Phase 6 quality gaps: relevant-source coverage for S1 within budgets;
  context-qualified whole-claim/test-oracle support; completion of supported requested
  tests; material-context clarification selection and valid bounded `needs_context`
  output. Preserve source/citation/privacy gates and fixed clarification codes.
- Obtain separately approved fresh compliance-proof and semantic follow-up evidence;
  S5 was not dispatched in either Phase 6.4 run. Reuse verified conversation transport
  evidence without treating it as semantic acceptance. No new architecture is assumed.

## Phase 8 — Public application deployment (planned)

Source publication and private vulnerability reporting are complete. Public service
hosting still requires security/abuse/resource controls and source-rights review.
Verify hosting feasibility and reproducibility before deployment; the local MVP is
not authorized or configured as a public service.

## Execution rules

Implement one approved batch at a time. Keep security, testing and documentation
current, record results/limitations in PROGRESS.md and obtain approval before the
next phase or architectural changes. Avoid unnecessary technology and dependencies.
