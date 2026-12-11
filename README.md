# AI Security & Trust Platform

[![Local MVP v0.1.0](https://img.shields.io/badge/Local%20MVP-v0.1.0-176b78)](https://github.com/Prashant2204/ai-security-rag-lab/tree/v0.1.0)
[![Offline quality checks on main](https://github.com/Prashant2204/ai-security-rag-lab/actions/workflows/ci.yml/badge.svg?branch=main&event=push)](https://github.com/Prashant2204/ai-security-rag-lab/actions/workflows/ci.yml?query=branch%3Amain+event%3Apush)
[![Code license MIT](https://img.shields.io/badge/Code%20license-MIT-334155)](LICENSE)

A local **AI Security Advisor** for developers building LLM applications, RAG systems, and AI agents.
Ask about a risk or control and inspect the source passage behind each cited claim. Use the suggested
controls and verification steps to review your own implementation.

The repository is also an **AI engineering research lab**. It records how retrieval, answer validation,
observability, and performance behave under reproducible tests and experiments, including failed results.

**v0.1.0 is the independently reviewed local MVP**, completing the Phase 0–13 roadmap. Post-merge CI
passed on the tagged revision. [Release record](docs/PROGRESS.md#current-checkpoint) ·
[Verified CI run](https://github.com/Prashant2204/ai-security-rag-lab/actions/runs/48841448435/job/150203372741)

[Getting started](#getting-started) · [Architecture](#architecture) · [Validation and research](#validation-and-research)

## Application preview

![Security Advisor showing a live response excerpt on prompt-injection defenses with three OWASP citations](docs/screenshots/security-advisor-live.png)

*Security Advisor response excerpt captured with live Groq inference enabled. The visible citations point to PDF page 8 of the OWASP Top 10 for LLM Applications (2025).*
[OWASP attribution and CC BY-SA 4.0 notice](docs/SOURCES.md#live-security-advisor-preview)

<details>
<summary>Analytics Dashboard and Performance Analyst</summary>

![Advisor analytics on Mock replay with latency, sample counts, and unavailable reported tokens](docs/screenshots/analytics-dashboard-mock.png)

*The dashboard can display Live operations, Mock replay, or Historical evaluation. The selected mock snapshot reports 42 ms p95 over two requests.*

![Performance Analyst showing deterministic analysis and matching the mock dashboard’s 42 ms p95](docs/screenshots/performance-analyst-mock.png)

*The Analyst explains the selected mock snapshot using the same measurements as the chart.*
[Synthetic preview provenance](docs/SOURCES.md#synthetic-readme-previews)

</details>

## Engineering highlights

- **Reproducible corpus.** Verify approved PDFs against a source manifest, extract pages, and chunk by section
  and control while preserving original citation spans. Generate pinned BGE embeddings on the local CPU.
  [Ingestion and embedding design](docs/SYSTEM_DESIGN.md#ingestion-and-embedding-preparation)
- **Hybrid retrieval and verified citations.** Fuse pgvector cosine results with local BM25 and exact control
  matches. Application code checks source eligibility, privacy, and provenance before packing evidence, then
  validates structured output and resolves citations against the original passages.
  [Request flow](docs/SYSTEM_DESIGN.md#single-call-question-pipeline)
- **Local observability.** The standard backend launcher starts a bounded process that publishes
  content-free aggregates to Live operations. The dashboard identifies missing measurements. The default
  Performance Analyst reads the selected snapshot and answers deterministically.
  [Analytics runbook](docs/TECHNICAL_REFERENCE.md#analytics-dashboard)
- **Measured optimization.** The exact query-embedding cache reduced encoder calls from **96 to 20**
  in a paired 96-request mock replay. The recorded request bodies and retrieval comparisons matched.
  [Cache measurements](docs/EVALUATION.md#phase-114--serving-query-embedding-cache)

## Architecture

```mermaid
flowchart TB
    subgraph Local["Trusted local development"]
        UI["React UI<br/>Advisor · Dashboard · Analyst"] --> API["FastAPI · loopback<br/>Input and evidence checks<br/>Output and citation verification"]
        API --> Retrieval["Hybrid retrieval<br/>BGE · BM25 · control IDs"]
        Retrieval --> DB[("PostgreSQL / pgvector")]
        API -->|Advisor diagnostics| Publisher["Bounded snapshot publisher"]
        Publisher --> Snapshots[("Local analytics snapshots")]
        Snapshots -->|Validated snapshots| API
    end
    API <-->|Opt-in generation| Groq["Groq · hosted GPT-OSS-120B"]
```

The backend checks requests and evidence before an opt-in structured Groq call, then verifies the
response and its citations locally. Citation verification confirms that cited passages come from
the evidence sent with the request. Assessing whether those passages support each claim still
requires judgment. The backend uses LangChain’s `ChatGroq` for generation and
`HuggingFaceEmbeddings` for local BGE embeddings. Offline setup extracts, chunks, and embeds
separately supplied PDFs before importing them into PostgreSQL. Docker Compose runs the database.
The API, ingestion, and local encoder run on the host.
[Detailed system design](docs/SYSTEM_DESIGN.md) · [API contract](docs/API.md)

## Getting started

Use **Git, Node.js 24 LTS (24.15 or later) with npm, and Python 3.12**.
Both setup paths were verified on Apple Silicon macOS.
For Ubuntu x64 offline checks, use the [CPU-wheel install step](docs/TECHNICAL_REFERENCE.md#required-offline-checks).

### Install the pinned dependencies

```sh
git clone https://github.com/Prashant2204/ai-security-rag-lab.git
cd ai-security-rag-lab
# To reproduce the tagged release: git switch --detach v0.1.0
# If you use nvm: nvm use
(
  cd backend &&
  python3.12 -m venv .venv &&
  .venv/bin/python -m pip install --only-binary=:all: --no-deps -r requirements-dev.txt &&
  .venv/bin/python -m pip check
)
npm --prefix frontend ci --no-audit --no-fund
```

### Synthetic verification

Run the [offline quality checks](docs/TECHNICAL_REFERENCE.md#required-offline-checks) and the
[synthetic browser smoke](docs/TECHNICAL_REFERENCE.md#synthetic-browser-smoke). The scripted Chrome and
Playwright smoke checks citations, conversation reset, and dashboard–Analyst agreement, then shuts down
its loopback servers. These checks use fixtures in place of Docker, PDFs, model assets, and provider credentials.

### Corpus-backed application

Install Docker with Compose and obtain the [five pinned PDFs](docs/SOURCES.md#selected-editions-and-exact-identities)
separately. Follow the [corpus, model, tokenizer, and database setup](docs/TECHNICAL_REFERENCE.md#first-time-corpus-and-asset-preparation).
Preserve existing environment files and keep credentials in the backend.

From the repository root, start the servers in separate terminals:

```sh
HF_HUB_OFFLINE=1 LOCAL_LIVE_INFERENCE_ENABLED=false npm run backend
```

```sh
npm run frontend
```

Open [the Advisor](http://127.0.0.1:5173) and select **Check connection**. Run
`npm --prefix frontend run test:integration` to verify local health, readiness, and disabled generation
through the frontend proxy. [Analytics](http://127.0.0.1:5173/analytics) reads saved snapshots through
**Refresh snapshots**. See the [startup runbook](docs/TECHNICAL_REFERENCE.md#configuration-and-troubleshooting)
for troubleshooting and the [private inference procedure](docs/TECHNICAL_REFERENCE.md#private-interactive-inference)
for the separate opt-in.

## Validation and research

- **Release verification.** Clean-checkout backend and frontend regression suites, the build, and the synthetic
  Chrome smoke passed. GitHub Actions records a revision-bound CI summary and runs separate PR secret and
  dependency scans. Known dependency advisories remain tracked for restricted local use.
  [Acceptance evidence](docs/EVALUATION.md#phase-135--final-local-closeout-verification) ·
  [Dependency maintenance](BACKLOG.md#b18--dependency-advisory-maintenance)
- **Evaluation outcomes.** Frozen datasets measure retrieval and evidence coverage, and recorded Judge
  assessments can be replayed offline. The experimental LLM-as-a-Judge missed calibration gates.
  Independent human adjudication of the Judge and broader answer-quality assessment remain open.
  [Judge closeout](docs/EVALUATION.md#phase-122-closeout)
- **Isolated experiments.** LangGraph matched direct Python on 12 controlled fixtures. The LangSmith pilot
  evaluated hosted trace export. In serving, the LangSmith SDK explicitly suppresses Advisor tracing.
  The live Analyst pilot missed its relevance gate. The shipped Analyst uses deterministic analysis.
  [Orchestration and tracing](docs/PROGRESS.md#phase-124--langgraph-and-langsmith-experiments) ·
  [Analyst closeout](docs/EVALUATION.md#phase-123-closeout)

## Technology stack

**Core**

![Python](https://img.shields.io/badge/Python-334155?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-334155?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-334155?logo=react&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-334155?logo=postgresql&logoColor=white)

| Layer | Technologies |
| --- | --- |
| UI and API | React, TypeScript, Vite, Tailwind CSS · Python, FastAPI, Pydantic, Uvicorn |
| Retrieval and generation | pypdf, LangChain integrations, BGE with Sentence Transformers and PyTorch on CPU, Groq |
| Data and verification | PostgreSQL, pgvector, Psycopg, Docker Compose · pytest, Vitest, Playwright, GitHub Actions |

**Research integrations**

![LangGraph](https://img.shields.io/badge/LangGraph-475569)
![LangSmith hosted tracing](https://img.shields.io/badge/LangSmith%20hosted%20tracing-475569)

## Sources, security, and contributing

The selected corpus uses five separately supplied publications: OWASP Top 10 for LLM Applications,
OWASP AISVS, OWASP Top 10 for Agentic Applications, NCSC secure AI system development guidelines,
and NIST AI 600-1. The source ledger records exact editions, licenses, and the distinction between local
ingestion, approved private transmission, and publication. [Source ledger](docs/SOURCES.md)

Use the MVP on trusted loopback for local development. Live generation defaults off. Explicit opt-in
allows the backend to send eligible questions, recent context, and selected source excerpts to Groq.
Keep secrets, personal data, and confidential material out of requests. Citation checks establish
provenance. Review applicability and correctness yourself. English retrieval is the verified focus,
with broader multilingual behavior and public-service readiness still open.
[Security boundaries and limitations](docs/SECURITY.md)

Application code and independent repository-authored documentation are [MIT](LICENSE).
Third-party sources and historical screenshots retain their [separate terms and credits](docs/SOURCES.md#screenshot-publication-record).
Use the [backlog](BACKLOG.md) to find open work and the [repository workflow](AGENTS.md) to prepare a change.
Use [GitHub private vulnerability reporting](https://github.com/Prashant2204/ai-security-rag-lab/security)
for sensitive findings.
