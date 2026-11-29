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
