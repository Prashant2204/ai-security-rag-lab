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

Start with **Git, Node.js 24 LTS (24.15 or later) with npm, and Python 3.12**. The steps
below were verified on Apple Silicon macOS. Choose synthetic verification for a
clean checkout, or prepare the approved corpus to run the local application.

### Install the pinned dependencies

Clone [the repository](https://github.com/Prashant2204/ai-security-rag-lab). If you use
nvm, run `nvm use` from the repository root. Then run:

```sh
(
  cd backend &&
  python3.12 -m venv .venv &&
  .venv/bin/python -m pip install --only-binary=:all: --no-deps -r requirements-dev.txt &&
  .venv/bin/python -m pip check
)
npm --prefix frontend ci --no-audit --no-fund
```

### Synthetic verification

Run the [offline quality checks](docs/TECHNICAL_REFERENCE.md#required-offline-checks)
and the [synthetic browser smoke](docs/TECHNICAL_REFERENCE.md#synthetic-browser-smoke).
The browser check uses Chrome and a separately installed Playwright module. It
starts and stops its own loopback servers and checks Advisor citations and reset,
dashboard and Analyst agreement, and missing-data states. This path uses fixtures
in place of Docker, PDFs, model assets and a provider key.

### Corpus-backed application

Install Docker with Compose and obtain the [five approved PDFs](docs/SOURCES.md#selected-editions-and-exact-identities)
separately. Complete [corpus, model, tokenizer and database preparation](docs/TECHNICAL_REFERENCE.md#first-time-corpus-and-asset-preparation).
That checklist starts PostgreSQL and imports the verified local corpus. Preserve
existing environment files. The backend uses `backend/.env`; `VITE_` values are public.

From the repository root, start the backend and frontend in separate terminals:

```sh
HF_HUB_OFFLINE=1 LOCAL_LIVE_INFERENCE_ENABLED=false npm run backend
```

```sh
npm run frontend
```

Open [the Advisor](http://127.0.0.1:5173) and select **Check connection**. `/health`
reports process health and `/ready` checks initialized local resources. Verify both
through the frontend proxy with `npm --prefix frontend run test:integration`. It also
checks that generation is disabled. See the [startup and troubleshooting runbook](docs/TECHNICAL_REFERENCE.md#configuration-and-troubleshooting).

Open [Analytics](http://127.0.0.1:5173/analytics) for deterministic charts and
Performance Analyst chat. `npm run backend` publishes Live operations from
normal Advisor requests. Use **Refresh snapshots** to read the latest capture.
[Snapshot runbook](docs/TECHNICAL_REFERENCE.md#analytics-dashboard)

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
