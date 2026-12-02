# AI Security & Trust Platform

Explore AI security risks and implementation controls with answers linked to OWASP source evidence. This local RAG application combines a React chat interface, FastAPI and pgvector retrieval so developers can inspect both a response and its supporting passages.

**Status:** Dedicated AI security knowledge assistant: one evidence-bound generation call after hybrid retrieval, with application-controlled insufficient-evidence notices. Phase 7.5 is independently approved as a local portfolio MVP checkpoint, with limited successful manual checks; comprehensive quality/security acceptance remains unresolved. Private inference requires backend opt-in and is disabled by default. Public hosting remains planned.

## Application preview

![AI security advisor explaining prompt injection and showing the first mitigation with OWASP LLM Top 10 and AISVS citations](docs/screenshots/prompt-injection-guidance.png)

*Prompt injection guidance with source citations (response excerpt). [CC BY-SA 4.0 · credits and modifications](docs/TECHNICAL_REFERENCE.md#screenshot-publication-notices).*

<details>
<summary>More examples</summary>

![AI security advisor showing least privilege and human approval recommendations with Agentic Top 10 and AISVS citations](docs/screenshots/least-privilege-human-approval.png)

*Least privilege and human approval recommendations (response excerpt). [CC BY-SA 4.0 · credits and Agentic attribution note](docs/TECHNICAL_REFERENCE.md#screenshot-publication-notices).*

![AI security advisor displaying an insufficient-evidence notice for a question about compliance with every OWASP AISVS requirement](docs/screenshots/insufficient-evidence.png)

*Insufficient evidence for an unsupported compliance assessment. The fixed application notice is repository-authored content under MIT.*

</details>

## Implemented features

- Responsive React chat with editable example questions, privacy guidance and clear connection/error states.
- Security-focused answers and contextual follow-ups with citations; requested-language answers are best effort. No general-answer or uncited conversational channel.
- Structured claims with expandable source citations, original excerpts, editions and PDF pages.
- Explicit partial-answer and insufficient-evidence responses.
- Fixed clarification questions for missing application context, distinct from missing source evidence.
- Bounded recent conversation context in frontend memory, with clear/reload reset and stateless backend requests.
- Local PDF extraction/chunking, pinned BGE embeddings and PostgreSQL/pgvector retrieval.
- Stateless FastAPI endpoints with bounded requests and independently checked citation provenance.
- Controlled private Groq inference: default-off opt-in, exact source authorization, single-call evidence-bound RAG and actual provider cooldown handling; no artificial interactive session cap.

Up to ten recent successful exchanges supply bounded text context. Long replies and oversized/older messages may be omitted; the UI shows how many prior questions fit. Earlier assistant answers are untrusted context, not source evidence. Clear or reload removes the conversation.

## Architecture

```mermaid
flowchart LR
    UI[React chat] --> API[FastAPI]
    API --> INPUT[Question validation and privacy checks]
    INPUT --> RET[Local BGE and BM25 hybrid retrieval]
    RET <--> DB[(PostgreSQL / pgvector)]
    RET --> OUT[Source authorization and outbound validation]
    OUT --> LLM[Groq: explicit private opt-in]
    LLM --> VERIFY[Citation and output verification]
    VERIFY --> API
    API --> UI
```

Original questions and confirmed user context drive retrieval; bounded original history remains in generation. Earlier answers are never evidence. Privacy, source authorization, provenance and budgets are checked before the single model call. Ingestion and corpus import are separate local setup steps. [Detailed architecture](docs/SYSTEM_DESIGN.md).

## Technology stack

| Area | Technologies |
| --- | --- |
| Frontend | React, TypeScript, Vite, Tailwind CSS |
| Backend / RAG | Python, FastAPI, Pydantic, LangChain, ChatGroq |
| Retrieval / storage | Sentence Transformers, BGE-small-en-v1.5, PostgreSQL, pgvector |
| Tooling | pytest, Vitest, Testing Library, Docker Compose |

## Verification

Dated verification below distinguishes historical full suites, focused offline checks and live findings.

| Evidence | Recorded result |
| --- | --- |
| Backend suite | 765 passed, no skips; existing local assets/disposable PostgreSQL enabled, provider responses mocked |
| Frontend checks | 49 tests passed; TypeScript/production build passed, including Phase 6.3 review fixes |
| Phase 6.3 preflight | All eight prepared inputs passed offline privacy/provenance/provider-budget checks; correction/follow-up/reset context exercised with synthetic replies |
| Frozen 40-question retrieval benchmark | Phase 5.5 reproduced memory/PostgreSQL: Hit@5 93.33%, MRR@5 0.6333; provenance 100%; original ranks/scores unchanged. Not repeated or altered in Phase 6.3 |
| Phase 6.5 offline verification | Revised natural draft/review flow: 335 focused backend and 66 frontend checks; TypeScript/build passed. Mocked decisions verify gates, not semantic quality; manual acceptance remains unresolved |
| Final Phase 6 live assessment | Four calls, three verified replies then reset rejection; S5 not run. Limited test-format improvement, unresolved contextual/clarification quality; 12,296 actual tokens |
| Phase 7.2 local retrieval (2026-12-01) | Pilot Hit@5 57.14% → 71.43%; held-out Hit@5 93.33% unchanged, MRR 0.6333 → 0.6222. 314 affected checks passed; no live LLM inference. [Results and limits](backend/evaluation/README.md#phase-72-retrieval-evaluation-and-improvement) |
| Phase 7.5 offline checks (2026-12-01) | 514 focused backend and 68 frontend tests passed; TypeScript/build passed. Mocked routing verifies contracts, not live behaviour. [Scope and limitations](docs/PROGRESS.md#phase-75--ai-behaviour-and-simplification--2026-12-01) |
| Single-call RAG checks (2026-12-02) | 868 backend and 59 frontend tests passed; TypeScript/build passed. Offline mocks verify release controls, not semantic answer quality. [Record](docs/PROGRESS.md#phase-75--single-call-evidence-bound-rag--2026-12-02) |
| Manual live smoke tests | Three user-reported successful local tests; not an independent accuracy benchmark |

MRR@5 is below the 0.75 target. Labels omit some equivalent evidence; the benchmark does not measure answer quality or security resistance. See [methodology](backend/evaluation/README.md), [technical results](docs/TECHNICAL_REFERENCE.md#current-limitations-and-historical-evaluation) and [review history](docs/PROGRESS.md).

## Getting started

Prerequisites: Git, **Node.js 24 LTS/npm**, **Python 3.12**, and **Docker with Compose**. Setup was verified on Apple Silicon macOS; consult the [technical reference](docs/TECHNICAL_REFERENCE.md#first-time-corpus-and-asset-preparation) for platform and resource limits.

Clone [the repository](https://github.com/Prashant2204/ai-security-rag-lab) and run each block from its root. With nvm, run `nvm use` first. Preserve existing `.env` files; `VITE_` configuration is public and must contain no secrets.

**1. Install dependencies and create local configuration.**

Backend:

```sh
cd backend
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --only-binary=:all: -r requirements-dev.txt
[ -f .env ] || cp .env.example .env
```

Frontend, from another terminal at the repository root:

```sh
cd frontend
npm ci
[ -f .env ] || cp .env.example .env
```

**2. Prepare the local corpus and database.** Follow the ordered [first-time preparation checklist](docs/TECHNICAL_REFERENCE.md#first-time-corpus-and-asset-preparation): obtain the exact source PDFs separately, extract/chunk, acquire pinned model/tokenizer assets, then configure, migrate and import the database. These artifacts are not included in Git. Offline startup needs no Groq API key; leave it unset or empty while inference is disabled. A valid backend-only credential configuration is required before enabling inference.

**3. Start the application.** Run these commands from the repository root; no root
`npm install` is needed. Start the configured database with Docker Desktop running:

```sh
npm run db
```

Backend terminal, from the repository root:

```sh
npm run backend
```

Frontend terminal, from the repository root:

```sh
npm run frontend
```

`npm run dev` is also an alias for the frontend. Keep the backend and frontend in
separate terminals at the repository root. The scripts preserve the existing
local-only server settings and do not enable live inference.

Open [the chat](http://127.0.0.1:5173) and select **Check connection**. [Health](http://127.0.0.1:8000/health) reports process health; `/ready` checks local resources. Failed dependency setup requires a backend restart after correction.

**Live inference is disabled by default.** Ready resources do not enable answers or certify Groq availability. For authorized private testing, follow the [explicit opt-in and restart guide](docs/LOCAL_INFERENCE.md). Keep credentials backend-only, confirm source/account conditions, and submit no sensitive information.

Stop application servers with Ctrl+C. Stop the database with `docker compose --env-file backend/.env stop db` from the repository root; its volume is retained.

## Documentation

- [Technical reference and CLI workflows](docs/TECHNICAL_REFERENCE.md) · [database setup/import](docs/DATABASE_SETUP.md)
- [API contracts and troubleshooting](docs/API.md) · [controlled private inference](docs/LOCAL_INFERENCE.md)
- [System design](docs/SYSTEM_DESIGN.md) · [security and evaluation](docs/SECURITY_AND_EVALUATION.md)
- [Requirements](docs/MVP_REQUIREMENTS.md) · [roadmap](docs/IMPLEMENTATION_PLAN.md) · [progress and review record](docs/PROGRESS.md)
- [Developer checks](docs/TECHNICAL_REFERENCE.md#tests-and-checks) · [retrieval benchmark](backend/evaluation/README.md)

## Knowledge sources

The local Phase 7.1 pilot contains **5 PDFs / 912 chunks**: the original 388 OWASP chunks (LLM Top 10 **2025**, AISVS **1.01**, Agentic Top 10 **2026**), plus NCSC secure AI development **1.0** (114) and NIST AI **600-1, July 2024** (410). Exact identities, credits and license evidence are in [data/sources.json](data/sources.json); [pilot results and chunk-quality limits](backend/evaluation/README.md#phase-71-local-corpus-pilot) remain distinct from answer-quality acceptance.

OWASP source prose is governed by **CC BY-SA 4.0**, NCSC text by **OGL v3.0**, and NIST material by its recorded Technical Series reuse terms, separately from the application license. The two added sources are approved for local processing only; their external transmission and public redistribution remain unapproved. No OWASP endorsement is implied. The two response screenshots use the approved screenshot-specific notices, including disclosure of the Agentic attribution ambiguity. This does not authorize publication of the corpus or additional source excerpts. See [source/license conditions](docs/LOCAL_INFERENCE.md#exact-source-and-license-scope) and the [verified source credits and screenshot licenses](docs/TECHNICAL_REFERENCE.md#verified-source-attribution-and-screenshot-licensing).

## Security and limitations

- Treat questions, source documents and model output as untrusted. Application checks enforce privacy/source boundaries and validate provenance/output; prompts alone are not the security boundary.
- Privacy/injection checks are heuristic and may miss sensitive data or reject legitimate questions. Do not submit secrets, personal data or confidential material.
- Citation provenance does not prove semantic support, factual correctness or compliance. The advisor is not a compliance assessment or security certification.
- Every generated answer claim requires verified citations. Citation validity does not prove relevance or entailment; [release boundary](docs/SECURITY_AND_EVALUATION.md#evidence-bound-output--phase-75).
- Local development only: no authentication, streaming, persistent conversations or public deployment controls. Never expose the dev servers through public binds or tunnels.
- Quota/session controls are process-local; restarting does not reset shared Groq quotas. Global ZDR/account state is operator-confirmed, not verified by readiness.
- PDF processing has no OCR/table reconstruction and is not an OS sandbox. [Detailed trust boundaries and release requirements](docs/SECURITY_AND_EVALUATION.md).

## Roadmap

**Completed:** Phase 5.5 technical debt fixes and code simplification; all nine findings passed independent review. Phase 6 implementation milestone: contextual generation contract, fixed-code clarification, bounded ephemeral conversation handling and private rejection diagnostics; independent implementation review approved.

**Phase 6.5:** The maintainer reports natural conversation, longer sessions, basic multilingual interaction and provider rate handling work. Final corrections for citation-required security follow-ups/translations and context continuity after failures are offline verified; final manual acceptance remains pending.

**Phase 7.5:** The single-call security knowledge pipeline supersedes the four-mode experiment. [Current contract](docs/SYSTEM_DESIGN.md#question-answering-pipeline), [release boundary](docs/SECURITY_AND_EVALUATION.md#evidence-bound-output--phase-75) and [verification](docs/PROGRESS.md#phase-75--single-call-evidence-bound-rag--2026-12-02).

**Quality acceptance unresolved:** Phase 6 implementation completion does not establish overall advisor-quality acceptance. The final approved assessment closed after reset output failed verification on call four; S5 was not run. No further Phase 6 optimization is planned. Phase 7 must address demonstrated source-coverage, contextual guidance, test-oracle support and valid clarification limitations before broader quality claims, followed by reproducible public deployment after security and source-rights requirements are resolved. See the [implementation plan](docs/IMPLEMENTATION_PLAN.md) and [Phase 6 evaluation record](docs/PHASE_6_EVALUATION_PLAN.md).

## License and contributions

Application code and independent repository-authored documentation use the [MIT License](LICENSE). Third-party source notices retain their original terms; the response screenshots have separate CC BY-SA 4.0 terms in the [asset notice](docs/TECHNICAL_REFERENCE.md#screenshot-publication-notices). Dependencies, models and knowledge sources retain their own licenses.

Contributions should follow [AGENTS.md](AGENTS.md): read the relevant design docs, keep changes focused, use Conventional Commits, run affected checks and update documentation. Exclude credentials, personal information, unauthorized documents and generated artifacts. Please report security vulnerabilities privately through the repository's Security tab → Report a vulnerability. Do not disclose vulnerabilities in public issues.
