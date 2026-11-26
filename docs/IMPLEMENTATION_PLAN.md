# Implementation Plan — MVP v1.0

## Phase 0 — Project foundation

- Set up React, Vite, TypeScript and Tailwind CSS.
- Set up Python, FastAPI and development dependencies.
- Configure environment variables, Git exclusions and basic testing.
- Verify that both frontend and backend run locally.

## Phase 1 — Document ingestion

- Select 3–5 initial knowledge sources and verify licensing.
- Extract, normalize and chunk documents.
- Preserve source metadata and references.

Phase 1.2 local extraction and Phase 1.3 local chunking are complete and approved following independent review: 1,600-character chunks, 200-character target overlap, conservative structural boundaries, exact source spans, deterministic IDs and separate atomic output snapshots. No embeddings or retrieval are included. Phase 2 requires separate approval before work starts.

## Phase 2 — Embeddings and retrieval

- Select and test a local embedding model.
- Generate document embeddings.
- Implement in-memory vector storage and semantic retrieval.
- Evaluate retrieval quality.

## Phase 3 — Basic RAG

- Integrate Groq.
- Construct prompts using retrieved evidence.
- Generate grounded answers with citations.
- Handle insufficient evidence.

## Phase 4 — Persistence and API

- Configure local PostgreSQL with pgvector using Docker.
- Implement persistent knowledge storage.
- Expose question-answering API endpoints.

## Phase 5 — Frontend

- Build a simple React chat interface.
- Integrate the backend API.
- Display answers, citations, loading and error states.

## Phase 6 — Developer security advisor

- Introduce application context management.
- Implement contextual security recommendations.
- Generate implementation guidance, checklists and suggested tests.

## Phase 7 — Evaluation and security

- Evaluate against the agreed acceptance criteria.
- Compare RAG against a standard LLM baseline.
- Perform adversarial testing and fix identified weaknesses.

## Phase 8 — Release and deployment

- Prepare reproducible setup instructions.
- Prepare the GitHub release; the repository is public from the beginning.
- Verify free hosting options.
- Deploy the public MVP.

## Execution rules

- Implement one phase at a time.
- Include security, testing and evaluation throughout development.
- Explain implementation decisions and report test results.
- Update PROGRESS.md after each completed task.
- Wait for human approval before starting the next phase.
- Do not introduce additional technologies without justification.
