# Implementation Plan — MVP v1.0

Phases 0–5 are complete and accepted for the local MVP. Earlier milestone paragraphs
retain their historical scope/approval language; Phase 5 and PROGRESS.md record the
current state. Later phases remain plans. See [current setup and CLI reference](TECHNICAL_REFERENCE.md).

## Phase 0 — Project foundation

- Set up React, Vite, TypeScript and Tailwind CSS.
- Set up Python, FastAPI and development dependencies.
- Configure environment variables, Git exclusions and basic testing.
- Verify that both frontend and backend run locally.

## Phase 1 — Document ingestion

- Select 3–5 initial knowledge sources and verify licensing.
- Extract, normalize and chunk documents.
- Preserve source metadata and references.

Phase 1.2 local extraction and Phase 1.3 local chunking are complete and approved following independent review: 1,600-character chunks, 200-character target overlap, conservative structural boundaries, exact source spans, deterministic IDs and separate atomic output snapshots. No embeddings or retrieval are included. Phases 2.1 and 2.2 are approved for local development. Phase 2.3 in-memory storage is also approved. Phase 2.4 semantic retrieval is independently reviewed and approved. Phase 2.5 passed independent review and is approved as a reproducible baseline for local development. All Phase 2 implementation steps are complete; the complete Phase 2 learning session is complete. Persistence and LLM generation require further approval.

## Phase 2 — Embeddings and retrieval

- Select and test a local embedding model.
- Generate document embeddings.
- Implement in-memory vector storage and semantic retrieval.
- Evaluate retrieval quality.

Phase 2.1 implements pinned dependencies, secure acquisition of BGE-small-en-v1.5, local CPU model configuration, exact token validation and preflight of the existing 388 chunks. It does not generate corpus embeddings, rechunk documents or implement vector storage/retrieval. The approved, source-bound TOC embedding-input preprocessing resolves all 17 AISVS overflows without modifying snapshots. All 388 inputs fit; independent review passed and Phase 2.1 is approved for local development. Implementation results and review status are tracked in PROGRESS.md.

Phase 2.2 generates and validates embeddings for all 388 chunks in memory with the approved model/policy and batch size 8. It returns only a complete result; malformed output or failed batches expose no partial records. It does not implement vector storage, semantic retrieval, persistent embedding caching or rechunking. Performance, vector statistics, tests and review status are recorded in PROGRESS.md.

Phase 2.3 populates LangChain's built-in InMemoryVectorStore with all 388 precomputed vectors and their original chunk IDs, text, metadata and citation provenance. It performs no duplicate embedding generation and checks the complete index before returning it. Indexing time, memory, regression results and approval status are recorded in PROGRESS.md. Semantic retrieval and persistent storage remain outside this step.

Phase 2.4 uses LangChain's built-in scored similarity search with the approved local query embedding path. It returns the top five original chunks by default (k configurable from 1 to 20), including raw cosine scores and full provenance. The interactive CLI builds one index per session and reuses it for all questions. Focused correctness/validation/provenance tests and representative security-query results are recorded in PROGRESS.md; no reranking, hybrid search, thresholds, LLM generation, additional dependencies or persistent storage are included.

Phase 2.5 adds a frozen JSON dataset (40 questions split equally into development and held-out cases) and a lightweight Python runner over the unchanged retrieval pipeline. It measures grouped-evidence Hit@1/3/5, Recall@5, MRR@5, provenance integrity, unsupported-query behavior and latency. Held-out targets: Hit@5 ≥90%, MRR@5 ≥0.75 and 100% provenance integrity. Baseline results, missed labels and annotation limitations are documented in PROGRESS.md. No tuning, retrieval optimization, new dependency or LLM generation is included.

Phase 2 final approval: all five steps passed independent review and are approved for local development. The frozen held-out baseline is Hit@5 93.33%, MRR@5 0.6333 and provenance integrity 100%. The missed MRR target is accepted as an MVP limitation; incomplete annotations omit equivalent appendix evidence, while two labeled misses are genuine. Preserve the dataset and original results without adjusted held-out scores. Defer retrieval optimization until end-to-end RAG evaluation demonstrates a need. The complete Phase 2 learning session is complete; this milestone does not authorize further implementation.

## Phase 3 — Basic RAG

- Integrate Groq.
- Construct prompts using retrieved evidence.
- Generate grounded answers with citations.
- Handle insufficient evidence.

Phase 3 (3.1–3.5) is complete, independently reviewed and approved for local MVP development. The implementation uses one configurable GPT-OSS-120B/ChatGroq call, structured claims with application-defined passage IDs, local original-source verification, exact source authorization, heuristic privacy/injection checks, partial/insufficient responses and safe failures. Existing retrieval, source snapshots and the accepted frozen benchmark remain unchanged. The final review passed 659 backend tests without skips; all five authorized private live cases passed application verification, with 21 correct citations and one minor semantic wording qualification. Live inference remains disabled and default source policy empty. Broader semantic/security/evaluation limitations are preserved as Phase 7 tasks in PROGRESS.md. Subsequent phases, additional live requests, public redistribution and pushing need separate approval; the current task authorizes the Phase 3 Git commit only.

## Phase 4 — Persistence and API

- Configure local PostgreSQL with pgvector using Docker.
- Implement persistent knowledge storage.
- Expose question-answering API endpoints.

Approved milestones:

- **4.1:** Docker database setup, schema, checksum-checked migrations and transactional persistent corpus import — accepted. Implementation and verification are tracked in PROGRESS.md; setup is in DATABASE_SETUP.md.
- **4.2:** Exact PostgreSQL/pgvector retrieval and existing RAG integration — accepted. The original in-memory path and frozen benchmark remain preserved.
- **4.3:** FastAPI endpoints and end-to-end integration — accepted.

Phase 4 (4.1–4.3) passed final independent review and was committed/pushed as
`388aafa`. Live inference remains disabled and source authorization empty.

## Phase 5 — Frontend

- Build a simple React chat interface.
- Integrate the backend API.
- Display answers, citations, loading and error states.

Final review passed for the authorized local MVP scope: responsive memory-only chat with three editable
examples, privacy/context notices, local API proxy, connection checks, structured
claim/citation display, partial/insufficient responses and sanitized errors. No new
dependencies, conversation persistence, authentication or streaming. Verification
and remaining limitations are recorded in PROGRESS.md. Live inference stays disabled;
the user accepted the milestone and authorized the Phase 5 commit/push. Final verification passed 723 backend and 37 frontend tests, TypeScript checks and production build; the three user-reported live smoke tests are recorded in PROGRESS.md.

The separately approved controlled interactive local scope adds a default-off
backend opt-in, fixed exact-source policy, 65-second provider-attempt interval and
20-attempt process/session cap. It reuses the existing RAG controls and does not
start Phase 6. See LOCAL_INFERENCE.md for operator steps and authorization boundaries.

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
- Prepare the GitHub release after publication review; repository visibility changes require separate authorization.
- Verify free hosting options.
- Deploy the public MVP.

## Execution rules

- Implement one phase at a time.
- Include security, testing and evaluation throughout development.
- Explain implementation decisions and report test results.
- Update PROGRESS.md after each completed task.
- Wait for human approval before starting the next phase.
- Do not introduce additional technologies without justification.
