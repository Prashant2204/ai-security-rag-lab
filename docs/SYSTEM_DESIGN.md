# System design

The application is a local AI security knowledge assistant. A modular Python
monolith serves a separate React frontend; PostgreSQL/pgvector stores the local corpus.
The application uses one evidence-bound generation request after existing hybrid retrieval.
It has no initial LLM router, general-answer generation, free-form refusal, conversational
approval, tool execution, automatic retries or query-rewriting call.

[API](API.md) owns HTTP shapes/bounds, [TECHNICAL_REFERENCE](TECHNICAL_REFERENCE.md)
owns operation, [SECURITY](SECURITY.md) owns controls, [SOURCES](SOURCES.md) owns source
permissions, [EVALUATION](EVALUATION.md) owns evidence and [BACKLOG](../BACKLOG.md)
owns all unresolved work. Historical architectures are preserved at
[7afab22](https://github.com/Prashant2204/ai-security-rag-lab/blob/7afab22/docs/SYSTEM_DESIGN.md), not current deployment instructions.

## Components and responsibilities

| Responsibility | Existing implementation |
| --- | --- |
| UI | React/TypeScript/Vite/Tailwind; ephemeral exchanges in tab memory |
| Analytics | Deterministic charts from validated cohort snapshots through a separate loopback GET |
| HTTP/lifecycle | FastAPI/Pydantic; strict schemas, one dedicated worker and shared resource set |
| Ingestion | Manifest-approved PDF workers, immutable extraction/chunk snapshots |
| Embeddings | Pinned BGE-small-en-v1.5, local CPU/FP32, 384 normalized dimensions |
| Serving retrieval | Direct Psycopg SQL/pgvector plus local BM25 and exact metadata-ID priority |
| Optional memory tools | LangChain InMemoryVectorStore for CLI, synthetic tests and backend comparisons |
| Generation | ChatGroq with existing GPT-OSS-120B, explicit private opt-in and one structured call |
| Verification | Independent original records/pages and request-local transmitted passage IDs |
| Storage | Versioned corpus tables; no server-side chat/query/answer tables |

Only PostgreSQL runs in Docker. PDF processing, embeddings and API run on the host;
there are no separate retrieval/model services, ORM, microservices or agent runtime.
The whole local corpus has five PDFs / 912 chunks. Interactive search can use all five approved source identities. NCSC chunks with
cover, partner-logo or back-page provenance and one NIST contact-block chunk
remain eligible only for offline retrieval.

## Ingestion and embedding preparation

Approved PDFs → bounded extraction → immutable page records → section/control-aware
chunking → exact tokenizer preflight → local embeddings → transactional SQL import.
These are explicit local setup operations, separate from API startup and question handling.
Serving never downloads assets, parses PDFs, regenerates document vectors or repairs data.

The manifest pins source edition, original PDF hash, relative path, selected format and
local-processing approval. Extraction retains normalized and original page text, declared
page labels, warning counts and page hashes. Normalization is not layout repair or OCR.
Each extraction/chunk pair is written completely before its single pointer is replaced;
readers resolve the pointer once. Publication distinguishes pre-commit failure from
post-commit durability uncertainty; it does not silently roll back an already visible pair.

Chunks preserve body/page character spans, separately provenanced heading context,
risk/control IDs, source/license metadata and recorded exclusions. Deterministic IDs bind
content, source, extraction/configuration and positions, excluding machine paths/run times.
Exact union coverage detects omitted normalized text; it cannot certify PDF fidelity.
OWASP default character budgets differ from reviewed NCSC/NIST settings. Source-specific
NIST table recognition repeats action ID/table scope on split fragments without inventing
text or reconstructing arbitrary table geometry. Operational commands are in the handbook.

BGE owns input normalization, query instruction, special tokens, complete token counting
and the actual-forward token guard. Inputs above 512 tokens reject; they are not truncated.
A narrowly source/hash/range-bound AISVS TOC embedding view replaces dot leaders only.
Source/citation text and original offsets stay intact. The portable configuration binds
model/tokenizer/runtime and preprocessing identity; drift requires explicit reinitialization.
Vectors are generated in batches of eight with finite/dimension/norm/association validation.

## Persistent corpus and retrieval

`knowledge.corpora`, `documents`, `chunks` and `embeddings` store versioned identities,
original JSONB records, text/body and FP32 vectors. Ordered source/snapshot/configuration
metadata defines a corpus ID. Import validates complete readback before atomically selecting
one active corpus. Identical imports verify and reuse saved vectors; failures preserve the
prior active corpus. Numbered migrations have checksum-checked history. Admin, importer
and read-only serving roles are separate; credentials never originate in HTTP input.

`PostgresRetriever` validates all vectors/bindings against independent snapshots at startup,
retains original metadata/lexical statistics/vector hashes and pins its corpus. Serving owns
a [bounded process-local query vector cache](TECHNICAL_REFERENCE.md#serving-query-embedding-cache).
Candidate vectors are request-local. Serving startup reuses saved document vectors.
Full-corpus reference/readiness bindings remain even when search eligibility is restricted.
Changing active corpus does not silently replace an initialized retriever's pinned data.

Interactive startup supplies `source_scope` from the exact authorized source/edition/PDF
hash tuples. Eligible validated chunk IDs constrain dense SQL **before** its candidate
limit; BM25 statistics and exact-ID candidates use the same eligible universe. Empty or
nonmatching scope fails closed. It is not a filter applied after retrieving five neighbors.
Default offline construction has no scope restriction and retains full-corpus evaluation.
The independent post-retrieval provider authorization check remains a separate boundary.

Retrieval obtains one validated query embedding from the local encoder or its exact cache,
takes up to 20 exact cosine and 20 BM25
candidates plus registered exact metadata-ID matches, and fuses reciprocal ranks with
constant 60. Exact IDs have priority. Within that priority, identified reference-only
sections rank below guidance, including when there are no lexical matches. Explicit
reference lookups use the ordinary rank order. NFKC/case-folding lexical views never
rewrite original evidence. SQL parameters
carry vectors/corpus/candidate IDs, never interpolated user text. All fetched records and
FP32 vector bindings are checked in short repeatable-read/read-only transactions. Final
k is bounded 1–20; RAG requires five. Returned score is raw cosine, not the fusion score,
confidence or answerability, and may be non-monotonic in fused rank. No similarity cutoff,
reranker model, approximate index or fallback is added.

The memory backend reuses the same lexical policy and original evidence contract. Only
its explicit construction path creates Documents/store objects. Shared association/reference
loaders preserve independent original-file verification rather than deriving truth from
retrieved metadata. Hash consistency is not protection against a hostile administrator
who controls both metadata and originals.

## Single-call question pipeline

```mermaid
flowchart TB
    UI["React sends the question and bounded context"] --> API["FastAPI validation and readiness"]
    API -->|Generation enabled| RET["Authorized-source hybrid retrieval"]
    RET <--> DB[("Local PostgreSQL corpus")]
    RET --> CHECK["Independent source, privacy, and provenance checks"]
    CHECK --> PACK["Whole-span request packing"]
    PACK --> LLM["One structured Groq call"]
    LLM --> VERIFY["Status, citation, and visible-output verification"]
    VERIFY --> OUT["React displays cited claims, fixed notices, or clarification questions"]
```

`Resources.answer` invokes `rag.answer_question(..., interactive=True)`. Input/history
checks and readiness precede retrieval/provider dispatch. `prepare_request` uses the
current question alone by default. Recognized follow-up cues allow one confirmed user
turn to be appended, preferring a recent standalone request or correction.
If the combined text exceeds the embedding
token limit, search uses the current question alone. The regular guard rejects any
oversized current question. Assistant and unconfirmed user text stay out of search.
The original bounded history is passed to generation as untrusted JSON reference data.

Five ranked original results must pass exact source authorization, field privacy checks
and independent body/page provenance before packing. Interactive packing selects whole
existing nonblank spans in rank order within request sizing, keeping scope/heading context.
It does not replace neighbors, rewrite passages, truncate mid-span or turn a heading into
advice. The manifest contains only transmitted IDs, including page-level omissions inside
selected chunks. The UI discloses reduced coverage. Historical evaluation defaults retain
full chunks and their original conservative sizing.

The fixed system message and one JSON human message contain question/history/evidence.
Braces and role-shaped strings remain data. Every generated claim must cite current
application-assigned passage IDs; model quotations, URLs, editions and offsets are not
accepted. The verifier rebuilds each citation from independent original records/pages,
checks body/span correspondence and rejects unknown/unsent IDs. Repeated text remains
distinct by location. The output guard scans claims, excerpts and released citation
metadata. Invalid status, claim, gap or clarification combinations reject the entire
answer without repair or partial release. [Output privacy checks](SECURITY.md#input-history-and-privacy)

Only model claims with verified citations are published. Raw gap strings become fixed
partial/insufficient-evidence notices; `needs_context` permits fixed codes selecting
application-authored questions, with any optional conditional claims still cited.
Provider, privacy, retrieval and validation failures remain errors rather than successful
refusals. The model still decides support, applicability and status; code verifies
structure/provenance, not semantic entailment, factual truth or deployed compliance.

## Context and frontend lifecycle

React retains bounded recent successful exchanges in memory. Long replies can be omitted
without discarding a fitting user correction; an oversized recent user turn stops older
selection. The UI reports included/omitted questions/replies. Failed input is excluded
from future automatic context. Successful pre-failure reference context is retained as
`unconfirmed`, warning against obsolete application assumptions. Later restatements take
precedence; explicit retries reuse original snapshots, and successful retry resolves its
failed chain. Clear/reload removes all tab context, not backend/provider quota state.

`grounded` cues text from verified claims but is untrusted, never a permission or truth
assertion. Assistant history receives data-only validation so a previously allowed quoted
attack does not poison future turns; privacy, classification, Unicode and resource checks
still apply. Current questions/user history and retrieved evidence keep their instruction
protections. No history flag can install policy or create citable IDs.

The backend is stateless for chat. One worker initializes and reuses model/tokenizer,
read-only SQL retriever and original references. Health is independent; readiness checks
local resources without contacting Groq. Cancellation/timeouts retain the worker slot until
actual work finishes; shutdown drains work and closes resources. Dependency failure needs
operator correction/restart, not implicit reconnect/reload. Exact bounds belong in [API](API.md).

The frontend uses escaped React text, validated display fields and credential-free HTTPS
source links with opener/referrer protection. It interprets no generated HTML/Markdown.
Fetch omits credentials, rejects redirects and uses no-store; Vite proxies local API routes.
There are no uploads, persistent chats, streaming, remote media or automatic retry loops.

## Inference policy and diagnostics

Backend opt-in defaults off; offline startup accepts no Groq key. Enabled startup requires
valid explicit credential configuration, the reviewed source policy and an interactive
process-local session. HTTP cannot select settings, transport, policy or evaluation mode.
GPT-OSS-120B is the sole serving model. Each admitted turn sends one independently
sized request after serialized-budget checks. Provider quotas remain authoritative.
There is no interactive token ledger, lifetime cap, combined turn budget or routing
retry. Historical controlled evaluation pacing is isolated.

Only actual provider HTTP 429 establishes bounded header-derived cooldown. The frontend
counts down confirmed timing, blocks send/retry until expiry and sends nothing automatically;
clear/reload cannot bypass the backend deadline. Missing headers invent no delay/restart.
The worker checks active cooldown before retrieval and again at final admission.
The [operator reference](TECHNICAL_REFERENCE.md#cooldown-and-safe-failures) describes
daily-request exhaustion and token reset handling.

The Uvicorn logger emits `development_request` for HTTP handling and
`development_inference` when a worker starts. A server-generated `request_id` joins the
records. The worker emits fixed stage/rejection/category labels and validated numeric
usage/quota/timing. The records distinguish provider failure,
cached cooldown and post-response application rejection, retaining unknown counts as null.
They do not retain question/history, evidence, raw provider/rejected output or reasoning.
The fixed historical evaluation observer is separate and is not installed by the API.
[Diagnostic fields](TECHNICAL_REFERENCE.md#content-free-development-diagnostics)

The local backend launcher starts a companion that receives those diagnostics
over an inherited nonblocking socket and reuses the aggregate publisher for
Live operations. The companion owns aggregation and atomic publication. The
analytics route reads the snapshots independently of the Advisor worker. The
browser receives fixed categories, sample counts and measurements, with
unavailable observations represented explicitly.
[Analytics runbook](TECHNICAL_REFERENCE.md#analytics-dashboard)

The Analyst binds a chat turn to the displayed revision using the same snapshot
validator. Local intent selection and deterministic fact rendering are the normal
path. A mock-only adapter can prioritize eligible investigations and choose a
comparison for code to verify and render. Analyst admission is independent
of Advisor admission. [Analyst contracts](API.md#contracts)
