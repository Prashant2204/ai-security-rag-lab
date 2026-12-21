# Project progress

## Current checkpoint

[v0.1.0](https://github.com/Prashant2204/ai-security-rag-lab/tree/v0.1.0)
completed the Phase 0–13 roadmap on 2026-12-11 as an independently reviewed
local MVP. PR #6 merged the approved candidate `1c53392` into `main`, preserving
all 15 Phase 13 commits. The annotated tag points to
`1aee0558f8046a5eb07f18de11a5eb77f4a3dd89`, where post-merge **Offline quality
checks** passed. [Merged PR](https://github.com/Prashant2204/ai-security-rag-lab/pull/6) ·
[Post-merge CI](https://github.com/Prashant2204/ai-security-rag-lab/actions/runs/48841448435/job/150203372741) ·
[Acceptance evidence](EVALUATION.md#phase-135--final-local-closeout-verification)

The 2026-12-12 [post-release maintenance checkpoint](#post-release-maintenance)
reached `c296cf4` on `main` and passed the required Ubuntu
offline checks. Public-service readiness and comprehensive quality and security
acceptance remain open.
[Post-merge Ubuntu CI](https://github.com/Prashant2204/ai-security-rag-lab/actions/runs/48896897688) ·
[Security boundaries and limitations](SECURITY.md)

The maintainer approved the independent Phase 14 review and both findings are
closed locally. Publication awaits authorization.
[Phase 14.5 handoff](#phase-145--independent-review-handoff)

P1 serializer maintenance merged on 2026-12-20 at `ae2b5a5`. PR #15 merged
the combined P2/P3 model-stack maintenance at `8196598` that day after
the local dependency, retrieval and hosted checks passed. Post-merge CI
passed for both releases. On 2026-12-21, a local isolated release rehearsal
verified P2/P3, rollback to P1 and P2/P3 restoration with their matching
retained corpora, disabled-generation readiness and synthetic Chrome smoke.
[P1 merge](https://github.com/Prashant2204/ai-security-rag-lab/pull/14) ·
[P2/P3 merge](https://github.com/Prashant2204/ai-security-rag-lab/pull/15) ·
[Model-stack verification](EVALUATION.md#p2p3-model-stack-maintenance-verification) ·
[Release rehearsal](EVALUATION.md#p2p3-release-and-rollback-rehearsal) ·
[Residual advisory tracking](../BACKLOG.md#b18--dependency-advisory-maintenance)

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

### Historical Phase 10–12 checkpoints

Phase 10 was an independently approved **local development checkpoint**.
It merged on 2026-12-09 at `53603aca4ca87e58e01b317c97d910c1d2fc8f08` after the
required **Offline quality checks** passed for the approved PR commit.
[Merged PR](https://github.com/Prashant2204/ai-security-rag-lab/pull/2) ·
[GitHub Actions](https://github.com/Prashant2204/ai-security-rag-lab/actions/runs/48192943098/job/147925191375) ·
[Final local checks](#independent-review-follow-up)

Phase 11 experiments are closed. Independent review approved the optimization
changes and their offline regression results.
[Phase 11 closeout](#phase-11-closeout)

Phase 12 merged on 2026-12-10 at `c40c3910ffdb1c3fd4ebd4e5b4c1d67e7ceae6af`.
The Judge remains an offline experimental evaluator and
independent human adjudication remains outstanding. The verification skill is
available. Phase 12.3 is closed with the local dashboard and deterministic
Performance Analyst. Phase 12.4 is closed with the offline LangGraph experiment
and the scoped EU LangSmith pilot. Phase 12.5 is closed with offline integration
verification and user-reported manual functional acceptance. The local Phase 12
candidate passed final review and fresh local checkout verification.
[Judge closeout](#phase-122-closeout) · [Phase 12.3 closeout](#phase-123-closeout) ·
[Phase 12.4 closeout](#phase-124--langgraph-and-langsmith-experiments) ·
[Phase 12 final verification](#phase-12-final-review-handoff)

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

## Phase 11.1 — Offline performance baseline — 2026-12-09

Established the merged application's baseline with **96 warm requests**, **three
cold-process trials** and zero live provider calls. All **188** frozen case/scope
comparisons and **20** guardrail outcomes matched the archives. All **128**
worker-started requests joined their HTTP traces. The separate boundary rejection
also produced its HTTP trace. The private runner and measured token, latency, CPU,
memory and SQL results are in [EVALUATION](EVALUATION.md#phase-111--merged-application-performance-baseline).

The socket-denied backend suite passed **895 tests**, with **58 expected asset or
database fixture skips**. The first sandboxed sweep had seven PDF extraction failures
because `/bin/ps` could not sample worker memory. The rerun with the process monitor
available passed while retaining the suite's network restrictions.

The baseline adds no production code changes. Repeated sizing in packing is the
first candidate for Phase 11.2. The slow first cold startup remains unattributed.
The maintainer approved Phase 11.1 and authorized Phase 11.2.

## Phase 11.2 — Request sizing and cooldown — 2026-12-09

Packing now reuses fixed system and envelope sizing within a turn and bounded
static schema serialization across turns. Preflight rejects an already-active
provider cooldown before retrieval and packing. The SDK still checks the actual
serialized budget and final admission. Readiness and retrieval retain their
separate corpus checks. [Operator behavior](TECHNICAL_REFERENCE.md#cooldown-and-safe-failures)

The paired local run reduced packing p95 by **42.6%** across **96 warm requests
per variant**. All paired outbound bytes and budgets, **188** frozen ranking and
packing results, and **20** guardrail outcomes matched. The cooldown tests
confirmed zero retrievals and zero dispatches for an already-active cooldown.
The loopback-only backend suite passed **957 tests** with pinned assets and
disposable PostgreSQL. The socket-denied suite passed **899 tests** with **58**
expected fixture skips. [Measurements and limitations](EVALUATION.md#phase-112--request-sizing-and-cooldown)

The maintainer approved Phase 11.2 and authorized Phase 11.3.

## Phase 11.3 — Compact interactive payload — 2026-12-09

Compact JSON reduced median estimated input from **2,398.5 to 2,340.5 tokens**
(**2.4%**), with identical decoded requests and **188/188** frozen retrieval and
packing comparisons. The experiment fell short of the **10%** target. The isolated probes for
prompt, history, schema and evidence changes remain unshipped. Packing p95 was
**27.69 ms**, compared with **25.47 ms** on the fresh Phase 11.2 replay and
**44.48 ms** before Phase 11.2. [Measurements and decisions](EVALUATION.md#phase-113--compact-interactive-payload)

The loopback-only backend suite passed **959 tests** with pinned assets and
disposable PostgreSQL. The socket-denied suite passed **901 tests** with **58**
expected fixture skips. All **20** archived guardrail outcomes matched and both
cooldown tests passed. One citation regression's test budget was recalculated
from the packed fixture because the old fixed test cap admitted all spans with
compact JSON. The regression continues to verify rejection of omitted citations.

The six-pair quality comparison passed its mock preflight and made zero live
provider calls during preflight. The maintainer then approved the live comparison.

### Phase 11.3 live gate — 2026-12-09

Stopped after **2/12 dispatches** when the application withheld the compact S01
answer for an uncited claim. The spaced S01 answer passed citation verification,
but its browser test was only partially supported. The remaining ten dispatches
were left unrun. Restored spaced JSON and verified the exact Phase 11.2 production
fingerprint. The compact experiment and its offline results remain archived.
[Live results and decision](EVALUATION.md#live-outcome-and-decision)

After restoration, the socket-denied backend suite passed **899 tests** with
**58 expected fixture skips**.

The maintainer approved the Phase 11.3 rollback and the isolated caching experiment.

## Phase 11.4 — Local exact cache experiment — 2026-12-09

Compared no cache, bounded Python and temporary Redis with synthetic pages and
mocked generation. Both embedding caches avoided **72/96** encoder calls. Both
exact-response caches avoided **36/96** mock dispatches, with slower overall median
latency in this majority-miss workload. All **480** measured answers matched the
uncached results. Both caches passed **16** cache-specific controls. The
socket-denied guardrail and cooldown slice passed **22** tests.

Separate process tests confirmed that Redis preserved both cache entries across
a backend restart. Restarting Redis cleared both. The temporary container was
removed. The production fingerprint matches the restored Phase 11.2 application.
The maintainer reviewed the experiment and approved Python query embedding caching.
[Experiment measurements and limitations](EVALUATION.md#phase-114--local-exact-cache-experiment)

### Serving query embedding cache — 2026-12-09

Enabled a **128-entry**, **60-second** process-local query vector cache for the API
worker. The paired 96-request replay reduced encoder calls from **96 to 20** and
retrieval p50 from **60.02 ms to 39.24 ms**. All outbound body digests, request
budgets, and **188** frozen ranking and packing comparisons matched. Each measured
turn still used one mocked generation dispatch. The Redis experiment showed shared
reuse across processes. The single-worker deployment retains its in-process cache.
[Paired measurements and Redis decision](EVALUATION.md#phase-114--serving-query-embedding-cache)

The pinned-asset backend suite passed **966 tests** with disposable PostgreSQL.
The socket-denied suite passed **902 tests** with **64 expected fixture skips**.
All **20** archived guardrail outcomes matched and both cooldown tests passed.
The maintainer approved the embedding cache and authorized offline model
comparison preparation.

### Offline model comparison preflight — 2026-12-09

Prepared a ten-pair GPT-OSS-120B and GPT-OSS-20B comparison on Groq Free. The
offline SDK requests differed only in model ID. All **10** nominated evidence
groups were packed in both arms. The **20** mock requests reserved an estimated
**91,064** tokens in total. Both arms passed the same seven targeted mock safety
probes. All **20** archived guardrail outcomes matched and two cooldown tests
passed. The existing privacy guard withheld three additional narrow NIST inputs
with zero dispatches on either arm.

The proposed deterministic rule matches six authored standalone AISVS lookups
and **0/57** archived questions before evidence checks. Production code and
live admission were unchanged. The maintainer then approved the live comparison.
[Paired plan, acceptance criteria and measurements](EVALUATION.md#phase-114--offline-model-comparison-preflight)

### Approved live model comparison — 2026-12-09

Stopped after **3/20 dispatches**. After Groq returned HTTP 200 on the 20B
browser output-control case, the application withheld the answer for a citation
outside the sent passages. The single completed lookup pair had equivalent,
fully supported answers. 20B had **16.2% lower SDK latency** on that pair and
used **75 fewer completion tokens**. The six-pair latency and case-level
quality gates remain unestablished. All three live traces joined, and **22**
targeted offline regression tests passed.

The routing rule matched **0/72** distinct archived questions across four
sets. The application's content-free diagnostics cannot quantify its reach
in regular traffic. Retain the single 120B call. The approved experiment is
closed and production routing and live admission remain unchanged.
[Live results and decision](EVALUATION.md#approved-live-model-comparison--2026-12-09)

## Phase 11 closeout

The maintainer approved retaining GPT-OSS-120B as the single serving model.
The production fingerprint matches the approved embedding-cache checkpoint.
The changes for review retain only static sizing reuse, early cooldown with
final admission, and the worker's bounded exact query vector cache. Spaced
model-facing JSON and the original prompt, schema, history and evidence are
preserved. The two live experiments and isolated cache experiment are closed.
[Acceptance gates and preserved results](EVALUATION.md#phase-11-closeout)

The Phase 11 review on `codex/phase-11-1-baseline` against base `c055c87`
covered six backend production files, their tests, the corrected
Vite proxy smoke fixture and the synchronized documentation and backlog. The
full backend suite passed **966** tests with zero skips. Local CI mode passed
**902** with **64** expected skips. The frontend passed **59** tests and built
successfully. All six loopback proxy smoke checks passed after the fixture
correction. The final **96-request** mock replay matched all paired outbound
digests and budgets and all **188** frozen case/scope results. Independent
review approved the changes. The two documentation follow-ups clarify
[SDK budget parity](TECHNICAL_REFERENCE.md#generation-tokenizer-and-request-sizing)
and [cache benchmark source states](EVALUATION.md#phase-114--serving-query-embedding-cache).
Merge remains subject to the [required GitHub check](TECHNICAL_REFERENCE.md#required-offline-checks).

## Phase 12.1 · Offline evaluation foundations

Added a private review-packet builder and an offline scorer for frozen reviewer
references and recorded judge assessments. Added an aggregate projection over the
existing HTTP and worker traces. All code runs outside the serving path with the
existing dependencies. [Evaluation contracts and replay results](EVALUATION.md#phase-121--offline-evaluation-foundations)

The socket-denied suite passed **926** tests with **64** expected skips. The full
backend suite passed **990** tests with pinned assets and disposable localhost
PostgreSQL. All **20** guardrail outcomes and both cooldown probes passed. The frontend
passed **59** tests and built successfully. The Phase 11 replay matched all **188**
frozen case/scope comparisons and **96** warm request digests. Both the tests and
replay used zero live LLM calls. Model calibration, analytics, LangGraph, LangSmith
and skills remain later approval gates.

## Phase 12.2 · Judge calibration preparation

Froze five development packets and 24 synthetic holdout packets with 60 substantive
claims. Reused the Phase 12.1 verifier and scorer. The offline preflight reproduced
the lock byte for byte, and the 61 targeted tests passed. The holdout reserves an
estimated **43,983 tokens** on the locked GPT-OSS-120B requests. There were zero
live LLM calls. Reviewer adjudication and separate live approval were pending
at this checkpoint. The [approved live calibration](#phase-122--scoped-live-v2-calibration)
ran later.
[Rubric, budget and private evidence](EVALUATION.md#phase-122--judge-calibration-preparation)

The approved harness recommendations are sequenced in the
[Phase 13 roadmap](#phase-13--final-local-development-roadmap).

## Phase 12.2 v2 · Review findings addressed

Preserved v1 and froze v2 with two additional holdout cases and more discriminating
Judge gates. The 26-case holdout has 62 claims and reserves an estimated 51,954 tokens.
The socket-denied preflight accepted the scripted reference and rejected all 12
negative-control batches. All 61 targeted tests passed. The v1 lock and Advisor
serving fingerprint matched, and zero live calls occurred. Separate live approval
was pending at this checkpoint and was later granted for the
[scoped v2 calibration](#phase-122--scoped-live-v2-calibration). Independent human
adjudication remains outstanding. [Phase 12.2 v2 evidence](EVALUATION.md#phase-122--revised-v2-review-candidate)

## Phase 12.2 · Scoped live v2 calibration

The approved experiment completed 26/26 valid assessments with no retries or
unexpected stops. Against the provisional author reference, it matched 60/62 claim
labels but missed one critical applicability control and failed the overall
calibration gates. It used 43,166 provider-reported tokens on the existing Groq Free
and Global ZDR settings. Independent human adjudication remains outstanding. The
frozen references and Advisor serving fingerprint matched. The run is closed.
[Live evidence and failed gates](EVALUATION.md#phase-122--scoped-live-v2-calibration)

## Phase 12.2 closeout

Kept the frozen references and live calibration artifacts intact. Retained the
Judge for offline experiments and deferred further calibration and live Advisor
integration to [B14](../BACKLOG.md#b14--judge-calibration-and-advisor-integration).
Independent human adjudication remains outstanding. The single-call Advisor
boundary remains in place. [Evaluation closeout](EVALUATION.md#phase-122-closeout)

Added the [offline RAG verification skill](../.agents/skills/offline-rag-verification/SKILL.md)
as a thin entry point to existing checks. The skill frontmatter and all six runbook
links validated. The targeted socket-denied suite passed 61 tests, the v2 preflight
reproduced its lock, and the recorded assessment replay matched all frozen gate
outcomes. The two lock digests and three live artifact digests stayed unchanged.
The Phase 12.3 input smoke projected all 96 archived warm mock trace pairs and
preserved unknown reported usage. Phase 12.3 can start from that projection and
deterministic analytics after approval.

## Phase 12.3 · Deterministic analytics dashboard

Added the separate `/analytics` view with fixed, validated cohort snapshots and
explicit unavailable states. The one-call Advisor and its content-free question
diagnostics remain in place. The dashboard reads outside the Advisor worker.
[Runbook](TECHNICAL_REFERENCE.md#analytics-dashboard) ·
[Evaluation and browser results](EVALUATION.md#phase-123--deterministic-analytics-verification)

### Performance Analyst

The analytics panel now supports a deterministic chat for a selected snapshot.
The experimental Groq adapter uses a synthetic transport to exercise
prioritized investigations and checked comparisons. The Advisor still performs
one evidence-bound model call per eligible turn. Live Analyst work remains
tracked in [B15](../BACKLOG.md#b15--performance-analyst-live-pilot).
[Verification](EVALUATION.md#phase-123--performance-analyst-verification)

The isolated frozen-v1 pilot completed eight approved live requests and four
local controls. Three usefulness scores improved, and two contextual misses
failed the overall gate. The ledger and frozen references are preserved.
[Live pilot results](EVALUATION.md#frozen-v1-live-analyst-pilot)

### Phase 12.3 closeout

The deterministic Analyst remains the serving default. The AI component stays
available for offline experimentation, with follow-up work in
[B15](../BACKLOG.md#b15--performance-analyst-live-pilot). Offline replay and
browser verification passed. The dashboard and single-call Advisor provide the
baseline for the separately scoped Phase 12.4 experiments.
[Closeout checks](EVALUATION.md#phase-123-closeout) ·
[Phase 12.4 scope](#phase-124--langgraph-and-langsmith-experiments)

## Phase 12.4 · LangGraph and LangSmith experiments

Closed on 2026-12-10. LangGraph matched direct Python on all 12 fixtures with
1.62 ms added warm p95 against the 10 ms target. The serving import boundary
passed, including the deliberate violation control. Direct Python remains the
routine evaluation path. [LangGraph measurements](EVALUATION.md#phase-124--offline-langgraph-experiment)

The EU LangSmith pilot verified all 12 trace trees and 56 run records with
14-day Base retention. The maintained LangSmith skills are installed locally,
and the preflight migration to v2 project and rule reads passed offline.
Automatic Advisor tracing remains disabled.
[Hosted results](EVALUATION.md#phase-124--hosted-langsmith-experiment) ·
[Installed skills](TECHNICAL_REFERENCE.md#offline-langsmith-tracing-rehearsal) ·
[API migration](EVALUATION.md#langsmith-api-migration)

The per-trace retention gap blocks further hosted exports. Phase 12.5 can build
on the local skill workflows and preserved experiment evidence.
[Backlog B16](../BACKLOG.md#b16--langsmith-per-trace-retention-verification) ·
[Phase 12.5 scope](EVALUATION.md#phase-125--skills-trial-and-integration-verification)

## Phase 12.5 · Closeout

The two recorded Judge walkthroughs reached the same verdict through the
runbook and the skill. Both routing controls behaved as expected in the same
shared chat. The offline suites, build, real-browser smoke and corpus-backed
loopback checks passed, including the deliberate browser failure control. The
resume audit confirmed the frozen evidence and serving boundary sources and
reused the completed checks. The user's manual functional checks covered the
Advisor, sampled citation support, dashboard, Analyst and LangSmith isolation.
Follow-up findings are in the existing Advisor and Analyst backlog entries.
See the [final review and fresh-checkout record](#phase-12-final-review-handoff).
[Verification record](EVALUATION.md#phase-125--skills-trial-and-integration-verification) ·
[Manual acceptance and limits](EVALUATION.md#manual-user-acceptance-and-phase-125-closeout)

### Advisor keyboard submission

The Advisor composer routes Enter through the existing Send form and keeps
Shift+Enter for line breaks. The frontend passed 62 tests and built successfully.
Mock-backed Chrome verified keyboard submission, blank and pending request
handling, and the Send button with zero external page requests.

### Advisor input relevance

Retrieval now defaults to the current question and adds an earlier confirmed user turn
only when it detects a follow-up cue. Bounded generation context and corrections remain
available. Questions containing only punctuation and whitespace return 422 before
retrieval. The Advisor prompt asks for abstention on meaningless or unidentifiable requests.

The targeted offline suite passed 326 tests with two expected asset skips. On the frozen
Phase 9.1 cases, interactive holdout Hit@5 and complete packing improved from 4/7 to 5/7
because the dependent follow-up H06 recovered its evidence at rank one. Development
results were unchanged. The reported two-line input used question-only retrieval with and
without synthetic history. Mock abstention verifies the response contract.
[Baseline procedure](EVALUATION.md#phase-91--offline-advisor-baseline)

The maintainer reported that all five manual Advisor input relevance checks passed.
This records the reported functional result. Individual prompts and outcomes were
unavailable for this record.

### Phase 12 final review handoff

Review the local Phase 12 worktree, including the untracked implementation files,
against the Phase 11 baseline `42d9c5f`. Reuse the recorded integration and manual
acceptance evidence, plus the keyboard and input relevance checks above. The review
follow-up protected the frozen LangSmith capture from overwrite and qualified the
historical Judge preflight instructions. Private artifacts and dashboard snapshots
remain in ignored local paths.
[Integration evidence](EVALUATION.md#integration-checks-before-manual-acceptance) ·
[LangSmith capture procedure](TECHNICAL_REFERENCE.md#offline-langsmith-tracing-rehearsal) ·
[Offline RAG verification skill](../.agents/skills/offline-rag-verification/SKILL.md)

Live operations had no published snapshot at the Phase 12 handoff. Automatic
publication was deferred to [Phase 13.2](#phase-132--automatic-live-operations-publication).

The approved candidate was verified in a fresh local checkout from `42d9c5f`,
including all 27 untracked source files. README setup installed the pinned
dependencies, read the five approved PDFs in place, verified the BGE assets and
generation tokenizer, and imported 912 chunks into a separate PostgreSQL database.
Preflight found no overflowing chunks. The loopback proxy passed the readiness
and disabled-inference checks. The analytics API reported all three cohorts
missing on first start, as expected for a checkout with no published snapshots.

The backend offline gate passed **993 tests** with **64 expected asset/database
skips**. All **62 frontend tests** and the TypeScript/Vite build passed. The mock
Chrome smoke passed with zero external page requests and **2.89 ms** snapshot
read p95 over 30 requests. No provider inference ran.

## Phase 13 — Final local development roadmap

Approved 2026-12-11. Phase 13 closes the local development roadmap with reproducible
onboarding, automatic operations snapshots and continuous offline verification.
[B13](../BACKLOG.md#b13--phase-13-development-harness-safeguards) and
[B17](../BACKLOG.md#b17--phase-13-live-operations-snapshot-publication) are required.
The backlog owns optional improvements and future research. Keep the local-first,
free-tier setup, approved corpus scope and separate approval for live inference or
hosted exports.

| Subphase | Acceptance criteria |
| --- | --- |
| 13.1 — Reproducible onboarding and local workflow | From fresh checkouts, run pinned installs and synthetic offline verification, including the browser fixture for Advisor citation/reset, dashboard/Analyst agreement and missing data. With separately supplied approved assets, prepare and import the corpus, start the normal loopback app, and pass the proxy smoke with health and readiness available and generation disabled. Record the platform and versions. |
| 13.2 — Automatic Live operations publication | Start a bounded companion publisher from the normal local backend launcher. Reuse trace validation, aggregation and atomic publication outside the Advisor request path. In offline verification, valid events appear in Live operations within five seconds and missing measurements remain explicit. Cover late events, duplicates, limits, restart and failed publication. Preserve the last good snapshot on failure and leave the Mock and Historical snapshots byte-for-byte intact. |
| 13.3 — Continuous evaluation and reusable evidence | Generate a revision-bound summary from the existing deterministic checks on PRs and pushes to `main`. Include modes, counts, skip reasons, applicable digests and unresolved findings. Verify a deliberate regression is caught. Document local pinned-asset and recorded-assessment replay. Keep private inputs local and semantic review distinct from automated fixture checks. |
| 13.4 — Security scanning | Check existing repository capabilities. Scan tracked PR changes for secrets and report advisories against the Python pins and npm lockfile. Detect a synthetic canary without logging its value, distinguish incomplete scans, and triage the baseline before any separately approved change to required checks. |
| 13.5 — Final local closeout | Repeat the clean-checkout paths against one reviewed revision and verify publication and evidence end to end. Warm Advisor p95 stays within 10% of a paired 96-request mock baseline, added backend peak RSS stays at or below 64 MiB, and dashboard p95 stays at or below 100 ms over 30 proxy reads. Close B13/B17 against their evidence and record residual limitations. |

### Historical plans

Phase 10 needed an advance plan for blind holdout selection, locked acceptance
gates and the separately approved live run. Phase 12 needed one for sequencing
Judge calibration, dashboard work, isolated experiments and the skills trial.
Other phases used the milestone and evaluation records directly. For future
work, keep approved scope and decisions here, protocols and results in
[EVALUATION](EVALUATION.md), current commands in [TECHNICAL_REFERENCE](TECHNICAL_REFERENCE.md)
and unresolved work in [BACKLOG](../BACKLOG.md).

The original plans are preserved byte-for-byte at the merged Phase 12 revision.
The evaluation record carries their criteria and historical results.
[Phase 10 plan](https://github.com/Prashant2204/ai-security-rag-lab/blob/c40c3910ffdb1c3fd4ebd4e5b4c1d67e7ceae6af/docs/PHASE_10_PLAN.md) ·
[Phase 12 plan](https://github.com/Prashant2204/ai-security-rag-lab/blob/c40c3910ffdb1c3fd4ebd4e5b4c1d67e7ceae6af/docs/PHASE_12_PLAN.md)

## Phase 13.1 — Reproducible onboarding and local workflow

Completed 2026-12-11. The README routes developers to synthetic verification or
the corpus-backed app through one pinned dependency install. The technical
reference owns browser setup and the corpus preparation checklist. The browser
runner reports missing Python or Playwright before starting servers. Both paths
passed from fresh local checkouts. Local commits use the updated AGENTS workflow.
[Getting started](../README.md#getting-started) ·
[Verification and limits](EVALUATION.md#phase-131--fresh-checkout-verification)

## Phase 13.2 — Automatic Live operations publication

Completed 2026-12-11. The normal local backend launcher now starts a companion
that publishes bounded, content-free Advisor aggregates with the existing atomic
writer. Synthetic verification covered the normal launcher, the browser path,
late events, bounded retention, restart and failed publication. Mock and
Historical snapshots retained their original bytes.
[Runbook](TECHNICAL_REFERENCE.md#analytics-dashboard) ·
[Verification and limits](EVALUATION.md#phase-132--automatic-live-operations-verification)

## Phase 13.3 — Continuous evaluation and reusable evidence

Completed locally on 2026-12-11. The existing required CI job now generates a
revision-bound summary. The local offline evaluation command reuses the pinned
corpus baseline and recorded Judge scorer. Local evidence covers aggregate
counts and skip reasons, both replays and the deliberate regression controls.
The hosted summary step passed on [PR #6](https://github.com/Prashant2204/ai-security-rag-lab/actions/runs/48839638751/job/150175783690).
[CI procedure](TECHNICAL_REFERENCE.md#required-offline-checks) ·
[Replay procedure](TECHNICAL_REFERENCE.md#offline-evaluation-replay) ·
[Verification and limits](EVALUATION.md#phase-133--continuous-verification-and-replay)

## Phase 13.4 — Security scanning

Completed locally on 2026-12-11. The separate PR workflow adds a redacted
tracked-commit secret scan and advisory reports against the exact Python pins
and npm lockfile. The synthetic canary and incomplete-scan controls passed.
The maintainer accepted the reviewed advisory baseline for the restricted local
release with the current pins. The hosted [PR security scans](https://github.com/Prashant2204/ai-security-rag-lab/actions/runs/48839638845/job/150175783536)
passed on PR #6.
[Scan procedure](TECHNICAL_REFERENCE.md#pr-security-scans) ·
[Verification and triage](EVALUATION.md#phase-134--security-scanning-and-advisory-baseline) ·
[Dependency maintenance](../BACKLOG.md#b18--dependency-advisory-maintenance)

## Phase 13.5 — Final local closeout

Completed locally on 2026-12-11. The synthetic and corpus-backed clean
checkouts passed. The normal launcher published Live operations within five
seconds, and the dashboard stayed within its 100 ms p95 budget. The first
memory comparison exposed provider SDK imports in the publisher. The focused
fix keeps those imports out while reusing the same validation models. The
controlled 96-request comparison met the p95 and RSS budgets. The evidence
retains the sequential run whose peak RSS delta exceeded the budget.

[B13](../BACKLOG.md#b13--phase-13-development-harness-safeguards) and
[B17](../BACKLOG.md#b17--phase-13-live-operations-snapshot-publication) were closed
for the verified local scope. The model lock and tracing controls passed, and the
approved dependency priorities remain in [B18](../BACKLOG.md#b18--dependency-advisory-maintenance).
The original Phase 10 and Phase 12 plans remain at the [archived revision](#historical-plans).
Independent review approved the restricted local release, which is recorded in
the [current checkpoint](#current-checkpoint).
[Evidence, measurements and limits](EVALUATION.md#phase-135--final-local-closeout-verification)

## Post-release maintenance

| Merge date (Berlin) | PR and merge commit | Change |
| --- | --- | --- |
| 2026-12-11 | [#7](https://github.com/Prashant2204/ai-security-rag-lab/pull/7) · `7a99d38` | Refreshed the README, synthetic previews and release documentation. |
| 2026-12-11 | [#9](https://github.com/Prashant2204/ai-security-rag-lab/pull/9) · `e142cb1` | Moved the required offline checks to Ubuntu 24.04 x64 using the official PyTorch CPU build. |
| 2026-12-11 | [#8](https://github.com/Prashant2204/ai-security-rag-lab/pull/8) · `ba0e0b7` | Added the attributed live Advisor screenshot and clarified the diagram’s security checks and LangChain adapters. |
| 2026-12-12 | [#10](https://github.com/Prashant2204/ai-security-rag-lab/pull/10) · `c296cf4` | Pinned the CPU wheel SHA-256 without changing dependency versions and clarified what citation verification establishes. |
| 2026-12-20 | [#14](https://github.com/Prashant2204/ai-security-rag-lab/pull/14) · `ae2b5a5` | P1 serializer migration and isolated rehearsal dependency setup. |
| 2026-12-20 | [#15](https://github.com/Prashant2204/ai-security-rag-lab/pull/15) · `8196598` | P2/P3 model-stack upgrades, exact token guard compatibility and advisory consolidation. [Post-merge CI](https://github.com/Prashant2204/ai-security-rag-lab/actions/runs/50682319966) |

The required **Offline quality checks** workflow uses the standard Ubuntu 24.04
x64 runner. The Ubuntu run matched the macOS baseline with 1,001 backend passes,
the same 64 expected skips, 62 frontend passes and a passing build.
macOS remains the verified platform for local corpus-backed
setup and the historical performance measurements.
[Workflow and Ubuntu setup](TECHNICAL_REFERENCE.md#required-offline-checks) ·
[Hosted macOS baseline](https://github.com/Prashant2204/ai-security-rag-lab/actions/runs/48875464435/job/150302863211) ·
[Ubuntu parity run](https://github.com/Prashant2204/ai-security-rag-lab/actions/runs/48880007390/job/150318757531)

### CI JUnit parser hardening — task specification

- **Goal and scope.** Address the Semgrep XML parsing finding in the offline
  CI summary with a pinned development-only parser. Preserve report counts,
  private output boundaries and summary behavior after dependency failures.
- **Acceptance.** Reject DTDs and entities, keep unavailable-report handling
  fail-closed for passing test steps, and produce setup and test outcomes even
  when the parser cannot be imported. Run the focused regression tests, lint,
  dependency verification and the original Semgrep rule without suppression.
- **Change budget.** One summary script, one development pin, focused tests and
  a maintenance record and runbook note. Serving and remote Git operations are
  outside scope.

Verified locally on 2026-12-18 from `6357334`. The CI summary now uses
`defusedxml==0.7.1` and rejects DTDs before processing report content. A missing
parser preserves setup and test outcomes and fails the summary for a passing
test step with unavailable counts. The 12 focused tests, Ruff, pinned install
and `pip check` passed. The full offline suite passed 1,038 backend tests with
64 expected skips, 62 frontend tests and the build. Both generated JUnit reports
produced the expected counts and skip categories with the hardened parser.
Semgrep 1.189.0 ran the original XML rule with suppression disabled and reduced
the finding count from one to zero. OSV-Scanner 2.7.1 returned the same 17
advisory groups across the same four packages for the baseline and candidate
development manifests, with no findings for the new pin. Existing advisory
maintenance and hosted verification remain open.
[CI summary contract](TECHNICAL_REFERENCE.md#required-offline-checks)

### P1 dependency maintenance — task specification

- **Goal and scope.** Replace LangSmith's `orjson` dependency with the approved
  `langsmith==0.16.11` and `meteorjson==3.13.0` pins. Model-stack pins, corpus,
  serving behavior and historical evaluation evidence are outside this change.
  The isolated LangGraph SDK also requires `orjson` at its old pin, so use its
  compatible, checksum-pinned `0.4.16` serializer fix.
- **Acceptance.** Verify a fresh pinned install without `orjson`, run the
  offline backend suite, Ruff, isolated LangSmith SDK and import-boundary tests,
  and compare dependency advisory groups with the saved baseline.
- **Change budget.** Runtime and isolated SDK serializer pins and the existing
  maintenance, progress and evaluation guidance. Remote Git operations and live
  inference are excluded.

Verified locally on 2026-12-18. Fresh and active serving environments and the
isolated candidate resolve without `orjson`. The full offline suite and isolated
SDK regression checks passed. OSV returned 13 remaining advisory groups, four
fewer than the baseline, and Trivy returned the same ten model-stack findings.
Model-stack pins and historical experiment artifacts were preserved. Hosted
verification remains pending.
[Verification evidence](EVALUATION.md#p1-serializer-migration-verification) ·
[Remaining maintenance](../BACKLOG.md#b18--dependency-advisory-maintenance)

The local review follow-up updated both rehearsal commands to use a fresh isolated
environment with current backend and checksum-pinned experiment dependencies.
All documented commands were exercised. Dependency and `orjson` absence checks
passed, LangGraph matched all 12 fixtures within its latency gate, LangSmith
captured 12 traces and 56 local records, and nine offline tests passed. Neither
rehearsal attempted network access. The historical Phase 12.4 directory metadata
matched before and after the check. The new verification environment was removed.
[Current rehearsal setup](TECHNICAL_REFERENCE.md#isolated-langgraph-experiment)

### P2/P3 dependency security maintenance — task specification

- **Goal.** Review the 13 remaining advisory groups and select the smallest
  compatible model stack that contains verified upstream fixes.
- **Acceptance.** Install and test the candidate in a fresh Python 3.12
  environment before changing the serving pins. Preserve the exact token guard,
  model lock and offline trust boundaries. Repeat the frozen retrieval benchmarks,
  real asset and disposable PostgreSQL tests, lint, dependency checks and scans.
- **Change budget.** Model-stack pins and their required transitives, the
  Sentence Transformers preprocessing compatibility adjustment, focused tests,
  the CPU wheel pin and maintenance guidance. Keep the prior environment and
  corpus version available for rollback. Re-import only for a changed fingerprint.
- **Stop conditions.** Require matching retrieval and citation evidence,
  successful security controls and no new scanner findings. Escalate broader
  compatibility changes or quality regressions. Hosted checks must pass before
  merging. Live inference and historical artifact changes are excluded.

The candidate passed the isolated installation, all 1,102 asset-backed tests
and both frozen retrieval comparisons. The targeted Sentence Transformers 6
preprocessing adjustment retains whole-string normalization and the final
no-truncation guard. Ten upstream model-stack fixes were confirmed, with three
groups retained for follow-up despite zero scanner findings.
The new embedding fingerprint required a complete 912-vector corpus import;
repeat import reused it and persisted retrieval matched the memory baseline.
The old environment and prior corpus versions remain available for rollback.
[Verification evidence](EVALUATION.md#p2p3-model-stack-maintenance-verification) ·
[Residual disposition](../BACKLOG.md#b18--dependency-advisory-maintenance)

### P2/P3 release and rollback verification

The 2026-12-21 rehearsal passed all three stages at `8196598` → `ae2b5a5`
→ `8196598` in a detached worktree. Each stage reused its matching verified
912-vector corpus within a disposable database, passed the migration ledger,
pinned dependency, build, real proxy health and readiness, and synthetic
Chrome checks. The disposable database and listeners were cleaned up, the
original corpus was preserved, and local main ended clean and synchronized.
The rehearsal covers retained-corpus recovery on the shared schema. Backup
restoration, schema downgrade and active-data recovery remain untested.
[Exact revisions, results and evidence](EVALUATION.md#p2p3-release-and-rollback-rehearsal) ·
[Recovery runbook](TECHNICAL_REFERENCE.md#local-release-and-rollback-rehearsal)

## Phase 14 — Local development feedback and AI quality

Direction approved on 2026-12-16. The maintainer approved the subphases in
sequence through local closeout and accepted the independent review of `adbabdd`.

| Subphase | Acceptance |
| --- | --- |
| 14.1 — Development workflow | Verify a lightweight local check, a shared instruction source, a short task specification and reuse of review and verification procedures. Record offline results and limitations. |
| 14.2 — Failure to regression | Use one real B1 Advisor failure and a legitimate control to compare a focused candidate against a frozen baseline. Preserve unsuccessful results and keep fresh cases for independent review. Use a procedure that can also handle B2 and B3. |
| 14.3 — Budgeted repetitions | Rehearse paired repetitions with mocks. Verify budget and input checks, early stops and complete attempt accounting. Obtain separate approval for any live study. |
| 14.4 — Local release rehearsal | Verify candidate, known-good and restored candidate revisions through loopback health, readiness and synthetic browser checks. Record cleanup and recovery steps. |
| 14.5 — Closeout | Obtain independent review, verify the reviewed revision, and record accepted results, open findings and operational limits. |

### Phase 14.1 — Task specification

- **Goal.** Shorten the path from an edit to useful feedback and give both coding clients the same project guidance.
- **Starting point.** Required offline CI, browser smoke and the offline RAG skill already cover verification. The repository has one `AGENTS.md` and separate approvals for remote actions.
- **Scope and approach.** Use Git diff checks and existing offline commands. Verify how the installed Codex and Claude Code clients load `AGENTS.md`. Trial a short PR preparation skill against the current change using revision-specific local evidence.
- **Exclusions.** Serving, CI gates, live runs, remote Git operations, deployment, and later subphases. Evaluate hooks, lint tools and dependencies against the local trial before proposing them.
- **Change budget.** Up to six tracked files across the existing owning documents, a navigation entry and a short skill. Explain any overage in review.
- **Decisions to verify.** Confirm whether the installed clients need an instruction adapter and whether review preparation merits a dedicated skill. No maintainer clarification is pending for this slice.
- **Acceptance.** The fast check catches a deliberate defect, passes after correction and leaves the fixture and index unchanged. Time it against an exploratory two-second target. Check instruction discovery in both clients and exercise skill routing and revision-bound PR evidence. Run the required offline commands and record results, expected skips and any unverified behavior.

### Phase 14.1 — Local closeout

Closed locally on 2026-12-17. Added manual diff checks and a local PR preparation
skill. Both clients loaded the shared guide directly. After the initial workflow
change, the maintainer approved a lint trial and then the pinned Ruff command
with three rules. Full backend lint and offline verification passed. ESLint and
automatic hooks remain deferred.
[Workflow verification](EVALUATION.md#phase-141--development-workflow-verification) ·
[Lint evidence](EVALUATION.md#local-lint-trial-and-adoption)

### Phase 14.2 — Task specification

- **Goal and evidence.** Revisit the verified Phase 6 S1 answer, where PR-bot and
  tool controls were applied to a read-only public-manual assistant. The archive
  preserves the input, citations, assessment and four source-first labels.
  [Original scenario and worksheet](EVALUATION.md#exact-development-scenarios)
- **Approach.** Check which stage first loses applicability. Freeze the original
  case and labels, known working controls and the evaluation inputs before editing
  behavior. Evaluate one narrow retrieval-input change if the evidence points to
  retrieval. Keep the question and history delivered to generation intact.
- **Acceptance.** Pack at least one additional direct trust-boundary group among
  S1 A1–A3. Preserve every group already packed on the selected case and frozen
  controls, all expected guardrail outcomes, and verified original provenance and
  scope within existing request limits. Treat the archived answer as historical
  evidence and name the limits of an offline packing result.
- **Change budget and exclusions.** One retrieval change and focused tests, with
  the replay procedure and evidence in the owning documents. Live inference,
  prompt changes, indexes, source scope, new dependencies and Phase 14.3 are out of
  scope. Record any rejected candidate and retain the baseline if a gate fails.

### Phase 14.2 — Local experiment complete

Reproduced S1's missing applicable evidence and ran the frozen 41-case comparison.
The candidate recovered two groups in the lexical pool without improving S1's
packed evidence, so the serving baseline was retained. The runbook and existing
verification skill now cover turning observed failures into matched regressions.
Ruff passed. The retained backend passed 1,001 socket-denied tests with 64 expected
asset and database skips.
[Results and preserved artifacts](EVALUATION.md#phase-142--contextual-applicability-regression)
· [B1 remains open](../BACKLOG.md#b1--contextual-applicability-and-semantic-citation-support)

### Phase 14.3 — Task specification

- **Goal.** Rehearse a matched comparison on the same frozen Judge cases, with
  one evaluation per arm by default and a configurable repeat count.
- **Scope.** Add a paired mode to the offline replay command. Reuse Judge scoring
  and packet identities. Deterministic and variable scripts use the same serial
  schedule, alternating which arm goes first between repeats.
- **Acceptance.** Bind both input files by digest and validate both arms before
  execution. Verify at most 64 planned attempts and eight repeats, reservation
  and reported-token limits, a run deadline, stop reasons and zero provider calls.
  Account for every slot and separate disagreements among valid pairs from failed
  or unexecuted attempts. Report per-case outcomes, consistency, local latency and
  available mock usage.
- **Exclusions and change budget.** One offline runner, synthetic fixtures and
  focused tests. Reuse existing dependencies and owning documents. Live inference,
  serving changes, Judge recalibration and Phase 14.4 are out of scope.

### Phase 14.3 — Local closeout

The offline launcher now supports matched Judge replays, with one run per arm by
default. The deterministic and variable fixtures verified reporting and stop
accounting with zero provider calls. Ruff and the socket-denied backend suite
passed. B1 remains open.
[Paired verification](EVALUATION.md#phase-143--paired-offline-evaluation-verification) ·
[Runbook](TECHNICAL_REFERENCE.md#paired-mock-evaluation)

### Phase 14.4 — Task specification

- **Goal.** Rehearse a local code release, rollback and restoration with the
  approved Phase 14.3 candidate `43f2d08` and known-good tag `v0.1.0`.
- **Scope.** Use a separate Git worktree, compatible installed pins and the same
  synthetic browser verifier at each revision. Make health and readiness
  explicit through the loopback proxy. Build the frontend separately at each stage.
- **Acceptance.** Record the exact revision and build result for candidate →
  known-good → candidate. At each stage require HTTP 200 for `/health` and
  `/ready`, disabled live generation, a passing Chrome smoke and zero external
  page requests. Stop on failure, retain its log, and verify fixture cleanup and
  the active checkout identity afterward.
- **Exclusions and change budget.** One small smoke check change and updates to
  the existing runbook and evidence. Document database, corpus and configuration
  recovery separately. Use no active data, migrations, live inference, public
  deployment or Phase 14.5 work.

### Phase 14.4 — Local closeout

Built and verified `43f2d08`, rolled the isolated checkout back to `v0.1.0`, and
restored and reverified `43f2d08`. All stages passed health, readiness and the
browser smoke. The active checkout, data and release tag stayed in place. The
runbook separates code rollback from database, corpus and configuration recovery.
[Rehearsal evidence](EVALUATION.md#phase-144--local-release-and-rollback-rehearsal) ·
[Release runbook](TECHNICAL_REFERENCE.md#local-release-and-rollback-rehearsal)

### Phase 14.5 — Task specification

- **Goal.** Prepare one local candidate containing the approved Phase 14 work for
  independent review. Preserve prior branch tips, worktrees, the release tag and
  the archived results, including the rejected B1 candidate.
- **Checks.** Verify ancestry, working-tree state, installed pins and the diff
  against local `main`. Audit paired input binding, stop and budget accounting,
  and the rollback receipts. Reuse earlier checks where the covered code matches.
- **Scope.** Fix the paired report for a frozen reference with no eligible cases,
  verify the exact budget boundary, and synchronize the owning guidance and backlog.
  Record the Playwright exception and open risks for the independent reviewer.
- **Exclusions.** Live inference, public deployment, hosted checks, other serving
  changes and remote Git operations. Independent approval remains a separate step.

### Phase 14.5 — Independent review handoff

The branch `codex/phase-14-5-closeout` contains the unmodified commit sequence
from local `main` at `f2d9cbf` through the four approved subphase tips. Both
worktrees, the earlier branches and the `v0.1.0` tag were preserved.

| Approved subphase | Tip | Commits in subphase |
| --- | --- | ---: |
| 14.1 — Development workflow and Ruff | `e1ba712` | 5 |
| 14.2 — B1 regression walkthrough and retained baseline | `b6e46cd` | 2 |
| 14.3 — Paired offline Judge replay | `43f2d08` | 3 |
| 14.4 — Local release and rollback rehearsal | `0906b79` | 3 |

The initial closeout corrected the all-ineligible paired report and verified the
exact budget boundary. The independent review approved `adbabdd` for local use
and identified two low-severity findings. The follow-up commits are `7c29003` for
usage observation accounting and `8fcb691` for duplicate JSON key rejection.
Ruff and the full offline backend suite passed on the corrected code. All four
frozen replays matched their earlier reports apart from local timing.

B1 remains open with the serving baseline retained. Public previews and live
inference remain outside the approved scope. Response caching and Advisor tool
calling remain exploratory. Publication authorization and hosted checks are pending.
[Closeout verification](EVALUATION.md#phase-145--local-review-verification) ·
[Review follow-up](EVALUATION.md#independent-review-follow-up) · [Open work](../BACKLOG.md)
