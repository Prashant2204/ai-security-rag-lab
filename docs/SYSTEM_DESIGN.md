# System Design — MVP v1.0

## Architecture

Use a modular monolith with a separate React frontend and Python backend. Develop locally first and avoid unnecessary infrastructure.

Current status: Phases 0–4 are independently approved; Phase 5 passed final
review for the authorized local MVP scope. Database persistence, exact retrieval, shared-resource HTTP RAG
endpoints and a local React chat interface are available. Live generation defaults disabled,
with explicit opt-in for the separately approved private local scope. Earlier phase descriptions retain historical development context.

## Technology stack

- Frontend: React, Vite, TypeScript, Tailwind CSS.
- Backend: Python, FastAPI, Pydantic.
- AI framework: LangChain.
- LLM provider: Groq.
- Embeddings: BGE-small-en-v1.5, revision-pinned local CPU/FP32 inference through LangChain, batch size 8 (Phase 2.1).
- Initial vector storage: LangChain built-in InMemoryVectorStore with built-in scored similarity search (Phases 2.3–2.4).
- Persistent storage: Local PostgreSQL with pgvector.
- Document storage: Local filesystem.
- Testing: pytest and Vitest.
- Infrastructure: Docker where necessary.
- Phase 4.1–4.2 database access: pinned Psycopg 3/pgvector Python adaptation, direct SQL, explicit migrations and read-only exact cosine retrieval.
- Version control and CI/CD: GitHub and GitHub Actions.

## Document ingestion pipeline

Source documents → Extraction → Normalization → Metadata → Chunking → Embeddings → Vector storage.

Run ingestion independently from question answering. Preserve source URLs, document versions, licenses, section references and content hashes.

Phase 1.2 implements a local CLI under `backend/app/ingestion/`, using pinned pypdf for the three explicitly approved PDF artifacts in `data/sources.json`. Original files remain in an externally supplied local input directory. The worker verifies the original hash and emits original/normalized text per page with source metadata and 1-based PDF page references. Phase 1.3 adds heuristic section/control mapping and chunking, complete and approved following independent re-review. Phase 2.1 adds local model setup and token preflight; Phase 2.2 adds validated corpus generation in memory. Phase 2.3 adds the built-in in-memory store; Phase 2.4 adds semantic retrieval; Phase 4 adds database persistence and serving.

Derived content stays under ignored `data/processed/<source-id>/<version>/runs/<run-id>/`. Each run contains `document.json` and `pages.jsonl`. A single atomic `current.json` pointer replacement publishes the complete pair after both files and their directory have been synchronized. Successful pointer replacement is the commit point. Before it, a failure leaves the old pointer unchanged. After it, a failed directory sync returns a committed `PublicationResult` with uncertain durability; it does not roll back publication or claim the run is unpublished. Readers resolve the pointer once using `current_output()` and use that immutable run for both reads. Prior runs remain available. No independent replacement of the two output files is performed.

Publication outcome is separate from extraction completeness: the CLI returns `complete` with confirmed publication, `failed` for validation/extraction/pre-commit failures, or `published_durability_uncertain` for a committed run whose final sync failed. Exit codes are 0, 1 and 2 respectively; a failed source takes precedence over uncertainty in a batch's exit code. The immutable document record continues to describe page extraction, and the CLI result describes publication.

The manifest loader checks the root, source/artifact collections, object entries, approvals and file collections before nested access, then applies the existing `Source` model to selected PDFs. Invalid structures, missing required selected-source fields, JSON decoding and depth errors are reported as `invalid_manifest` without raw validation details. No manifest schema or dependency change is required.

Each document is processed in a separate worker with minimal environment, OS CPU/file limits, live wall-time/RSS monitoring and parser-internal decoding/traversal budgets. These controls reduce risk but do not constitute a complete OS sandbox. Windows is not supported by this local extractor. Metadata records extraction completeness separately from warnings/empty-page quality review. Source redistribution approval remains separate from local extraction approval.

### Local chunking — Phase 1.3

`python -m app.ingestion.chunking` validates one immutable extraction snapshot per approved source, constructs a document-wide view with exact page mappings and removes only narrowly matched page-edge boilerplate. Original extraction records are unchanged. Recognized risk/chapter/subsection boundaries and AISVS numeric/`AC.*` control rows guide packing. `AD.*` inventory headings and reference sections remain distinct context. Oversized units split at paragraph, line, sentence, word or finally character boundaries; chunks can cross PDF pages.

Review fixes recognize the observed LLM03 `Sample Attack Scenarios` boundary so attack examples do not inherit mitigation context. `pdf.read_bounded()` is shared by extraction-pointer and chunking snapshot reads, using nonblocking/no-follow open flags, descriptor-level regular-file validation and bounded reads. `current_output()` caps pointer input at 1,024 bytes and sanitizes malformed/non-regular pointer failures as `invalid_output_pointer`; chunking maps them to `invalid_extraction_snapshot`. Publication and commit-point semantics are unchanged.

The initial maximum is 1,600 characters including repeated heading/control context, with up to 200 target overlap within split units. No overlap is added across distinct sections or intact packed controls. Character counting uses Python Unicode code points, not tokens. Phase 2.1 selects BGE-small-en-v1.5 and validates complete-input token lengths; 17 original AISVS chunks exceed its 512-token limit. The approved TOC-only embedding view now resolves those overflows, preserving existing snapshots.

`ChunkConfig`, `PageSpan`, `ChunkSpan`, `HeadingContext` and `ChunkRecord` are Pydantic records in `models.py`; the small chunking flow is in `chunking.py`. Source spans index normalized `PageRecord.text` with zero-based half-open offsets. Body-relative offsets make page separators distinguishable from source text. Repeated heading context has independent source spans; its pages are not silently added to body citations. All retained characters must appear in chunk-body span unions and all removed characters must appear in explicit excluded ranges. Any mismatch prevents publication. Control IDs and source spelling are preserved without inventing canonical versions or repairing table geometry.

Chunk IDs are SHA-256 over canonical chunk content, source metadata, extraction-content hash, source positions and algorithm/configuration. Random run IDs, time and machine paths are excluded. Outputs are separate immutable snapshots at `data/processed/<source-id>/<version>/chunking/runs/<run-id>/{chunks.jsonl,chunking.json}` with their own `current.json`. The existing `publish()` commit/durability mechanism publishes the pair. Readers resolve this pointer once; the extraction pointer is untouched. The report includes `chunks.jsonl` SHA-256, source/configuration, size distribution, exclusions, exact coverage, overlap and review warnings. No new dependencies or services are introduced.

### Local embeddings and token preflight — Phase 2.1

`backend/app/embeddings/` contains a fixed model configuration, allowlisted acquisition with pinned SHA-256 verification, an offline CPU wrapper around LangChain's `HuggingFaceEmbeddings`, and a read-only chunk-snapshot preflight CLI. Model files are published as a verified directory under ignored `data/models/`; source/extraction/chunk files are untouched. The wrapper uses 384 dimensions, FP32, normalization and batch size 8. This setup requires no remote inference. Phase 2.3 adds the in-memory index described below; the Phase 2.4 CLI provides local retrieval; Phase 4 adds persistence and HTTP serving.

Preflight validates snapshot hashes, deterministic chunk IDs, approved source metadata, body/heading provenance and exact coverage against existing normalized pages. It resolves each current pointer once. It does not rerun structural chunking. The model tokenizer counts assembled chunk text after the exact pinned preprocessing, with special tokens and query instructions included. Both application prechecks and an inference-time comparison against actual unpadded input IDs prevent silent truncation. Over 512 tokens fails before inference; no automatic splitting, dropping or limit extension occurs.

A synthetic batch of eight maximum-length inputs verifies inference and measures memory. Only the preflight report is written, under ignored `data/embedding-preflight/`. All 388 current embedding inputs fit after TOC-only preprocessing; 17 original chunk texts remain above the limit and are preserved unchanged. Phase 2.1 is independently reviewed and approved for local development. Phase 2.2 adds the bounded generation step described below. Model revision, file hashes, runtime versions and the requirements-file hash are recorded for reproducibility; floating-point identity across devices/versions is not promised.

### Verified TOC embedding views

`preprocessing.py` and `toc-policy.json` define `aisvs-1.01-toc-leaders-v1`. The scope pins the AISVS source ID, edition, PDF hash, extraction-content hash, normalized-page hashes and half-open TOC ranges on pages 2–5. A complete label/dot-leader/page-number line must match in both the chunk body and its verified source page. Only the dot span is replaced with a space; headings, identifiers, target page numbers and prose remain present. Invalid in-scope provenance fails closed; out-of-scope text is unchanged.

A frozen `ChunkInput` contains a separate embedding view, original/transformed text hashes and original-coordinate replacement records. Canonical `ChunkRecord` objects are not modified. Preflight obtains the already validated pages with the chunk snapshot, then uses this view for counting. `LocalEmbeddings.embed_chunks(chunks, pages)` follows the same path before the existing token guard and LangChain inference. Raw string and query APIs cannot authorize TOC transformations without provenance.

The embedding configuration fingerprint hashes the model/tokenizer artifacts, runtime versions, CPU/FP32/eager-attention settings, dimensions, normalization, token limit, batch size, base text preparation, query instruction and the full versioned TOC policy/rule. Per-chunk original, embedding-view and LangChain-input hashes are separate from immutable chunk IDs. Citation offsets always address original chunk/page text. No vector storage, retrieval or automatic rechunking is added.

### Memory-only corpus generation — Phase 2.2

`generation.generate_corpus(model, sources, processed_root)` resolves and validates all source snapshots once, prepares the source-bound embedding views and checks complete input token counts before starting inference. It requires exactly 388 current chunks and unique source/chunk IDs. Prepared views are sent through the approved local LangChain wrapper in batches of eight, including the final smaller batch. The existing actual-token guard remains active.

A complete configuration is captured at the start; its canonical SHA-256 fingerprint is checked before/after every batch and before returning. Private pending records are created only from batches with matching vector counts and independently validated 384-dimensional finite, nonzero, normalized vectors. Final count/order/fingerprint checks complete before one `CorpusEmbeddings` result is returned. No generator, partial result callback, vector output file or shared index exposes intermediate batches. Failures produce fixed sanitized errors and no completed result.

Frozen `ChunkEmbedding` records link vectors to source/version, immutable chunk-file hash, chunk ID and input/configuration hashes. The original citation spans remain in that unchanged snapshot. A digest of ordered association metadata plus actual FP32 vector-byte hashes is reported for auditing. The result is an in-process batch value, not a vector-store abstraction; it has no similarity search, persistence or cache API.

The CLI `python -m app.embeddings generate` prints only completed metrics or one error. It releases vectors when the process exits. Metrics-only summaries may be retained under ignored `data/embedding-generation/`; those summaries cannot reload the vectors. No dependencies, model settings or preprocessing policy changes are introduced.

### Built-in in-memory vector storage — Phase 2.3

`indexing.build_index` uses LangChain's built-in `InMemoryVectorStore` directly. It receives the completed approved corpus, validates the original snapshot identities and every chunk/vector/input/configuration association, constructs LangChain `Document` objects and populates the store's public dictionary. The installed version does not accept precomputed vectors via an `add_embeddings` method, and `add_documents` would re-embed them. No custom store, embedding replay adapter, new dependency or generic storage abstraction is introduced.

The store retains the original chunk IDs/text and the complete original chunk record as JSON-compatible metadata, with separate `embedding` metadata for fingerprint and hashes. The source-bound preprocessing is used only to verify the vector input hashes; transformed text never replaces stored citation text. Construction recomputes the approved ordered vector association digest and validates `get_by_ids` round trips and stored vector equality before returning the store. All intermediate objects stay local on failure.

`python -m app.embeddings index` runs corpus generation once followed by index construction, then prints metrics only. Vectors and documents remain in memory and vanish on process exit. The separate Phase 2.4 CLI provides the application query path; Phase 2.5 provides retrieval evaluation; this CLI does not persist its index; Phase 4 adds separate database persistence. The store is mutable because it is the built-in LangChain object; callers must use the verified construction path rather than arbitrary mutation. Future dependency updates must preserve its dictionary schema and pass the focused integration tests.

### Built-in semantic retrieval — Phase 2.4

`retrieval.retrieve(store, question, k=5)` validates k (integer 1–20), delegates query counting/preparation to the approved embedding wrapper, checks configuration compatibility, and calls the built-in `InMemoryVectorStore.similarity_search_with_score`. LangChain performs cosine scoring and ordering. The application only attaches rank numbers and returns original documents/provenance with finite scores; it does not compute its own similarity, rerank or impose a score threshold.

Results contain original chunk ID/text and complete copied metadata, so existing citation coordinates remain valid and returned objects cannot accidentally mutate stored provenance. The model wrapper applies the query instruction once and retains exact-token/actual-input guards. Index fingerprint mismatch, invalid/oversized queries, malformed backend output and backend failures receive sanitized errors without partial results.

`python -m app.embeddings query --k 5` performs one model load, one corpus generation and one index build before entering a question loop. Invalid questions do not rebuild the index. `/exit` or EOF terminates the session, releasing the index. No question history, vector persistence, LLM generation or outbound model request is added. Example output under ignored `data/retrieval/` is an explicit local test artifact, not automatic user-query logging.

### Database-backed semantic retrieval — Phase 4.2

The minimal `Retriever.retrieve(question, k=5)` contract uses the same evidence
format as the original in-memory store. The public retrieval function retains the
unchanged memory implementation and dispatches database instances to
`storage.retrieval.PostgresRetriever`; RAG prompt preparation uses this same seam.
No provider/prompt/citation/security algorithm or response schema changes.

Startup verifies the selected corpus identity and every persisted vector association
against independent local files using the existing validator. Only original metadata
and vector hashes remain in memory afterward. Queries use the unchanged BGE wrapper
and parameterized SQL cosine distance, without approximate indexes, thresholds,
reranking or fallback. A repeatable-read/read-only transaction checks corpus
consistency and compares selected evidence/vector bindings against the validated
snapshot before returning all results. The backend pins one corpus until explicitly
reopened, preserving matching local citation references across later imports.

The read-only role and bounded statements reuse the Phase 4.1 connection setup.
The CLI uses a caller-owned synchronous connection; Phase 4.3 adds shared-resource
API lifecycle and admission control. `answer_question` still receives independent
original chunk/page references, enforces top-five evidence and all original
privacy/authorization/citation/output checks, and keeps live generation disabled.
The frozen evaluator now supports `--backend postgres`; the default memory path
and original reports/labels remain preserved. Setup and limits are documented in
[DATABASE_SETUP.md](DATABASE_SETUP.md); measured parity/resources are in PROGRESS.md.

### Retrieval evaluation — Phase 2.5

`python -m app.embeddings.evaluation` reads the frozen JSON labels, validates their source hashes, exact normalized-page spans and complete overlapping-chunk memberships against separately loaded snapshots, then builds one approved index. It calls the unchanged retrieval function with k=5 for each question. Metrics separate development from held-out cases and unsupported from supported queries. Each independent evidence group receives recall credit once; original text and full citation metadata are checked for every result. The runner emits a complete report without vectors or source paragraphs. Label/runner documentation is in `backend/evaluation/README.md`; local generated reports remain ignored. No additional framework, ranking logic, abstention mechanism or persistence is introduced.

All Phase 2 steps (2.1–2.5) are independently reviewed and approved for local development. The frozen evaluation baseline reproduced all 200 ranked chunk associations and cosine scores exactly in an offline review run. Held-out Hit@5 is 93.33%, MRR@5 is 0.6333 and provenance integrity is 100%. The missed MRR target is an accepted MVP limitation; incomplete equivalence labels also under-credit useful appendix evidence. Retrieval has no answerability/abstention mechanism. Preserve the current architecture and frozen artifacts; consider retrieval optimization only if later end-to-end RAG evaluation demonstrates a need. Phase 3 now implements the single-call RAG pipeline below; broader context extraction and contextual advisor features remain planned; Phase 4.3 implements serving APIs.

## Question-answering pipeline

Historical Phase 3 completion record: Phase 3 was finally approved for local MVP development. The passage-ID pipeline passed 659 backend tests and a five-case private live evaluation; default live transport remains disabled and source authorization empty. Phase 3 private permissions applied only to the approved cases; the subsequent interactive local extension is documented in LOCAL_INFERENCE.md. Provenance does not prove semantic support; broader robustness and one minor wording qualification are Phase 7 tasks. The milestone descriptions below retain their original development context; current status and authorization are recorded in PROGRESS.md.

Historical Phase 3.1–3.5 implementation sequence (current local opt-in is described in the Phase 5 section below): Phase 3 architecture and the provider foundation were independently reviewed and approved. `backend/app/generation/provider.py` uses ChatGroq with a configurable GPT-OSS 120B default and native strict JSON schema responses. Plain functions and Pydantic records define backend settings, claims, selected passage IDs and response status/gaps. HTTPX mock transports exercise the actual provider integration without a live request path.

Credentials load explicitly from the backend `.env` or process environment without mutating embedding offline settings. Calls have bounded input/completion budgets, fixed endpoint, disabled tracing/payload logging, explicit timeouts, no retries, no streaming and sanitized failures. The schema establishes structural validity only. External transmission approval, licensing and ZDR remain unresolved before live inference can be enabled. The first later live evaluation must use five questions before a broader benchmark. See [technical settings/tests](TECHNICAL_REFERENCE.md#configuration-and-provider-implementation), [current local opt-in](LOCAL_INFERENCE.md) and [dated review records](PROGRESS.md).

Phase 3.2 is independently reviewed and approved. `generation.prompts.prepare_request` validates the question locally, calls the unchanged retriever with k=5, requires exact source/edition/PDF-hash authorization for every result, scans each chunk and the assembled data, and formats a fixed ChatPromptTemplate system message plus JSON human message. It returns messages and a separate deep-copied `E1`–`E5` citation map, preserving rank/text/provenance. Only question, application-assigned passage IDs and a lossless representation of original chunk text enter the outgoing data. Existing nonblank source spans are labelled `E1.P1`, `E1.P2`, etc.; heading prefixes, joining text and whitespace-only spans remain uncitable context. The original five chunks and metadata remain unchanged locally. Default authorization is empty; tests supply trusted synthetic policies. Missing authorization or flagged content stops preparation before a provider can be invoked. Privacy/injection detection remains heuristic.

Phase 3.3 `generation.rag.answer_question` composes preparation, independent original-reference checks, one mock-only ChatGroq call and all-or-nothing response verification. `load_references` reuses existing snapshot validation. Models select only application-assigned passage IDs. The verifier rebuilds their request-local map from independent original nonblank source spans, rejects unknown IDs, and obtains quotations/offsets locally. Body/page mappings must still agree with normalized original page text. Repeated text remains distinguishable by span identity; no new segmentation or quote-search repair occurs. Citation URLs/editions/pages are resolved locally; headings/synthetic prefixes alone cannot support a citation, and synthetic page separators receive no invented offsets. Every answer claim requires citations. Status consistency is enforced; model gap text is replaced with fixed notices to prevent uncited assertions outside claims. Passage identity and exact provenance do not prove factual correctness, entailment, relevance or answerability; broader passage citations still need manual semantic review. There is no second LLM call, repair, retrieval optimization, API or persistent state.

`python -m app.generation` offers a synthetic-only local CLI with existing offline BGE embeddings, built-in in-memory storage and mocked ChatGroq. Its five authored pages and synthetic policy never approve or load the real corpus. A default mechanical citation fixture or optional bounded/schema-validated JSON fixture tests the full path. This is not a live-generation or answer-quality evaluation. Phase 3.3 is independently reviewed and approved; live inference remains unapproved. The broader production pipeline below is not deployed.

Phase 3.4 adds no new module boundary or dependency. The existing verifier reuses privacy checks with explicit provider settings on visible claim/excerpt text and rejects normalized full-template echoes. The existing preparation path allows only constrained read-only questions about the literal ignore-previous-instructions example to bypass the instruction-phrase heuristic, while keeping full privacy checks, document checks and fixed JSON roles. The final assembled payload receives privacy checks; instruction checks are per field. New tests reuse synthetic fixtures across the complete one-call path. Unsupported/conflicting evidence guidance is in the fixed prompt; semantic detection, model obedience, entailment and false-refusal rates still require live evaluation. No judge model, semantic threshold, guardrail framework, retrieval optimization or extra generation call is added. Phase 3.4 is independently reviewed and approved for mocked-only use. [Phase 3.5 preparation](PHASE_3_5_EVALUATION_PLAN.md) documents token-budget measurements and outstanding licensing/account/live-approval prerequisites. The authorized budget fix uses a pinned offline tokenizer through the existing runtime, byte-charged schema overhead and framing reserve. Numeric usage/reservations/timing are separate application metadata; no model schema or retrieval change. Live transports are prepared behind a false code gate, and source permissions remain empty. Budget/usage/dormant-transport preparation is independently reviewed and approved for offline use. The separately authorized cases 4/5 correction awaits review.

Target pipeline (context extraction is planned for Phase 6):

User question → Input validation → Context extraction → Query embedding → Evidence retrieval → Prompt construction → Outbound sensitive-data authorization checks → LLM generation → Citation and response verification → Answer.

Validate requests and prevent unauthorized sensitive-data transmission before calling Groq.

Conversation context is session-based, without persistent chat history. English is the initial supported language.

## Backend modules

- API
- Ingestion
- Embeddings
- Storage
- Retrieval
- Context
- Generation
- Verification
- Security

Create modules incrementally as needed.

## Data model

### Phase 4.1 — persistent import

Local Docker PostgreSQL/pgvector now stores immutable corpus versions in four
tables: `knowledge.corpora`, `documents`, `chunks` and `embeddings`. Corpus identity
binds ordered source/snapshot metadata and the embedding configuration. Original
chunk records remain lossless JSONB with indexed relational identities, original
text/body and normalized 384-dimensional FP32 vectors. A transaction validates
readback before switching the unique active corpus; identical imports validate
and reuse vectors without inference. Prior corpora remain retained. Numbered,
checksum-checked SQL migrations have a separate technical history table.

The import CLI reuses existing validators and generation, including the current
in-memory index builder only for vector-association/provenance validation. This
import step does not itself perform retrieval or RAG. Independent reference snapshots
and PDFs remain on the filesystem. Migration/admin, import and read-only roles
are separated; no API startup migration/import or source authorization is added.
See [database setup](DATABASE_SETUP.md) for resource bounds and limitations.
Milestone 4.2 adds the database retrieval path described above; 4.3 adds shared-resource API integration.

Three initial entities:

- Documents: source metadata and version information.
- Chunks: extracted content and source references.
- Embeddings: vectors linked to document chunks and embedding models.

## Extensibility

Use a common retrieval interface and evidence format so that GraphRAG and hybrid retrieval can be introduced later without rewriting the application.

## Deployment

1. Local development and evaluation.
2. Open-source GitHub release with reproducible setup.
3. Public MVP deployment.

Vercel is the preferred frontend hosting provider and a candidate for hosting FastAPI. A free managed PostgreSQL service may be introduced for public deployment.

Target initial infrastructure cost: €0.

## Open decisions

- Broader generation authorization and evaluation beyond the accepted scoped private cases. The current GPT-OSS integration, local embeddings, retrieval, persistence and API are implemented; live inference defaults disabled; the private interactive opt-in is separately approved.
- Public redistribution rights and attribution resolution for selected knowledge sources.
- Public API/deployment controls; local contracts are documented in API.md.
- Public backend and database hosting.

Resolve these through implementation and testing.

Do not introduce Next.js, NestJS, Neo4j, LangGraph, Supabase, AWS or microservices during initial local development.

The cases 4/5 correction adds no model/dependency/retrieval change. The existing preparation validator distinguishes explicit private classifications from ordinary discussion and permits two exactly pinned reviewed chunks through the instruction heuristic only. These constants bind source/edition/PDF/chunk/original-text hash; permissions stay separate and all evidence remains untrusted JSON. Existing independent-reference and response validation still apply. `generation.evaluation` contains only fixed case-4 constants and safe observation helpers. A trusted local dictionary sink is bound to the exact question and fixed system/roles, receives flags/fixed codes before rejected content is suppressed, and changes no enforcement or live/source settings. Public results never include rejected model text or automatic evaluation observations.

## Phase 4.3 — local FastAPI lifecycle

FastAPI now exposes `/health`, `/ready` and `/api/v1/questions`. One dedicated
worker initializes and reuses the model, generation tokenizer, validated database
retriever and independent citation references. It admits one operation without a
waiting queue; cancellation/timeouts retain the slot until actual work finishes.
Readiness checks local configuration and pinned corpus consistency without inference.
Failures require restart; health remains independent. Strict nested schemas, an
8-KiB pre-parse body limit, four request intake slots, bounded body/SQL/provider
waiting and sanitized errors preserve existing fail-closed RAG protections.
Live inference defaults disabled and source authorization empty. See [API.md](API.md)
for contracts, timeouts, setup and limitations. No authentication, persistent
conversation, frontend integration or new framework is introduced.


## Phase 5 — local React chat

React component state holds display-only exchanges, with no browser storage or
history transmission. `api.ts` sends the original current question only, applies
Unicode-code-point/serialized-UTF-8 bounds, uses explicit timeouts and checks the
response fields used for display. The backend remains authoritative for validation,
privacy, source authorization and verified output. Requests omit credentials, reject
redirects and bypass browser caching; question retries require user action.

The Vite development proxy forwards only the three existing API routes to loopback
port 8000, avoiding backend CORS changes. Health/readiness are checked sequentially
on mount or explicit user action, never polled during generation. Readiness does not
establish generation permission. React escapes all model/source text; no raw HTML,
Markdown renderer, embedded remote media or generated links are interpreted. Citation
links require a parsed HTTPS URL without credentials and suppress referrer/opener
access. Source provenance does not establish semantic support. Production reverse
proxy configuration and public release controls remain future work.


## Controlled private interactive inference — 2026-11-29

Explicit strict backend startup opt-in defaults false and is read once with the
existing key loader. API resources select the fixed three source/edition/PDF-hash
tuples only when enabled; default policy remains empty. The provider requires both
opted-in settings and a process-local session; runtime mutation of the legacy default
constant does not enable transport. The existing complete RAG validation path is
unchanged apart from carrying that trusted session to the provider request hook.

A locked monotonic admission counter, after exact serialized-budget validation,
reserves each attempt immediately before dispatch: 65-second minimum interval,
20 attempts per process, failures charged, no queue or retries. Bounded provider
quota headers may extend the deadline; unusable quota data stops the session.
Local peer/Host/Origin checks precede body handling. Readiness adds only a safe
generation-enabled boolean; frontend policy and credentials never enter requests.
See [LOCAL_INFERENCE.md](LOCAL_INFERENCE.md) for exact operator steps, authorization,
attribution conditions, remaining limitations and offline checks. No deployment,
new dependency, persistent conversation or account-wide quota service is introduced.
