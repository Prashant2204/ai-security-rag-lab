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
