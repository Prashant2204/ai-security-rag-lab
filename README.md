# AI Security & Trust Platform

An early-stage project to build a RAG-based security and implementation advisor for developers and AI engineers working on LLM applications, RAG systems, agents and MCP integrations, initially focused on Germany and the EU.

The advisor is planned functionality. The current application provides a landing page and a backend health endpoint.

## Project goals

- Evidence-based AI security guidance.
- Context-aware security recommendations.
- Practical implementation guidance and verification tests.
- Reliable source citations.
- Security and privacy by design.

## Project status

Phase 0 — Project foundation complete. The frontend landing page and backend health endpoint run locally. RAG and advisor functionality are not implemented yet.

Source code is available in the public [GitHub repository](https://github.com/Prashant2204/ai-security-rag-lab). Development and testing are local-first, with a €0 initial infrastructure budget. A public web application is planned for a later milestone; no hosted service is available yet.

## Implemented and planned features

| Implemented in Phase 0 | Planned for later phases |
| --- | --- |
| English React landing page | Question answering over approved sources with verifiable citations |
| FastAPI `GET /health` process-health endpoint | Contextual recommendations, implementation guidance, checklists and suggested tests |
| Local environment configuration and dependency pins | Session-based follow-ups without persistent chat history |
| Basic Vitest and pytest tests | Ingestion, local embeddings, retrieval and PostgreSQL/pgvector persistence |
| Local setup and build commands | Groq integration, request validation and sensitive-data transmission controls |

No security-advisor capabilities have been implemented or evaluated. Evaluation percentages in the project documents are targets, not achieved results or security guarantees. GraphRAG, autonomous agents, multi-tenancy, automated security scanning and compliance certification are outside the initial MVP.

## Technology stack and architecture

A modular monolith backend with a separate frontend; modules are introduced incrementally.

| Area | Current foundation | Planned additions |
| --- | --- | --- |
| Frontend | React, TypeScript, Vite, Tailwind CSS | Chat interface and API integration |
| Backend | Python, FastAPI, Pydantic | LangChain and Groq |
| Knowledge storage | None | Local documents, local embeddings, in-memory index, then PostgreSQL with pgvector |
| Testing and tooling | pytest, Vitest, Python venv, npm lockfile | Docker where needed and GitHub Actions |

## Documentation

- [MVP requirements](docs/MVP_REQUIREMENTS.md)
- [System design](docs/SYSTEM_DESIGN.md)
- [Security and evaluation](docs/SECURITY_AND_EVALUATION.md)
- [Implementation plan](docs/IMPLEMENTATION_PLAN.md)
- [Project progress and review findings](docs/PROGRESS.md)

## Roadmap

Phase 0 is complete. Subsequent phases require approval before work starts.

1. Document ingestion and source licensing verification.
2. Local embeddings and in-memory retrieval.
3. Basic RAG with Groq, citations and insufficient-evidence handling.
4. PostgreSQL/pgvector persistence and question-answering API.
5. Frontend chat and API integration.
6. Contextual developer security guidance.
7. Security evaluation, baseline comparison and adversarial testing.
8. Reproducible release and public web deployment after release requirements are met.

## Local setup

Prerequisites: Git, Node.js 24 LTS with npm, and Python 3.12. Clone this repository and open its root directory before running the commands below. Setup has been verified with Node.js 24.22.2 and Python 3.12.3 on macOS; the commands shown use a POSIX shell. If you use nvm, run `nvm use` from the repository root.

Run the applications in separate terminals. Each setup block starts from the repository root. Copy environment examples only on first setup; preserve any existing `.env` files.

Frontend:

```sh
cd frontend
cp .env.example .env
npm ci
npm run dev
```

Open [the frontend](http://127.0.0.1:5173). Vite binds to loopback and fails if the port is occupied.

Backend:

```sh
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
cp .env.example .env
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Open [the health endpoint](http://127.0.0.1:8000/health) for `{"status":"ok"}` or [the API documentation](http://127.0.0.1:8000/docs). Stop either server with Ctrl+C. For subsequent starts, dependencies and environment files are already present; activate the backend environment and run the respective server command.

## Configuration and security

- `frontend/.env.example`: optional `VITE_APP_TITLE`. All `VITE_` values are public browser configuration; never place secrets here. Restart Vite after changing the file.
- `backend/.env.example`: optional `APP_NAME`, loaded from `backend/.env`. Existing process environment values take precedence.
- `.gitignore`: excludes local `.env` files, virtual environments, dependencies, caches and build output; retains safe `.env.example` files.
- No API keys or external services are needed for Phase 0. Both development servers bind to loopback by default. They are for local development.

## Important files

- `frontend/src/App.tsx`: simple English foundation page with an explicit availability notice.
- `frontend/src/index.css` and `frontend/vite.config.ts`: Tailwind styling, React/Vite integration and Vitest configuration.
- `frontend/package.json` and `frontend/package-lock.json`: commands, exact frontend dependency versions and dependency lockfile.
- `backend/app/main.py`: FastAPI application and typed `GET /health` response. This endpoint reports process health only.
- `backend/requirements.txt` and `backend/requirements-dev.txt`: pinned runtime and test dependencies, including transitive dependencies.
- `frontend/src/App.test.tsx` and `backend/tests/test_health.py`: foundation tests; `backend/pyproject.toml` configures pytest.

## Tests and checks

From `frontend/`:

```sh
npm test
npm run typecheck
npm run build
```

From `backend/`, with the virtual environment active:

```sh
python -m pytest
python -m pip check
```

Phase 0 verification on 2026-11-26: 2 Vitest tests and 3 pytest tests passed; TypeScript checking, production build and Python dependency checks passed. Local HTTP checks confirmed the frontend page and React module were served and `/health` returned `{"status":"ok"}`. npm audit reported zero known vulnerabilities at review time; a Python vulnerability scan was not performed. These checks do not establish the planned security capabilities.

## Current limitations

The frontend and backend run independently; API integration, chat, RAG, model calls, persistence and deployment belong to later phases. Full security acceptance evaluation has not been performed. Backend tests currently emit an upstream Starlette TestClient deprecation warning about its httpx integration; tests pass. npm also reported an unapproved install script for optional macOS dependency `fsevents`; installation, tests and builds succeeded without approving it. Public deployment security controls are still pending.

## Contributing

Read [AGENTS.md](AGENTS.md) and the relevant project documents before proposing changes. Keep changes small and within the approved phase, explain significant decisions, and add relevant tests. Run the checks above for affected components and update documentation after each milestone.

Use descriptive Conventional Commit messages, for example `feat(api): add health endpoint`, `test(frontend): verify landing page`, or `docs: clarify setup requirements`.

Before committing, inspect the complete file list and contents. Exclude secrets, personal information, local machine paths, environment files and unnecessary generated artifacts. Only include third-party documents after verifying redistribution rights. Report only implemented and evaluated capabilities; do not present planned security targets as achieved results.

## License

The application code and original project documentation are licensed under the [MIT License](LICENSE).

Third-party knowledge sources and software dependencies retain their own licensing terms; the project's MIT License does not relicense them. Verify each knowledge source's license and redistribution rights before adding its content to the repository. No third-party knowledge-source documents are included in the initial foundation.
