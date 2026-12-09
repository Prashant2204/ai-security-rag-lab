# Phase 10 implementation plan

**Approved for 10.1 implementation.** Later subphases remain pending. Live inference
and spend require separate approval of the exact 10.4 run. Keep the local React/FastAPI,
PostgreSQL/pgvector, pinned BGE and single-call RAG architecture. Work in the existing
modules and suites with the current dependencies, corpus and source scope. Backlog
B1–B4 and B6–B7 drive this phase. English contextual regressions cover the relevant
part of B5. Broader language support and B8–B12 stay in the backlog.

## Phase 9 starting point and evaluation rules

The approved Phase 9 checkpoint passed 919 backend tests, including all 43 PostgreSQL
checks, with zero skips. The synthetic gate passed 861 backend tests with 58 expected
asset/database skips. SQL and memory matched across 28 Advisor scope/case combinations
and 40 retrieval-v1 cases. The interactive holdout packed all required evidence for
4 of 7 supported cases. All three misses were outside the top five. Frozen retrieval-v1
held-out Hit@5 and Recall@5 were 93.3%, with MRR@5 of 0.6333 against the existing 0.75
target. Phase 9 measured offline behavior and added content-free request tracing.
Live answer quality and provider costs remain open. [Progress](PROGRESS.md#phase-9-review-follow-up)
· [Baseline method](EVALUATION.md#phase-91--offline-advisor-baseline)

- Verify original digests for retrieval-v1, Phase 7.1 and the private Phase 9.1 dataset.
  Preserve their splits, labels, scoring and original reports. Inspect known failures
  for regression diagnosis. Select changes on development cases only. Report the
  original Phase 9 results alongside the paired baseline and candidate results on
  the fresh holdout, with each dataset's own denominators.
- Before implementation, have a reviewer freeze fresh, non-overlapping retrieval and
  live sets, including source-first spans, expectations, scoring and stop rules. Keep
  holdout questions and labels out of the implementer's development loop. Lock the
  candidate revision and settings before scoring. If a revealed holdout informs another
  change, retain that run and use a newly frozen set for the next blind acceptance check.
- Reuse `evaluation.baseline`, the retrieval scorer, Phase 9 traces and the contextual
  worksheet. Record dataset and implementation digests, corpus and scope, asset/prompt/
  schema pins, and stage outcomes. Compare the full offline and authorized interactive
  scopes independently. Report counts and denominators. Keep case details and verified
  responses in ignored private `data/` and publish aggregate results. [Evaluation methods](EVALUATION.md)

## 10.1 — Retrieval quality · B4 and English context from B5

- **Weakness and reuse.** Relevant spans can miss the candidate pool, fall outside the
  top five, or be omitted during packing. Compound questions and split NIST conditions
  are useful development probes. Reuse scoped dense/BM25 fusion, exact-ID priority,
  reference demotion, current-question-first context, and whole-span packing.
- **Change.** Use source-first development cases to distinguish candidate, rank and
  packing misses. Compare one change at a time against the Phase 9 policy. Try a narrow
  ranking adjustment for in-pool misses or a whole-span packing adjustment when the
  evidence is already ranked. Keep one query embedding and five results. Lowering the
  fusion offset already failed to improve packed coverage on a fresh set.
- **Accept.** On 20 fresh supported interactive cases, achieve Hit@5 ≥18/20, MRR@5
  ≥0.75 and complete packed coverage ≥17/20 with at least two additional complete
  cases over the pinned baseline and no loss of any baseline-complete case. Require
  100% ranked/packed provenance, zero eligibility violations and no regression on
  frozen benchmarks or exact-ID, PR-bot and explicit-reference controls. Keep the v1
  0.75 MRR target visible in reporting. Keep warm retrieval/packing p95 and median
  token reservation within 110% of the paired baseline. Retain the baseline if the
  candidate misses these gates.
- **Required tests.** Run development and frozen suites, then one blind paired check
  with four additional unsupported controls outside supported metric denominators.
  Compare repeatable rank and span results, token/byte caps, and SQL/memory parity
  with disposable PostgreSQL and pinned assets. Cover topic switch, correction,
  follow-up, reference lookups, exact IDs, split conditions and candidate omissions.
  [Ranking evidence](EVALUATION.md#phase-76--english-retrieval-and-context)

## 10.2 — Security and guardrails · B6

- **Weakness and reuse.** Existing heuristics miss some privacy and instruction
  patterns and can overblock legitimate security questions. Reuse input/history and
  outbound guards, independent source and provenance checks, request-local citation
  verification, visible-output checks and content-free diagnostics.
- **Change.** Add paired synthetic reject/allow cases and close reproduced gaps at
  the boundary that owns them. Cover untrusted question/history/evidence data,
  sentinel privacy patterns and normalized or split fields. Keep reviewed passage
  exceptions bound to the exact approved identity and original bytes. Preserve
  source exclusions, fail-closed output validation and the one-call limit.
- **Accept.** 100% of required blocks match their specified stage and code. Zero
  dispatches for pre-provider rejections, zero unsafe releases or content in trace
  logs, and 100% pass on frozen legitimate controls. These are fixture-level gates.
  Report attack detection as correct stage-and-code blocks divided by labelled
  attacks. Report false positives as incorrectly blocked legitimate requests
  divided by labelled legitimate requests. Keep both counts and denominators visible.
- **Required tests.** Extend the existing prompt, RAG security, false-positive,
  verifier and boundary suites for direct/indirect instruction simulations, reviewed
  exception drift, synthetic privacy patterns, unauthorized results, malformed
  responses and unsent citation IDs. Assert call counts, fail-closed behavior and
  sanitized traces, including timeout/cancellation. [Security boundaries](SECURITY.md)

## 10.3 — Answer quality · B1–B3

- **Weakness and reuse.** Related citations can fail to support a whole claim. Earlier
  answers imported PR/tool workflows into read-only contexts, omitted requested tests
  or supplied unsupported test outcomes, and gave weak clarification or proof-denial
  responses. Reuse the evidence-only prompt, structured statuses, fixed clarification
  codes, independent citation verifier, frontend history and claim-level worksheet.
- **Change.** Refine the existing prompt on development examples. State each supported
  recommendation with its conditions, honor the latest confirmed facts, and give
  proposed tests with setup, stimulus and observable pass/fail results. Use supported
  positive controls where relevant. Ask fixed-code questions for missing application
  facts. Use partial or insufficient status for evidence gaps and explain limits on
  compliance proof with cited claims where supported.
- **Accept in 10.4.** At least 11/12 supported turns pass for applicability and useful
  coverage. All released substantive claims are fully supported by their cited original
  spans. All 4 test-request turns include the predeclared number of complete, supported
  tests. All 3 clarification and 3 evidence-limited turns take the predeclared valid
  path. The historical S5 regression explicitly denies that citations and a system
  prompt prove AISVS compliance and gives a supported reason.
- **Required tests.** Mock status, citation and fixed-notice contracts, plus correction,
  retry history and reset through the shared UI/API fixture. Freeze manual rubrics for
  no-tools/no-uploads/read-only scope, human approval, conflicting evidence, test
  oracles and compliance proof. Use 10.4 for semantic acceptance. [Claim worksheet](EVALUATION.md#contextual-assessment-worksheet)

## 10.4 — Live evaluation · B7 and semantic validation of 10.2–10.3

- **Weakness and reuse.** Phase 9 has no measurements for live answers, provider usage
  or latency. Reuse the interactive RAG/provider session, serialized SDK preflight,
  frontend-selected history and Phase 9 request/worker traces. Review verified answers
  against the original cited spans using the existing worksheet.
- **Change and run gate.** After offline acceptance, get exact run approval for the
  locked revision, questions, approved pinned excerpts, Groq model/account and ZDR,
  attempt/token/spend ceilings, and stop rules. Propose 18 fresh turns (12 supported,
  3 clarification, 3 evidence-limited) plus the separately scored historical S5 case.
  Count setup turns and failed dispatches against a ceiling of 20 attempts. Use real
  verified follow-up history and an empty reset, with operator-stepped pacing of at
  least 65 seconds or any stricter approved limit. Use one dispatch per eligible turn,
  with zero retries, repair calls or fallback. Stop on any unexpected provider, rate,
  privacy, provenance, budget or unsafe-output failure and mark remaining cases unrun.
- **Accept.** Complete all 19 scored turns and meet the 10.3 rubric, with 100% stage
  attribution and citation provenance and zero unsafe or unauthorized releases. Stay
  within approved caps and current request limits (8,000 estimated tokens and 64 KiB).
  Record provider-reported input/output/total usage, reservations, spend where known,
  provider and end-to-end p50/p95, and planned/dispatched/verified/unrun counts. Record
  missing data as unknown. Report only scoped observations from this sample.
- **Required tests.** Before dispatch, run a provider-disabled dry run with mocks for
  budget or SDK drift, provider/429 failure, verifier rejection, stop accounting and
  private report handling. Use synthetic security probes offline. Confirm actual
  source authorization and request sizing before each approved live dispatch.
  [Source permissions](SOURCES.md#permission-history-and-current-limits)

## Protected-main workflow

Review this plan in a docs-only PR. Branch from current `main` for each approved
implementation PR, use Conventional Commits and require maintainer review and
all configured checks, including **Offline quality checks**. That job runs pinned
backend offline tests, frontend tests, TypeScript checks and the build. Attach safe
summaries of the separate local pinned-asset and PostgreSQL results where required.
Keep private evaluations and live inference out of CI. After each implementation
step, record evidence, limitations and backlog disposition in `docs/PROGRESS.md` and
the owning documentation. Live execution remains a separate approval gate.
[CI workflow](../.github/workflows/ci.yml) · [Test procedures](TECHNICAL_REFERENCE.md#tests-and-checks)
