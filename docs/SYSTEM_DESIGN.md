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

Phase 1.2 implements a local CLI under `backend/app/ingestion/`, using pinned pypdf for the three explicitly approved PDF artifacts in `data/sources.json`. Original files remain in an externally supplied local input directory. The worker verifies the original hash and emits original/normalized text per page with source metadata and 1-based PDF page references. Structured section/control mapping, chunking and embeddings are not implemented.

Derived content stays under ignored `data/processed/<source-id>/<version>/runs/<run-id>/`. Each run contains `document.json` and `pages.jsonl`. A single atomic `current.json` pointer replacement publishes the complete pair after both files and their directory have been synchronized. Successful pointer replacement is the commit point. Before it, a failure leaves the old pointer unchanged. After it, a failed directory sync returns a committed `PublicationResult` with uncertain durability; it does not roll back publication or claim the run is unpublished. Readers resolve the pointer once using `current_output()` and use that immutable run for both reads. Prior runs remain available. No independent replacement of the two output files is performed.

Publication outcome is separate from extraction completeness: the CLI returns `complete` with confirmed publication, `failed` for validation/extraction/pre-commit failures, or `published_durability_uncertain` for a committed run whose final sync failed. Exit codes are 0, 1 and 2 respectively; a failed source takes precedence over uncertainty in a batch's exit code. The immutable document record continues to describe page extraction, and the CLI result describes publication.

The manifest loader checks the root, source/artifact collections, object entries, approvals and file collections before nested access, then applies the existing `Source` model to selected PDFs. Invalid structures, missing required selected-source fields, JSON decoding and depth errors are reported as `invalid_manifest` without raw validation details. No manifest schema or dependency change is required.

Each document is processed in a separate worker with minimal environment, OS CPU/file limits, live wall-time/RSS monitoring and parser-internal decoding/traversal budgets. These controls reduce risk but do not constitute a complete OS sandbox. Windows is not supported by this local extractor. Metadata records extraction completeness separately from warnings/empty-page quality review. Source redistribution approval remains separate from local extraction approval.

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
