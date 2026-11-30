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

## Phase 6 — Developer security advisor (planned)

- Add application context and follow-up handling without persistent conversation history.
- Provide contextual controls, implementation guidance, checklists and suggested tests.

## Phase 7 — Evaluation and security (planned)

- Evaluate semantic support, completeness, false refusals and adversarial behavior against the [acceptance targets](SECURITY_AND_EVALUATION.md#target-acceptance-criteria).
- Compare RAG with a standard LLM baseline, preserving independent final cases and the existing frozen benchmark.
- Address the documented wording qualification, extraction/retention limitations and demonstrated weaknesses before making broader claims.

## Phase 8 — Public application deployment (planned)

Source publication and private vulnerability reporting are complete. Public service
hosting still requires security/abuse/resource controls and source-rights review.
Verify hosting feasibility and reproducibility before deployment; the local MVP is
not authorized or configured as a public service.

## Execution rules

Implement one approved batch at a time. Keep security, testing and documentation
current, record results/limitations in PROGRESS.md and obtain approval before the
next phase or architectural changes. Avoid unnecessary technology and dependencies.
