# System Design — MVP v1.0

## Architecture

Use a modular monolith with a separate React frontend and Python backend. Develop locally first and avoid unnecessary infrastructure.

## Technology stack

- Frontend: React, Vite, TypeScript, Tailwind CSS.
- Backend: Python, FastAPI, Pydantic.
- AI framework: LangChain.
- LLM provider: Groq.
- Embeddings: Small local embedding model.
- Initial vector storage: In-memory vector index.
- Persistent storage: Local PostgreSQL with pgvector.
- Document storage: Local filesystem.
- Testing: pytest and Vitest.
- Infrastructure: Docker where necessary.
- Version control and CI/CD: GitHub and GitHub Actions.

## Document ingestion pipeline

Source documents → Extraction → Normalization → Metadata → Chunking → Embeddings → Vector storage.

Run ingestion independently from question answering. Preserve source URLs, document versions, licenses, section references and content hashes.

Phase 1.2 implements a local CLI under `backend/app/ingestion/`, using pinned pypdf for the three explicitly approved PDF artifacts in `data/sources.json`. Original files remain in an externally supplied local input directory. The worker verifies the original hash and emits original/normalized text per page with source metadata and 1-based PDF page references. Phase 1.3 adds heuristic section/control mapping and chunking, complete and approved following independent re-review. Embeddings remain unimplemented.

Derived content stays under ignored `data/processed/<source-id>/<version>/runs/<run-id>/`. Each run contains `document.json` and `pages.jsonl`. A single atomic `current.json` pointer replacement publishes the complete pair after both files and their directory have been synchronized. Successful pointer replacement is the commit point. Before it, a failure leaves the old pointer unchanged. After it, a failed directory sync returns a committed `PublicationResult` with uncertain durability; it does not roll back publication or claim the run is unpublished. Readers resolve the pointer once using `current_output()` and use that immutable run for both reads. Prior runs remain available. No independent replacement of the two output files is performed.

Publication outcome is separate from extraction completeness: the CLI returns `complete` with confirmed publication, `failed` for validation/extraction/pre-commit failures, or `published_durability_uncertain` for a committed run whose final sync failed. Exit codes are 0, 1 and 2 respectively; a failed source takes precedence over uncertainty in a batch's exit code. The immutable document record continues to describe page extraction, and the CLI result describes publication.

The manifest loader checks the root, source/artifact collections, object entries, approvals and file collections before nested access, then applies the existing `Source` model to selected PDFs. Invalid structures, missing required selected-source fields, JSON decoding and depth errors are reported as `invalid_manifest` without raw validation details. No manifest schema or dependency change is required.

Each document is processed in a separate worker with minimal environment, OS CPU/file limits, live wall-time/RSS monitoring and parser-internal decoding/traversal budgets. These controls reduce risk but do not constitute a complete OS sandbox. Windows is not supported by this local extractor. Metadata records extraction completeness separately from warnings/empty-page quality review. Source redistribution approval remains separate from local extraction approval.

### Local chunking — Phase 1.3

`python -m app.ingestion.chunking` validates one immutable extraction snapshot per approved source, constructs a document-wide view with exact page mappings and removes only narrowly matched page-edge boilerplate. Original extraction records are unchanged. Recognized risk/chapter/subsection boundaries and AISVS numeric/`AC.*` control rows guide packing. `AD.*` inventory headings and reference sections remain distinct context. Oversized units split at paragraph, line, sentence, word or finally character boundaries; chunks can cross PDF pages.

Review fixes recognize the observed LLM03 `Sample Attack Scenarios` boundary so attack examples do not inherit mitigation context. `pdf.read_bounded()` is shared by extraction-pointer and chunking snapshot reads, using nonblocking/no-follow open flags, descriptor-level regular-file validation and bounded reads. `current_output()` caps pointer input at 1,024 bytes and sanitizes malformed/non-regular pointer failures as `invalid_output_pointer`; chunking maps them to `invalid_extraction_snapshot`. Publication and commit-point semantics are unchanged.

The initial maximum is 1,600 characters including repeated heading/control context, with up to 200 target overlap within split units. No overlap is added across distinct sections or intact packed controls. Character counting uses Python Unicode code points, not tokens. The embedding model/tokenizer remains open and must later validate exact complete-input token lengths before embedding.

`ChunkConfig`, `PageSpan`, `ChunkSpan`, `HeadingContext` and `ChunkRecord` are Pydantic records in `models.py`; the small chunking flow is in `chunking.py`. Source spans index normalized `PageRecord.text` with zero-based half-open offsets. Body-relative offsets make page separators distinguishable from source text. Repeated heading context has independent source spans; its pages are not silently added to body citations. All retained characters must appear in chunk-body span unions and all removed characters must appear in explicit excluded ranges. Any mismatch prevents publication. Control IDs and source spelling are preserved without inventing canonical versions or repairing table geometry.

Chunk IDs are SHA-256 over canonical chunk content, source metadata, extraction-content hash, source positions and algorithm/configuration. Random run IDs, time and machine paths are excluded. Outputs are separate immutable snapshots at `data/processed/<source-id>/<version>/chunking/runs/<run-id>/{chunks.jsonl,chunking.json}` with their own `current.json`. The existing `publish()` commit/durability mechanism publishes the pair. Readers resolve this pointer once; the extraction pointer is untouched. The report includes `chunks.jsonl` SHA-256, source/configuration, size distribution, exclusions, exact coverage, overlap and review warnings. No new dependencies or services are introduced.

## Question-answering pipeline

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

- Exact generation and embedding models.
- Initial document selection and licensing verification.
- Detailed API contracts.
- Public backend and database hosting.

Resolve these through implementation and testing.

Do not introduce Next.js, NestJS, Neo4j, LangGraph, Supabase, AWS or microservices during initial local development.
