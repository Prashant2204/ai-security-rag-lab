# AI Security & Trust Platform

A local AI security knowledge assistant for developers building LLM applications,
RAG systems and AI agents. It combines React, FastAPI, local BGE embeddings and
PostgreSQL/pgvector hybrid retrieval with one structured Groq generation call.
Answers expose original source passages so readers can inspect the evidence.

**Status:** Phase 10 was independently approved and merged as a local development
checkpoint. Phase 9 established the evaluation baseline, content-free request tracing
and offline CI. Phase 10 retained the retrieval baseline and the verified guardrail
improvements. The system prompt revision was reverted after the live answer-quality gate
failed. Broader answer quality, security, multilingual reliability and public-service
readiness remain unverified. [Current checkpoint and checks](docs/PROGRESS.md#current-checkpoint)

## Application preview

These historical captures show earlier UI wording and limits. Current limits are in
the [API contract](docs/API.md#bounds-and-errors).

![AI security advisor explaining prompt injection with OWASP citations](docs/screenshots/prompt-injection-guidance.png)

*Prompt injection guidance with source citations (response excerpt).
[CC BY-SA 4.0 · credits and modifications](docs/SOURCES.md#screenshot-publication-notices).*

<details>
<summary>More examples</summary>

![AI security advisor showing least privilege and human approval recommendations](docs/screenshots/least-privilege-human-approval.png)

*Least privilege and human approval recommendations (response excerpt).
[CC BY-SA 4.0 · credits and Agentic attribution note](docs/SOURCES.md#screenshot-publication-notices).*

![Insufficient-evidence notice for an unsupported compliance assessment](docs/screenshots/insufficient-evidence.png)

*Application-controlled notice for an unsupported AISVS compliance assessment.
Repository-authored material in this image remains MIT.*

</details>

## Product scope

- Security-focused explanations, controls, checklists and suggested verification tests,
  grounded in authorized evidence when available; these are not executed tests or
  findings about the user's deployed system.
- Cited claims with expandable original excerpts, source editions and PDF page references.
- Fixed partial/insufficient-evidence notices and bounded clarification questions;
  genuine provider, privacy and validation failures remain separate errors.
- English-first operation, with contextual follow-ups and best-effort answers in other
  languages. Recent successful exchanges stay in tab memory. Clear or reload to remove
  them. Omission counts expose bounds.
- One evidence-bound generation request, without an LLM router, general-answer/free-refusal
  prose channel, tools, agent loop, retry/repair calls or persistent chat history.

The assistant is not a general chatbot, scanner, autonomous agent or compliance certification
service. No employee-advisor, multi-tenant, GraphRAG or public-service feature is implied by
this local checkpoint. Practical relevance, correct clarification and grounded test outcomes
are product objectives still subject to the [documented limitations](docs/SECURITY.md).
All unresolved problems and future improvements are centralized in [BACKLOG.md](BACKLOG.md).

## Architecture

```mermaid
flowchart LR
    UI[React chat] --> API[FastAPI]
    API --> RET[Authorized-source dense and BM25 retrieval]
    RET <--> DB[(Local PostgreSQL / pgvector)]
    RET --> CHECK[Source privacy provenance and passage packing]
    CHECK --> LLM[One structured Groq call]
    LLM --> VERIFY[Status citation and output checks]
    VERIFY --> UI
```

Private interactive RAG can use **909 chunks across five publications**.

- OWASP Top 10 for LLM Applications (2025)
- OWASP Artificial Intelligence Security Verification Standard (AISVS 1.01)
- OWASP Top 10 for Agentic Applications (2026)
- NCSC Guidelines for Secure AI System Development (v1.0)
- NIST AI 600-1, Generative Artificial Intelligence Profile (July 2024)

Two NCSC chunks with branding and one NIST contact block containing a publisher email stay
local. Offline retrieval retains all 912 chunks.
Only explicit trusted startup enables provider processing. [Design](docs/SYSTEM_DESIGN.md)
and [source permissions](docs/SOURCES.md) describe the separate boundaries.

## Getting started

Prerequisites: **Node.js 24 LTS/npm, Python 3.12, Git and Docker with Compose**.
The verified environment was Apple Silicon macOS. Obtain exact PDFs separately and
confirm applicable rights; the repository contains no corpus, model assets or transcripts.
The local-first €0 budget is not a promise of free hardware, provider quota or hosting.

Clone [the repository](https://github.com/Prashant2204/ai-security-rag-lab). With nvm,
run `nvm use` first. Preserve existing environment files; `VITE_` values are public.

Backend dependencies, from the repository root:

```sh
cd backend
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --only-binary=:all: -r requirements-dev.txt
[ -f .env ] || cp .env.example .env
```

Frontend dependencies, from another terminal at the repository root:

```sh
cd frontend
npm ci
[ -f .env ] || cp .env.example .env
```

Complete [first-time source/model/tokenizer and database preparation](docs/TECHNICAL_REFERENCE.md#first-time-corpus-and-asset-preparation)
before starting the API. Offline startup needs no Groq key; keep inference disabled.
Prepare NCSC/NIST with their documented chunk budgets, not the default all-source chunker.
Do not run memory generation/index commands as a prerequisite to SQL import.

Run these from the repository root in separate terminals after setup:

```sh
npm run db
```

```sh
npm run backend
```

```sh
npm run frontend
```

No root `npm install` is needed. `npm run dev` aliases the frontend. The scripts keep
local-only settings and do not enable inference. Open [the chat](http://127.0.0.1:5173)
and select **Check connection**. `/health` is process health; `/ready` checks initialized
local resources. Failed dependency setup requires correction and backend restart.

Open [Analytics](http://127.0.0.1:5173/analytics) for deterministic charts and
Performance Analyst chat over explicitly published local captures.
[Snapshot and browser smoke runbook](docs/TECHNICAL_REFERENCE.md#analytics-dashboard)

**Live inference defaults off.** For authorized nonsensitive private use, follow the
[opt-in/restart procedure](docs/TECHNICAL_REFERENCE.md#private-interactive-inference).
Credentials remain backend-only; readiness cannot verify Groq availability, quota or ZDR.
Stop servers with Ctrl+C. Stop the database with
`docker compose --env-file backend/.env stop db`; its volume remains intact.

## Documentation

| Document | Purpose |
| --- | --- |
| [Technical reference](docs/TECHNICAL_REFERENCE.md) | Current preparation, database/import, operation, diagnostics and checks |
| [System design](docs/SYSTEM_DESIGN.md) | Components, data flow, hybrid retrieval and context lifecycle |
| [API](docs/API.md) | Strict HTTP contracts, limits and failure semantics |
| [Security](docs/SECURITY.md) | Current application-enforced boundaries and residual risks |
| [Sources](docs/SOURCES.md) | Exact artifacts, licensing, processing permissions and screenshot notices |
| [Evaluation](docs/EVALUATION.md) | Frozen methods, reproducibility, failed experiments and dated results |
| [Progress](docs/PROGRESS.md) | Concise milestone/decision/commit record and current checkpoint |
| [Phase 10 plan](docs/PHASE_10_PLAN.md) | Archived scope and acceptance criteria |
| [Phase 12 plan](docs/PHASE_12_PLAN.md) | Judge calibration, analytics and orchestration research sequence |
| [Backlog](BACKLOG.md) | Sole list of unresolved problems and future improvements |
| [Agent instructions](AGENTS.md) | Repository contribution and review workflow |

## Security and license scope

Treat questions, history, sources and model output as untrusted. Do not submit secrets,
personal data or confidential material; heuristics can miss them or reject legitimate text.
Every generated claim requires current citations, but provenance does not prove relevance,
entailment, truth, completeness or compliance. The English retrieval pipeline makes
multilingual support best effort. Shared provider quotas and context bounds still apply.
Never expose local dev servers through public binds, tunnels or an unreviewed proxy.

Code and independent repository-authored documentation are [MIT](LICENSE). OWASP prose
is CC BY-SA 4.0, NCSC text OGL v3.0 and NIST material subject to the recorded Technical
Series terms. Publication/source licenses and project permissions are distinct. The two
response screenshots have separate approved CC BY-SA notices; that does not authorize
corpus/transcript release or imply source-project endorsement. Preserve the Agentic
attribution ambiguity and [exact source notices](docs/SOURCES.md).

Historical documentation is preserved at [commit 7afab22](https://github.com/Prashant2204/ai-security-rag-lab/tree/7afab22).
See the [contribution workflow](AGENTS.md). Use [GitHub private vulnerability reporting](https://github.com/Prashant2204/ai-security-rag-lab/security) for sensitive findings.
