# Retrieval benchmark v1

`retrieval-v1.json` contains 40 original questions: ten each for the LLM Top 10,
AISVS and Agentic Top 10, plus ten unsupported questions. LLM and Agentic cases
cover all ten risks; AISVS cases span chapters 1–10. Odd numbered questions in
each category are development cases; even numbered questions are held out.
Each split has 15 supported and five unsupported cases.

Labels were selected from the actual source snapshots before evaluation search.
The frozen dataset SHA-256 is
`588bda13f480d1cdb25366be2f093bf6b7130191c873d5604e6cadd16db9fb68`.
Do not amend labels or retrieval settings in response to held-out results.
Related topics were explored during Phase 2.4; this split does not claim that
those topics were previously unseen. These are newly authored formulations and
source-first judgments, not an independently authored external benchmark.

Each evidence group has a paraphrased expected fact, pinned source/version,
document/extraction hashes, exact half-open normalized-page character spans,
span hashes and all chunk IDs containing the complete cited passage. Such
overlapping chunks count as equivalent evidence, not independent recall items.
There are 42 evidence groups; two have two equivalent chunks each. Labels are
scoped to the named document/topic and require the specified supporting passage,
not merely a relevant heading, reference or attack description. Other generally
related passages may therefore receive no credit. A question can require several
groups, while Hit and MRR measure the first relevant group. Recall measures all
required groups. Public labels contain original paraphrases and citation
coordinates/hashes, without copied source paragraphs.

Run from `backend` after the documented local model/corpus setup:

```bash
python -m app.embeddings.evaluation > ../data/retrieval/evaluation-v1.json
```

The existing ignored `data/retrieval` directory must exist before redirecting.
The runner validates all labels before loading the model, builds one index using
the approved pipeline and calls the unchanged retrieval function once per
question with k=5. It introduces no persistent vectors, dependency or optimization.
It prints one complete JSON report or one fixed failure object; check its exit
status. Failed execution does not print partial question results. Shell
redirection replaces its destination, so use a new filename to retain older runs.

Supported-query metrics are macro averages over questions: Hit@1/3/5 indicates
any expected group in the first k positions; Recall@5 is the fraction of expected
groups represented in five results; MRR@5 is reciprocal first relevant rank,
or zero for a miss. Equivalent chunks earn recall only once. Unsupported cases
have no positive labels and are excluded from these denominators. Their report
records returned-neighbor counts, empty-result counts and top-1 score values.
There is currently no abstention/answerability mechanism; returning neighbors
does not mean an unsupported question has an answer in the corpus.

Provenance integrity checks every returned result (including unsupported cases)
against separately loaded validated originals: exact text, full original
metadata/spans and the embedding fingerprint/text hash. Invalid provenance earns
no relevance credit and keeps its original rank position. Latency includes the
retrieval function's validation, query embedding, search and response preparation;
it excludes index setup, evaluation bookkeeping and JSON serialization. P95 uses
nearest rank. Each query is measured once, so timings are observational.

Held-out targets are Hit@5 ≥90%, MRR@5 ≥0.75 and 100% provenance integrity.
With 15 supported held-out questions, Hit@5 must reach at least 14/15. Report
development and held-out results separately, including misses and missing groups.
Scores are cosine similarities, not confidence; this benchmark does not evaluate
generated answers, refusals, prompt-injection resistance or complete compliance.

The initial run exposed a label limitation: AISVS appendix AD.2 summarizes the
expected authorization fact in `aisvs-05`, and AD.12 summarizes the expected
build-failure fact in `aisvs-06`. These non-overlapping restatements were not in
the original source-passage groups and therefore receive no credit in the frozen
baseline. Independent review confirmed that both are genuine equivalents and
therefore annotation false negatives, rather than evidence that no useful answer
was retrieved. The other two labeled misses, `llm-01` and `aisvs-03`, remain genuine
retrieval misses. Review also found equivalent appendix evidence ranked first
but under-credited for `aisvs-08` and `aisvs-10`. Labels and scores remain frozen;
no adjusted held-out score is claimed.

Phase 2.5 passed independent review and is approved as a reproducible baseline
for local development. Review reran all 40 questions offline and reproduced all
200 ranked results and cosine scores exactly. All 286 backend tests passed in
15.50 seconds. The original held-out results remain Hit@5 93.33%, MRR@5 0.6333
and provenance integrity 100%. The missed 0.75 MRR target is accepted as an MVP
limitation. All ten unsupported questions still return five neighbors, with no
answerability assessment; top-1 cosine values of 0.4563–0.7824 do not establish
evidence sufficiency. This benchmark does not evaluate generated answers.

Preserve this dataset and the original report. Defer retrieval optimization
until end-to-end RAG evaluation demonstrates a need, and do not use these
already-inspected held-out cases as a fresh blind test for future tuning. The
complete Phase 2 learning session is complete; no further implementation is included
in this approval record.

## Phase 4.2 database comparison

The optional `--backend postgres` flag uses the same frozen dataset, labels,
scoring and provenance checks with `PostgresRetriever` and read-only database
credentials. It loads the already imported corpus, never generates document
embeddings, and produces the same report with a backend identifier. The default
`--backend memory` retains the original generation/index/search path.

Run each backend in a separate process to compare process peak RSS and setup
costs; neither includes Docker VM/container memory. Compare ranked chunk IDs and
scores with the frozen original report, retaining new reports under different
ignored filenames. Small FP32 cosine-score differences are expected between
PostgreSQL and NumPy; report them and any ranking changes rather than changing
labels or retrieval settings. Exact PostgreSQL distance ties use corpus ordinal
order. No threshold, reranker or approximate index is added. Latency includes
query embedding, consistency checks, SQL transport/search and evidence preparation;
startup is separate, and PostgreSQL's first query may have a cold inference cost
that memory generation has already paid. Single passes are observations, not SLAs.

See [database setup](../../docs/DATABASE_SETUP.md) and PROGRESS.md for the measured
comparison, unchanged accepted ranking/annotation limitations and security scope.

## Phase 7.1 local corpus pilot

Executed 2026-12-01 with local BGE query/document embeddings and PostgreSQL only;
no live LLM calls. [phase7-1.json](phase7-1.json) freezes 16 questions before the
first retrieval: six NCSC, six NIST AI 600-1, two retained v1 development regressions
and two unsupported requests. Labels contain paraphrases, PDF hashes and exact
normalized-page spans/hashes, not copied passages. New-source chunk bindings are
derived from those fixed spans before expanded-corpus search. Questions/anchors
were not revised after observing results; this is a development pilot, not a blind
held-out benchmark. Labels are source/passage-specific and omit other equivalent
evidence, so absent NCSC/NIST labels score zero before expansion even where OWASP
already provides useful advice. These scores do not measure general answerability.

Both runs use the same pinned CPU/FP32 BGE configuration, query prefix, exact
PostgreSQL cosine retrieval and k=5. The original 388 OWASP chunks are unchanged.
The expanded active corpus contains 798 chunks: 114 NCSC and 296 NIST additions.
Existing 600/800-character chunk settings were needed for token fit; source text
was not removed and the 512-token guard remains unchanged.

| Measurement | Original corpus | Expanded corpus |
| --- | ---: | ---: |
| Pilot labelled Hit@5, 14 supported cases | 2/14 (14.29%) | 6/14 (42.86%) |
| Pilot MRR@5, 14 supported cases | 0.0952 | 0.3333 |
| New-source intact-anchor Hit@5 | 0/12 | 4/12 |
| New-source MRR@5 | 0 | 0.2778 |
| Retained two-case Hit@5 / MRR@5 | 100% / 0.6667 | 100% / 0.6667 |
| Frozen v1 held-out Hit@5 / MRR@5 | 93.33% / 0.6333 | 93.33% / 0.6333 |
| Frozen v1 development Hit@5 / MRR@5 | 80% / 0.5944 | 80% / 0.5889 |
| Returned-result provenance integrity | 100% | 100% |

New intact-anchor hits: `ncsc-01`, `ncsc-03`, `ncsc-06` at rank 1 and `nist-02`
at rank 3. An **exploratory**, post-run interval-union check finds complete fixed
anchor coverage across the top five for 7/12 new-source cases: it additionally
credits `ncsc-04`, `nist-04` and `nist-06`, whose paragraphs span chunks. This does
not replace the primary single-chunk metric or establish semantic support for a
generated answer. Five new-source cases lack their full labelled anchor in top five.

Regression: `aisvs-01`'s first labelled match moves from rank 3 to 4, lowering
development Hit@3 from 73.33% to 66.67%. Three supported and seven unsupported v1
cases have changed top-five rankings, but no other scored metric changes. The two
pilot unsupported cases still return five neighbors each; refusal behavior is not
tested. Timings are observational and overlap a regression-test run, so no controlled
latency comparison is claimed. Original benchmark labels/reports are preserved;
the before-run reproduces all 200 historical ranked IDs. No tuning followed search.

Chunk review: extraction had no warnings/empty pages for either new PDF; exact
normalized-text coverage is 100%. All 212 NIST action identifiers remain text;
178 complete action-row ranges fit a chunk and 34 span boundaries. Source-specific
NIST headings/control metadata and table geometry are not reconstructed. All
12 pilot anchors remain in the text, nine in a single chunk. Maximum new-source
input sizes are 458 NCSC and 419 NIST tokens. Metadata/provenance checks do not prove
layout fidelity or semantic correctness. Row-aware parsing was not introduced.

Local evidence and the one-off runner remain ignored under `data/evaluation/phase7-1/`:
`before.json`, `after.json`, `frozen-before.json`, `frozen-after.json`, identity,
chunk-budget/review, supplemental coverage and import-verification reports.
From the repository root, `PYTHONPATH=backend backend/.venv/bin/python
data/evaluation/phase7-1/run_pilot.py after` reuses current SQL vectors. The before
run also needs its retained original manifest and the original corpus active; it
must not be pointed at the expanded active corpus. The production 40-case evaluator's
schema is unchanged and does not accept this separate 16-case pilot dataset.

Only the existing expected-count guard changed in application code (388 → 798),
after the import CLI demonstrated `invalid_import_cardinality`. Model/retrieval,
parsers, dependencies and external-transmission policy are unchanged. The old SQL
corpus is retained inactive; idempotent expanded import and default-count retrieval
startup were verified without further document embedding calls. The new PDFs have
local processing approval only. Broader answer/security acceptance remains unresolved.

## Phase 7.1 approved corrections

Executed 2026-12-01 against the same 16 pilot questions and unchanged frozen v1
benchmark. A fresh before run reproduced the 798-chunk pilot's ranks/quality;
the corrected corpus has **912 chunks** (NIST **410**, other sources unchanged).
Model/input configuration and exact PostgreSQL k=5 search are unchanged. Labels,
anchors and historical reports are preserved; new NIST chunk bindings are derived
from the same source spans before querying. No tuning followed the results.

The earlier audit overcounted: `GV-1.1-002` on PDF page 17 is an explanatory example.
There are **211 genuine action rows**; 33 crossed boundaries, including eight with
intact recommendations and split risk tags, and 25 fragmented recommendations.
Table-scoped recognition now reuses the control splitter and provenance-backed
headings. Full recorded row ranges in one chunk improve **178/211 → 195/211**;
all 211 rows' fragments carry their action ID and original table scope. The 16
remaining split row ranges are not silently joined or truncated. Full conditions
can still require multiple fragments. Coverage is 100%, all genuine IDs recognized,
maximum NIST input 419 tokens; no OWASP/NCSC snapshot or extraction changed.

| Measurement | Before corrections | After corrections |
| --- | ---: | ---: |
| Pilot labelled Hit@5, 14 supported cases | 6/14 (42.86%) | 8/14 (57.14%) |
| Pilot MRR@5 | 0.3333 | 0.4524 |
| NIST intact-anchor Hit@5, six cases | 1/6 | 3/6 |
| NIST MRR@5 | 0.0556 | 0.3333 |
| Frozen held-out Hit@5 / MRR@5 | 93.33% / 0.6333 | 93.33% / 0.6333 |
| Frozen development Hit@5 / MRR@5 | 80% / 0.5889 | 80% / 0.5889 |
| Returned-result provenance integrity | 100% | 100% |

Gains: `nist-03` and `nist-06` become intact-anchor hits at rank 2; `nist-04` at
rank 1. Regression: `nist-02` moves from rank 3 to outside top five despite its
anchor remaining intact in the corpus. NCSC and retained pilot metrics are
unchanged. Seven frozen cases change top-five rankings, with no scored quality
metric changes. Unsupported requests still return neighbors; refusals and generated
answer quality are not evaluated. Timing observations are retained in raw reports,
not treated as a controlled latency comparison or SLA.

Removed the hardcoded expected count and its imported defaults. Expected totals
now come from validated, pinned original chunk manifests; generation/import/startup
continue checking bounds, duplicate/exact ID sets, source/snapshot hashes, complete
token fit, vector bindings and database readback. Explicit expected-count assertions
remain available to tests/callers. Idempotent import reuses saved vectors; default
retriever startup validates the new count independently of SQL cardinality.

**344 affected tests passed**, including 14 new cases for table boundaries,
split-row scope/provenance, source isolation, derived counts, snapshot drift,
missing vectors and independent SQL count rejection. Local assets and disposable
PostgreSQL enabled; provider responses mocked. Correction-only production delta:
**71 lines added / 20 removed across seven existing files**; no new runtime module,
dependency, general parser framework or changed source transmission permission.
Local reports/runner are under ignored `data/evaluation/phase7-1/corrections/`;
the runner's `after` mode reuses current SQL vectors and unchanged question bytes.
No live LLM inference, commit or push.

## Phase 7.2 retrieval evaluation and improvement

Executed 2026-12-01 on the unchanged **5-document / 912-chunk** corpus and stored
vectors. Compared three fixed development candidates: dense-top-20 reranking with
IDF overlap, dense/BM25 reciprocal-rank fusion, and BM25 alone as a diagnostic.
Selection used only the frozen development split and existing pilot; keyword-only
lost supported hits, while dense-only reranking could not reach relevant pilot
passages outside its pool. Selected fusion before inspecting its held-out results;
no parameter grid or post-held-out tuning. Existing held-out topics were already
inspected in earlier phases, so this is not a new blind/generalization claim.

Policy `dense20-bm25-20-rrf60-exact-metadata-id-v1` uses 20 exact cosine and 20 local
BM25 candidates (k1=1.2, b=0.75), reciprocal-rank constant 60, and priority for exact
control/risk ID tokens present in validated metadata. Lexical statistics use NFKC,
case folding and fixed English function words; original text/offsets remain intact.
Question/source prose cannot authorize sources or invent trusted ID metadata.
All fetched candidate bindings are checked before releasing the final five; one
query embedding, source/privacy gates and generation budgets remain unchanged.
The score field remains cosine similarity, not the fusion score or confidence.

| Measurement | Dense baseline | Selected policy |
| --- | ---: | ---: |
| Frozen development Hit@5 / MRR@5 | 80% / 0.5889 | 93.33% / 0.7500 |
| Phase 7.1 pilot Hit@5 / MRR@5 (14 supported) | 57.14% / 0.4524 | 71.43% / 0.6429 |
| Frozen held-out Hit@5 / Recall@5 | 93.33% / 93.33% | 93.33% / 93.33% |
| Frozen held-out MRR@5 | 0.6333 | 0.6222 |
| Exact-ID probes: Hit@5 / MRR@5 | 3/8 / 0.1354 | 8/8 / 1.0000 |
| Returned-result provenance | 100% | 100% |

No supported development, pilot or held-out case loses its Hit@5 or Recall@5.
Ranking regressions remain: `llm-03` rank 1 → 2, `llm-02` 2 → 3 and `agentic-10`
1 → 3. Other held-out gains partly offset these; MRR still falls by 0.0111 and
remains below the 0.75 target. The eight source-labelled ID probes were fixed before
experiments; they are development checks, not held-out security tests. Memory and
SQL reproduce the same 200 frozen ranked IDs and all eight ID-probe result lists.

Remaining labelled misses: `aisvs-03` (signature admission/loading) and `aisvs-06`
(bill-of-materials metadata; known equivalent-evidence annotation limitation).
Pilot misses remain `ncsc-04` (incident/backups anchor spans chunks), `ncsc-05`
(behavior/drift), `nist-01` (output privacy formats) and `nist-02` (model selection).
These are source/passage-specific labels, not exhaustive semantic judgments.
Unsupported cases still return neighbors; refusal, multilingual conversation and
generated-answer quality are not evaluated. No source authorization was expanded.

Three interleaved warm passes over all 56 questions, one shared local model and
no concurrent test run: **168 measurements per policy**, median **41.11 → 50.32 ms**,
p95 **51.50 → 61.42 ms**. Timings include validation, local query embedding, SQL,
fusion and result preparation; exclude startup. They are local observations, not
SLAs or live-answer latency. Stored document vectors were reused throughout.

**314 affected tests passed**, including four new checks for exact IDs beyond the
dense pool, prose/unknown IDs, normalized lexical evidence with unchanged originals,
additional-candidate tampering and source-authorization preservation. Existing
one-embedding, k bounds, provenance, API and generation-budget checks remain.
Production delta: **105 lines added / 17 removed across three existing files**;
no new runtime module/dependency, migration,
corpus rebuild or provider call. Existing evaluator scoring/provenance checks were
reused and reports now identify the retrieval policy. Historical labels/reports
remain unchanged; local runners, comparisons and timing evidence are ignored under
`data/evaluation/phase7-2/`. No live LLM inference, commit or push.

## Phase 7.3 — Minimal offline corrections

The six-question live run exposed scope drift, citations to reference lists, lost
identifier intent and invalid status shapes. Phase 6 already instructed correct
scope/status behavior; mocked journeys proved transport/validators, not model
compliance. Its hint override could erase requested identifiers, and neither
retrieval nor citation provenance distinguished references from supporting controls.

The corrective batch preserves registered identifiers from the latest question,
reuses existing tokenization and demotes bodies starting `Mappings & References:`
or `References` within existing exact-ID priority and the same validated candidate
pool. No filtering, source rewriting, extra query/call, corpus rebuild or dependency.
Shorter routing/answer instructions prioritize confirmed user facts and distinguish
human approval from artifact provenance; field descriptions now spell out the
unchanged status/claims/gaps/clarifications validator contract.

| Existing benchmark | Before MRR@5 | After MRR@5 | Hit@5 / Recall@5 |
| --- | ---: | ---: | --- |
| Frozen development | 0.7500 | 0.7556 | 93.33%, unchanged |
| Frozen held-out | 0.6222 | 0.6333 | 93.33%, unchanged |
| Phase 7.1 pilot | 0.6429 | 0.6429 | 71.43%, unchanged |

No supported metric regressions; provenance remains 100%. Original question Q4
now retrieves all three frameworks, with reference-only chunks 3→0 and NIST
MS-2.7-007 still rank 1. This is framework presence, not proof of sufficient evidence
for every requested shared practice. Controlled mocked routing that omits the ID
changes its action rank from missing to 1; this is not the unavailable actual live
routing query. Memory/SQL agree on all 200 frozen ranks, and eight ID probes remain
rank 1. Frozen labels and historical reports remain unchanged.

Configured offline tests: **543 passed / two skipped**, plus **12 disposable SQL
retrieval checks passed**; six new regression cases. Same-evidence serialized
reservation **36,652→36,562 tokens**; no actual usage claim. No new live inference.
Semantic scope fidelity and lower status-failure rates require a separately approved
live comparison. Unknown IDs, embedded reference-only sections and remaining
benchmark misses are not solved. Private evidence: `data/evaluation/phase7-3-corrections/`.
