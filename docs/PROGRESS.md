# Project progress

## Current checkpoint

Phase 10 is the current independently approved **local development checkpoint**.
It merged on 2026-12-09 at `53603aca4ca87e58e01b317c97d910c1d2fc8f08` after the
required **Offline quality checks** passed for the approved PR commit. Public-service
readiness and comprehensive quality and security acceptance remain open. [Merged PR](https://github.com/Prashant2204/ai-security-rag-lab/pull/2) ·
[GitHub Actions](https://github.com/Prashant2204/ai-security-rag-lab/actions/runs/48192943098/job/147925191375) ·
[Final local checks](#independent-review-follow-up)

Current architecture, operations and permissions are owned by
[SYSTEM_DESIGN](SYSTEM_DESIGN.md), [TECHNICAL_REFERENCE](TECHNICAL_REFERENCE.md),
[SECURITY](SECURITY.md) and [SOURCES](SOURCES.md). All unresolved work and future
exploration is centralized in [BACKLOG](../BACKLOG.md).

### Historical Phase 7.5 local MVP checkpoint

Phase 7.5 received independent local portfolio MVP approval at `7afab22` on 2026-12-02.
Final independent review against `7bc4673` found no commit-blocking regressions and
passed **872 backend tests, no skips; 59 frontend tests; TypeScript/build checks** using
existing local assets, disposable PostgreSQL and mocked providers. These counts are from
that review, not a new test run during documentation consolidation.

The maintainer confirms later manual results demonstrated friendly insufficient-evidence
notices for greetings, apple pie, biryani and World Cup questions; cited security answers;
a German contextual follow-up after an educational injection example; and rate-limit
recovery. These limited observations supersede the review's initial missing-manual-evidence
statement, not the documented semantic, applicability, multilingual and security limits.
Methods, unsuccessful attempts and result qualifications are in [EVALUATION](EVALUATION.md).

## Milestones and decisions

| Date / milestone | Delivered scope and consequential decision | Commit / evidence |
| --- | --- | --- |
| 2026-11-26 — Foundation/ingestion | Local React/FastAPI foundation; manifest-approved PDFs, bounded extraction workers, immutable snapshots and section/control-aware chunking. Publication distinguishes pre-commit failure from post-commit durability uncertainty; source warnings are retained. | Ingestion milestone `3b68258`; original dated review/approval records at [7afab22](https://github.com/Prashant2204/ai-security-rag-lab/blob/7afab22/docs/PROGRESS.md) |
| 2026-11-26–27 — Embeddings/retrieval | Pinned local BGE CPU/FP32 with exact token guard, narrow AISVS TOC input view, complete-batch association checks, built-in memory store and frozen 40-question benchmark. No silent truncation or relabelling. | `03d44ca`; [retrieval evidence](EVALUATION.md#retrieval-benchmark-v1) |
| 2026-11-28 — Basic RAG/Phase 3.5 | One structured provider call with exact source/privacy/provenance checks. Model-copied quotations repeatedly failed; application-defined passage IDs/local reconstruction replaced that mechanism. All earlier failed runs retained, not overwritten by final success. | `6eeca5e`; [all Phase 3.5 runs](EVALUATION.md#phase-35--five-case-rag-evaluations) |
| 2026-11-28 — Phase 3 completion | Final five-case comparison released three cited answers and two abstentions, with 21 reconstructed citations, 13 supported claims and one wording qualification. This was local implementation approval, not general entailment/injection acceptance. | `6eeca5e`; exact historical records and source ledger preserved |
| 2026-11-29 — Persistence/API | Transactional corpus import/checksum migrations, separate database roles, exact SQL retrieval and one shared-resource FastAPI worker. Original snapshots remain independent citation references; no memory fallback. | `388aafa` |
| 2026-11-29–30 — Frontend/source publication | Bounded local UI, source evidence display and default-off private interactive opt-in. Three exact OWASP identities authorized; screenshot-specific release reviewed separately from corpus rights. | `058f11d`, publication readiness `ab0c073`/`a185c99`; [source ledger](SOURCES.md) |
| 2026-11-30 — Technical debt checkpoint | Shared fixtures/association/reference loading, explicit settings gate, isolated fixed-case observation, offline startup without a placeholder key and independent review. No new framework. | `fcebe64`; AGENTS simplification `1f54a40` |
| 2026-11-30 — Phase 6 contextual implementation | Added bounded ephemeral history, fixed clarification codes, application-fact/test instructions and private verifier reasons. Baseline four-call, seven-call first re-evaluation and four-call final run preserved. | `1039b08`; [contextual evaluation](EVALUATION.md#phase-6--contextual-advisor-evaluations) |
| 2026-11-30 — Phase 6 quality disposition | Real correction/history transport worked; generated applicability/test oracles remained mixed. Both later runs stopped at invalid reset output and did not dispatch S5. Final diagnostics identified `answer_needs_context_shape`; no discarded reply was reconstructed. Phase 6 closed as an implementation milestone with quality unresolved. | `1039b08`; safe-stop decisions retained in EVALUATION |
| 2026-11-30–12-01 — Phase 6.5 | Conversational routing/review experiments exposed intent errors and uncited transformations. Useful retained corrections: whole-span packing, context continuity after failures, larger bounded memory, specific incomplete-output errors, language-aware evidence instructions and content-free diagnostics. | `b2fec8d`; [behaviour/operational evidence](EVALUATION.md#phase-65-through-phase-75--behaviour-and-operational-evidence) |
| 2026-12-01 — Phase 7.1 corpus | NCSC/NIST local-only pilot; source-specific token-fit budgets and NIST action-row recognition. Derived manifest counts replaced fixed corpus cardinality. Final corpus five PDFs/912 chunks; 211 genuine NIST rows, 195 complete in one chunk. | `7bc4673`; [pilot and corrections](EVALUATION.md#phase-71-local-corpus-pilot) |
| 2026-12-01 — Phase 7.2 retrieval | Existing dense/BM25 reciprocal-rank fusion plus exact metadata-ID priority selected on development/pilot data. Held-out MRR initially decreased; labels/reports and genuine/equivalent-evidence miss distinctions were preserved. | `7bc4673`; [policy evidence](EVALUATION.md#phase-72-retrieval-evaluation-and-improvement) |
| 2026-12-01 — Phase 7.3/7.4 | Six-question live baseline and incomplete corrected repeat exposed scope/reference-list/approval/status failures. Identifier retention/reference demotion improved offline ranking; generated scope remained imperfect. Fallible conversational approval was removed and fixed response codes tried. No broader acceptance declared. | `7bc4673`; [live comparison](EVALUATION.md#phase-73-live-answer-evaluation-and-corrected-repeat) |
| 2026-12-01–02 — Phase 7.5 | Four-mode natural conversation/general/security/refusal experiment failed live scope handling despite prompt corrections. Product direction narrowed to security knowledge; removed router, general/free-refusal output, search hints and two-call accounting. | `7afab22` |
| 2026-12-02 — Operational corrections | Actual 429s with positive token balances exposed ignored token-reset timing; fixed longer-header cooldown. Added content-free provider-400 categories. Scoped interactive candidates to existing authorized identities and made assistant history data-only without exempting privacy. | `7afab22`; [confirmed diagnostic findings](EVALUATION.md#phase-74-and-phase-75-single-call-consolidation) |
| 2026-12-02 — Final local MVP checkpoint | Review found no commit-blocking regressions; scoped manual observations and offline counts recorded above. Model, database, embeddings, independent verifier and source permissions retained. Public-service acceptance remains outside this checkpoint. | `7afab22`, parent `7bc4673` |

The final frozen full-corpus retrieval record reports held-out Hit@5 93.33%, MRR@5
0.6333 (below the historical 0.75 target) and 100% returned-result provenance. Those
are source-label ranking metrics, not final scoped interactive quality measurements.
[EVALUATION](EVALUATION.md) owns corpus/policy-specific comparisons and annotation caveats.

## Documentation consolidation — 2026-12-02

Approved documentation-only consolidation replaces completed plans and parallel status/
TODO narratives with ten maintained Markdown files. Current setup/database/private
inference instructions are in TECHNICAL_REFERENCE; source/license/screenshot records in
SOURCES; methods, failed experiments, run outcomes and artifact maps in EVALUATION;
unresolved work only in BACKLOG. The skills/progressive-context item is future exploration,
not approved implementation. GraphRAG/knowledge graph exploration also remains explicitly
recorded as future-only B11, preserving the longer-term vision. No skill, application,
dependency or evaluation artifact changed.

Historical documentation is preserved through immutable [commit 7afab22](https://github.com/Prashant2204/ai-security-rag-lab/tree/7afab22).
Its detailed approval/preparation language describes prior scopes and does not override
current explicit permissions. Private reports/before snapshots remain outside Git and are
not replaced by this summary. No new live inference, model tests, commits or pushes were
performed for this documentation change. Final validation checked ten maintained documents,
all local links/media/anchors and immutable historical targets with no broken references;
812 protected non-document/evidence hashes were unchanged. Screenshot notice blocks and
all 13 exact Phase 3.5/6 input rows were checked for preservation. External provider/legal
URLs were retained without a fresh network or legal/account audit.

Recorded [B12 — Knowledge Corpus Expansion and Source Authorization](../BACKLOG.md#b12--knowledge-corpus-expansion-and-source-authorization)
for future corpus expansion and permission reviews for new sources.

## Private interactive source authorization — 2026-12-02

The maintainer reconfirmed Global ZDR and approved eligible excerpts from the pinned
NCSC Guidelines v1.0 and NIST AI 600-1 (July 2024) for ongoing private Groq inference.
The [source ledger](SOURCES.md) records the license review and scope. Manual testing
found that the NIST page 3 contact block triggered the email filter during evidence
validation. Interactive candidate selection and the independent pre-transmission check
now exclude that exact chunk alongside two NCSC branding chunks. The previously
rejected NIST question passed offline evidence validation, with four NIST passages
packed for generation. All five documents remain eligible, with 909 interactive chunks
and all 912 chunks retained for offline retrieval.

The maintainer confirmed that all three manual verification questions returned answers
without safety rejections, with direct NIST and NCSC citations. Cross-framework
retrieval and answer quality remain limited.

## Phase 7.6 — English retrieval and context

The current question leads retrieval, with at most one fitting confirmed user turn
for dependent follow-ups. Identified reference-only sections rank below guidance
outside explicit reference lookups. The 909-chunk comparison recovered two known
history-displaced results and improved fresh English complete packed coverage from
8/13 to 9/13. The original benchmarks and legitimate PR-bot coverage held steady.
Fresh quality targets and the original held-out MRR target remain open.

Review follow-up covered dependent transformations and declarative corrections
with regression tests. Contextual retrieval now declares its tokenizer requirement
and uses the existing retrieval error for backends that lack it.

Four lightweight lexical trials did not add complete packed coverage. The pinned
BGE model stays in use. Multilingual optimization and alternative embeddings are
deferred to production preparation. See the [Phase 7.6 evaluation](EVALUATION.md#phase-76--english-retrieval-and-context)
for the comparison, resource observations and remaining gaps.

## Phase 9.1 — Evaluation baseline

Froze 14 private, source-first cases and reproduced rankings and packing across
two offline runs. The interactive-scope holdout had complete packed evidence for
four of seven supported cases. Both frozen benchmark files retained their original
digests. See the [baseline method and results](EVALUATION.md#phase-91--offline-advisor-baseline).

Backend verification with the pinned local assets and outbound sockets denied
passed 858 tests, with 43 PostgreSQL-dependent tests skipped because Docker Desktop
was paused. The frontend passed 59 tests, type checking and the build. No live
provider calls were made. The maintainer accepted this offline checkpoint.

## Phase 9.2 — Request tracing and observability

The [development diagnostics](TECHNICAL_REFERENCE.md#content-free-development-diagnostics)
join terminal HTTP outcomes to worker stage timings with a server-generated ID.
Synthetic tests covered early rejections, verifier failures, log privacy and
late completion after HTTP timeout or cancellation. The Phase 9.1 retrieval misses
and PostgreSQL verification gap remain open.

Four alternating local comparisons with INFO logs captured in memory measured
paired median p50 increases of 0.019 ms for early rejections and 0.051 ms for
mocked successes. The runs used 1,400 rejections and 720 successes per version.
The backend passed 868 tests with 43 PostgreSQL-dependent skips. The frontend passed
59 tests, type checking and build. The maintainer accepted Phase 9.2.

## Phase 9.3 — Offline CI gate

Added one GitHub Actions job using the existing pins and a shared synthetic
contract for follow-up, correction and reset. The [test procedure](TECHNICAL_REFERENCE.md#tests-and-checks)
distinguishes required synthetic checks from local asset and evaluation runs.

The clean local export passed 854 backend and 59 frontend tests, plus type
checking and build. The 58 expected backend skips comprised 42 PostgreSQL-only
checks, 13 BGE-only checks, two tokenizer checks and one requiring PostgreSQL
and BGE. Deliberate backend and frontend failures, and unexpected test and
collection skips, returned nonzero.

At this checkpoint the pinned-asset run passed 869 backend tests and skipped 43
PostgreSQL checks because Docker Desktop was paused. Hosted checks and merge
enforcement were pending at that checkpoint. See the [current checkpoint](#current-checkpoint)
for the subsequent hosted result.

## Phase 9 review follow-up

The evaluator now requires exact guardrail stage and code matches, fingerprints
working application sources and runtime pins, and shares the serving search
exclusions and outbound evidence checks. The offline gate exits with status 5
when no test executes.

The full backend suite passed 919 tests with zero skips, including all 43
PostgreSQL checks. The clean synthetic gate passed 861 tests with 58 expected
skips. The SQL-to-memory comparison matched all 28 scope/case combinations and
all 40 frozen retrieval-v1 cases. The three held-out coverage misses remain.

The focused re-review passed 217 targeted tests and independently reproduced
PostgreSQL parity. The maintainer approved Phase 9 after that review.

## Phase 10.1 — Retrieval quality evidence

The maintainer accepted the completed experiment on 2026-12-08. The fresh holdout
showed no improvement, and the baseline left too little room to reach the original
gain target. The Phase 9 ranking policy stays in service. [Phase 10.1 evaluation](EVALUATION.md#phase-101--retrieval-quality-decision)

The full backend suite passed 919 tests with zero skips, and the frontend passed
59 tests, type checking and build. B4 remains open.

## Phase 10.2 — Local guardrail changes

Explicit bold classification labels and released citation metadata now use the
existing privacy checks. A narrow, complete defensive question form passes the
instruction matcher while retaining privacy validation. The offline fixture gates
passed, and the Phase 9 replay matched the archived results. Broader security
validation remains in B6. [Phase 10.2 evaluation](EVALUATION.md#phase-102--security-and-guardrails)

Local checks passed with 943 full backend tests and zero skips, 885 synthetic
tests with 58 expected asset/database skips, and 59 frontend tests plus type
checking and build.

The maintainer accepted Phase 10.2 as an offline security checkpoint.

## Phase 10.3 — Offline answer-quality checkpoint

Evaluated a system prompt revision for applicable controls, complete deliverables,
whole-claim citations, grounded tests, clarification and evidence-gap decisions.
The locked comparison preserved the offline results, including the independent
retrieval holdout. Three new mocked contract cases passed with both prompts.
[Phase 10.3 evaluation](EVALUATION.md#phase-103--offline-answer-quality-checks)

Local checks passed with 946 full backend tests and zero skips, 888 synthetic
tests with 58 expected asset/database skips, and 59 frontend tests plus type
checking and build.

The maintainer accepted Phase 10.3 as an offline implementation checkpoint.

## Phase 10.4 — Live evaluation and final assessment — 2026-12-09

The scored evaluation and matched replay completed within the approved Free plan
limit. The answer-quality gate failed, and the matched case scored the same on
both prompts. Restored the pre-10.3 system prompt, retained the Phase 10.2
guardrails and the three mocked contract tests, and verified the Phase 10.2
application fingerprint. The candidate prompt and all original results and
failures remain in the private evidence archive. The Phase 9 retrieval policy
remains in service. [Live results and decision](EVALUATION.md#phase-104--live-results-and-phase-10-decision)

### Independent review follow-up

Optional PDF page labels containing only safe whitespace no longer reject an
answer. The combined citation metadata scan still checks for private data and
unsafe Unicode when repeated metadata exceeds the input length limit. Seven new
cases cover blank labels, unsafe labels, repeated metadata and privacy patterns
split over adjacent metadata fields.

| Final local check | Result |
| --- | --- |
| Full backend suite with pinned local models and disposable PostgreSQL | 953 passed, zero skips |
| Network-denied backend CI suite (`--offline-ci`) | 895 passed, 58 expected asset or database skips |
| Focused citation, RAG and API security suites | 364 passed, one expected tokenizer skip |
| Frontend (`npm test`, `npm run build`) | 59 tests passed, TypeScript and build passed |
| Archived evidence and benchmark integrity | 800 existing files matched their starting SHA-256 digests |

An initial full-suite run had one fixture failure because an empty environment
override masked the fixture's synthetic key. The loopback-only rerun passed with
that override removed and live inference disabled. The independent re-review passed
all 93 focused tests and approved the corrections included in the merged PR.
