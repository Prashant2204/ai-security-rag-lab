# System Design — MVP v1.0

## Architecture

A modular Python monolith serves a separate React frontend. Phases 0–5 provide a
functional local MVP; Phase 5.5 simplifies existing code without adding features.
Public source publication is complete. Phase 6.3 adds bounded client-supplied
conversation context and fixed clarifications; implementation and review fixes are approved. Public
application hosting remains planned. Live inference defaults off.

| Responsibility | Implementation |
| --- | --- |
| Chat interface | React, TypeScript, Vite, Tailwind CSS; frontend memory only |
| HTTP boundary and lifecycle | FastAPI/Pydantic, one dedicated worker |
| Ingestion | Local pypdf workers, validated immutable extraction/chunk snapshots |
| Embeddings | Pinned BGE-small-en-v1.5, local CPU/FP32, LangChain wrapper |
| Serving retrieval | PostgreSQL/pgvector, direct Psycopg SQL, read-only role |
| Baseline retrieval | LangChain InMemoryVectorStore, retained for CLI/evaluation |
| Generation | One bounded intent request; optional second verified-evidence request |
| Verification | Independent original references and request-local passage IDs |
| Checks | pytest, Vitest, TypeScript and Vite build; GitHub Actions is deferred |

Avoid additional services, frameworks or speculative extension interfaces. Create
modules only when implementation requires them. Hosting candidates remain Vercel
and a managed PostgreSQL service, subject to feasibility/security review and the
initial €0 infrastructure target; no public deployment is implemented.

## Document ingestion pipeline

Source PDFs → extraction → normalization → section-aware chunking → local embeddings → corpus import.

Ingestion is independent of serving. The source manifest selects exact reviewed
PDFs; original documents, processed text, models and evaluation outputs stay out of
Git. Source URLs, editions, licenses, original hashes and warning metadata survive
through the pipeline. See [source/setup details](TECHNICAL_REFERENCE.md#local-knowledge-data).

Extraction runs in a subprocess with a minimal environment, parser budgets and OS
CPU/file limits; the parent monitors wall time and RSS. These controls are not an
OS sandbox. Each extraction run contains `document.json` and `pages.jsonl`.
Chunking separately publishes `chunks.jsonl` and `chunking.json`. A single atomic
`current.json` pointer selects each complete pair. Readers resolve it once;
pre-commit failure preserves the old selection, while a failed final directory
sync reports committed publication with uncertain durability. Old runs remain
available to existing readers; retention/cleanup policy is still deferred.

Chunking uses a 1,600-character maximum and 200-character target overlap within
split units, conservative headings/control boundaries and exact normalized-page
and body-relative spans. Heading context has separate provenance. Retained text
and recorded exclusions must provide exact union coverage. Cross-page body
separators are distinguished from source text. Canonical chunk IDs bind content,
source, extraction hash, positions and configuration, excluding paths/run IDs/time.
See [chunking contracts and limitations](TECHNICAL_REFERENCE.md#document-chunking).

## Embeddings and retrieval

The allowlisted BGE files are revision/size/hash verified before local loading;
remote code, implicit tokens and runtime acquisition are disabled. The wrapper
owns newline transformation, lowercasing behavior, special tokens and the single
query instruction. Complete-input counts and an inference-time token-ID guard
reject truncation/mismatch above 512 tokens. Output is normalized 384-dimensional
FP32 vectors, generated in batches of eight.

Seventeen original AISVS chunks require a pinned TOC-only embedding view. Source,
edition, PDF/extraction/page hashes and exact ranges constrain replacement of TOC
leaders. Original chunks, citation offsets and prose remain unchanged. Corpus
validation binds original/transformed/prepared text, tokens, model configuration
and ordered vector hashes. [Preprocessing details](TECHNICAL_REFERENCE.md#local-embeddings-and-token-preflight).

The memory index stores precomputed vectors without re-embedding and validates
readback. Its dictionary is mutable; integrity checks do not authenticate a hostile
local writer. It remains the original benchmark and retrieval CLI implementation.

The API uses `PostgresRetriever`, through the same evidence contract. Startup
validates the active corpus against independent local snapshots and pins it until
reopening. Queries use exact parameterized cosine distance, with corpus ordinal
breaking ties; no approximate index, threshold, reranking or fallback is used.
Read-only repeatable-read transactions check the corpus and returned vector/text
bindings. Original metadata and vector hashes remain in memory; document embeddings
are not regenerated during serving. [Database setup and constraints](DATABASE_SETUP.md).

## Question-answering pipeline

Question/context → privacy and dependency checks → bounded model draft/search query
→ natural conversational draft → independent model release check, or local retrieval
→ source authorization/privacy/independent provenance → budgeted original passages
→ cited answer → citation and visible-output verification.

`generation.conversation.answer_turn` uses the existing model/provider for two bounded
calls. The first returns either a natural `reply` or a retrieval `query`, never both.
There are no conversational act categories or reply templates. Known application facts
support identity/operation answers; unknown account/runtime details must be acknowledged.
Natural clarification can ask about the actual missing referent rather than fixed choices.
Security definitions, explanations, controls, tests and compliance (including mixed turns)
and transformations/follow-ups about that guidance use the evidence path. Resolve the topic
from history and search the original source language; regenerate claims in the requested
language using current evidence/citations, not previous answers as proof. It never publishes an uncited draft/prefix alongside cited claims.

A conversational draft is privacy-checked before a separate `ConversationCheck` request.
That check receives the original context and draft, uses the same factual constraints and
returns only a strict approval boolean. Code requires approval before releasing any draft;
missing/rejected/malformed checks fail closed, without repair or a third call. This is a
semantic model gate, not a proof: both calls can make correlated classification errors.
No keyword blacklist or question list can provide a general semantic boundary for free
prose. Prompt injection, false approval and false rejection remain live-evaluation risks.
The existing RAG entry point/schema/verifier remain for controlled historical evaluators.

The unchanged retriever returns five original candidates. All are authorized, privacy
checked and independently validated before the evidence call. The interactive path
selects whole existing source spans in rank order within the remaining turn allowance,
retaining heading/context and original text. No paragraph rewrite, mid-span truncation,
neighbor substitution, source expansion or relevance-confidence threshold is introduced.
The final manifest allows only actually transmitted passage IDs, including when other
pages of the same chunk are omitted. Guessed IDs for unsent passages fail. The UI
reports limited evidence coverage; citations retain original page/offset provenance.
The legacy default still sends five complete chunks for historical evaluator continuity.

Both calls use fixed system and JSON human messages: history roles are untrusted data,
not message roles. The router receives original bounded context; its query is only a
privacy-checked search hint. Original question/history, including latest corrections,
remain in the evidence request; assistant answers never become source evidence.
No source, query or model string can install policy or create a citable ID.

Models select supplied passage IDs, never quotations/URLs/offsets. The verifier
rebuilds the map from independent originals and checks body/page correspondence.
Repeated text remains distinct by source location. Every claim requires citations;
invalid structure, status, citation or unsafe output rejects the entire answer.
Raw model gap text is replaced with fixed partial/insufficient-evidence notices.
`needs_context` instead requires one to three unique clarification codes selecting
fixed application questions (architecture, capabilities, data categories, access,
follow-up reference). No arbitrary question/advice strings cross this channel.
Optional conditional claims still require current citations; fixed question text
also passes output privacy checks. Guidance instructions require contextual
applicability and concrete input/action plus observable outcomes for requested tests.
Provenance does not establish semantic support, factual accuracy or compliance.

Provider settings, exact source permissions, reviewed instruction-pattern
exceptions, budgets, logging suppression and response checks are described in
[security controls](SECURITY_AND_EVALUATION.md#security-principles). Historical fixed-case observation is accessed through explicit evaluation entry
points, separate from normal generation signatures. A private context-local
diagnostics seam observes bounded messages/stages only while that evaluation
scope is active; fixed citation and invalid-answer rejection reasons remain in a
separate private scope without raw replies or public diagnostic fields. Historical model-copied quotation verification was
replaced by passage IDs; the [dated progress record](PROGRESS.md) preserves that
decision, comparisons and the unresolved semantic wording qualification.

## Data model

`knowledge.corpora`, `documents`, `chunks` and `embeddings` store immutable corpus
versions. Identity binds ordered source/snapshot metadata and embedding configuration.
Original chunk records remain lossless JSONB alongside relational identities,
text/body and vectors. Import validates readback before atomically switching the
active corpus; identical imports validate and reuse saved vectors. Prior corpora
remain retained. Numbered SQL migrations have checksum-checked history.

Migration/admin, import and read-only roles are separate. API startup never migrates,
imports or acquires assets. Independent filesystem snapshots remain citation
references. `embeddings.validation.validate_corpus` checks associations without
building a search store. Import/startup consume its plain entries; only the memory
index wrapper constructs Documents/store objects and validates their readback.
The RAG and benchmark reference loaders share snapshot-loading code while loading
originals independently of retrieved metadata; no reference cache or trust-boundary
collapse is introduced.

## Local API and frontend lifecycle

`/health` reports process health. `/ready` checks initialized local resources and
returns the startup inference flag; it does not contact Groq or verify quota/ZDR.
`/api/v1/questions` accepts a bounded message and optional bounded history. One worker initializes/reuses
resources and admits one operation without a queue. Cancellation/timeouts retain
the slot until actual work finishes; shutdown drains work and closes resources.
Startup/dependency failures require restart. [HTTP contracts](API.md).

React state holds exchanges; clear/reload removes display and context. Up to ten
recent successful exchanges supply text-only context, with at most 20 turns,
8,192 Unicode code points per turn and 12,000 history code points total. Long replies
can be omitted while preserving user facts; an oversized recent user turn stops
older selection. The UI displays per-message/total limits and included/omitted counts
for questions and replies. Failed inputs are never replayed automatically; successful
context before temporary failures is retained but marked `unconfirmed`. The marker is an
explicit warning against treating earlier application assumptions as current facts. The
current request/later restatements take precedence. Explicit retries use original snapshots;
a successful retry resolves its failed chain. `grounded` marks assistant text originating
from verified claims only as a routing cue, never source evidence. Both optional strict
boolean hints are untrusted; no source/citation checks can be bypassed through them.
The UI discloses uncertainty; reset/reload clears it with all tab state. Privacy/instruction
checks cover every included turn and assembled context before
routing; generated search hints receive the same checks. Bounded generated conversational
replies now join the original user text as untrusted history for referential follow-ups.
User facts survive omitted long replies; classification cannot restore obsolete facts. Query/provider/turn
budgets reject overflow without clipping. No history is stored by the backend. Native fetch applies bounds, deadlines, no-store, omitted
credentials and redirect rejection. Vite proxies the three existing API routes to
loopback FastAPI; there is no backend CORS expansion. React escapes model/source
text. Parsed HTTPS links reject credentials and suppress referrer/opener access.
No Markdown/HTML interpreter, remote media, persistent chats or automatic retry is
introduced. Production proxy configuration is still future work.

## Controlled private interactive inference

Strict backend `LOCAL_LIVE_INFERENCE_ENABLED` settings default false. Offline
startup accepts no Groq key; enabling inference requires a valid backend-only
credential configuration. Local validation is not provider authentication. Live wiring
requires both opted-in settings and a process-local session. API startup supplies
only the three approved source/edition/PDF-hash tuples; defaults remain empty.
HTTP input cannot install settings, transport or policy. After serialized-budget
validation, interactive calls dispatch without a local quota ledger/lifetime cap.
Only an actual provider 429 establishes a bounded retry-header cooldown; absent or
invalid headers do not invent delays or require restart. Local busy errors are 503,
provider rate limits 429. Controlled evaluation retains historical pacing/attempt
limits and conservative budget accounting, unreachable as an HTTP policy override.

Interactive calls individually use tokenized message/schema sizing, no 1,024 framing
charge or TPM safety deduction, with at most 8,000 estimated input + requested completion
and 64 KiB serialized bytes. No combined two-call quota or shared completion ceiling:
TurnBudget enforces at most two independently bounded calls and aggregates metrics.
Completion defaults/configuration remain at most 2,048 per call; evidence uses the
configured allowance, drafting at most 512 and review 128. Actual usage can exceed
input estimates because provider framing differs; complete usage consistency and the
requested completion cap remain enforced. Missing usage is unknown, not zero.
No reservation ledger or refunds remain. Groq enforces actual organization quotas;
the second request can receive a genuine 429. SDK serialization drift rejects before
transmission; context is never silently clipped to force a call through.
See [operator steps and exact scope](LOCAL_INFERENCE.md).

Local API workers emit one content-free `development_inference` record through the
existing Uvicorn INFO logger. Existing context-local diagnostics isolate turns/calls;
provider hooks supply only parsed numeric quota/usage/status, never body/header strings.
Records distinguish call failure from post-response verification, include call index,
purpose and elapsed time, and retain null for unknown counts. No debug endpoint, raw
logging, persistent app state, extra model call or retry/resume mechanism is introduced.
The frontend counts down only confirmed provider timing; send/retry remain disabled
until expiry, with no polling/autosubmit and no chat-reset bypass of the backend deadline.

## Evaluation and open decisions

The frozen retrieval benchmark, memory/SQL comparison and their limitations are
specified in [the benchmark guide](../backend/evaluation/README.md). Results are
Hit@5 93.33%, MRR@5 0.6333 (below 0.75), provenance integrity 100%; these do not
measure answer quality or security resistance. Preserve labels and baseline reports.

Open work: Phase 7 source-coverage, contextual/test-oracle semantic support and valid
clarification requirements from the closed final Phase 6 assessment, broader adversarial
evaluation, retention policy, and public serving/hosting controls (Phase 8). Corpus
redistribution remains distinct from the approved screenshot publication.
GraphRAG, hybrid search and infrastructure expansion require demonstrated need and
architectural approval. The project does not currently need microservices, an ORM,
a separate security framework or a generalized workflow engine.
