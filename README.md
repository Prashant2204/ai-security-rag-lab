# AI Security & Trust Platform

An early-stage project to build a RAG-based security and implementation advisor for developers and AI engineers working on LLM applications, RAG systems, agents and MCP integrations, initially focused on Germany and the EU.

The advisor is planned functionality. The current application provides a landing page, a backend health endpoint, a local PDF extraction CLI and local document chunking.

## Project goals

- Evidence-based AI security guidance.
- Context-aware security recommendations.
- Practical implementation guidance and verification tests.
- Reliable source citations.
- Security and privacy by design.

## Project status

Phase 1.3 document chunking is complete and approved following independent re-review. All three approved PDF editions have been extracted and chunked locally. Phase 2 has not started; embeddings, retrieval, RAG and advisor functionality are not implemented. Public redistribution of source documents or derived content remains unapproved.

Source code is available in the public [GitHub repository](https://github.com/Prashant2204/ai-security-rag-lab). Development and testing are local-first, with a €0 initial infrastructure budget. A public web application is planned for a later milestone; no hosted service is available yet.

## Implemented and planned features

| Implemented | Planned for later phases |
| --- | --- |
| English React landing page | Question answering over approved sources with verifiable citations |
| FastAPI `GET /health` process-health endpoint | Contextual recommendations, implementation guidance, checklists and suggested tests |
| Local environment configuration and dependency pins | Session-based follow-ups without persistent chat history |
| Basic Vitest and pytest tests | Local embeddings, retrieval and PostgreSQL/pgvector persistence |
| Local setup and build commands | Groq integration, request validation and sensitive-data transmission controls |
| Bounded PDF extraction and local chunks with headings, control IDs and page/text spans | Embeddings and retrieval |

No security-advisor capabilities have been implemented or evaluated. Evaluation percentages in the project documents are targets, not achieved results or security guarantees. GraphRAG, autonomous agents, multi-tenancy, automated security scanning and compliance certification are outside the initial MVP.

## Technology stack and architecture

A modular monolith backend with a separate frontend; modules are introduced incrementally.

| Area | Current foundation | Planned additions |
| --- | --- | --- |
| Frontend | React, TypeScript, Vite, Tailwind CSS | Chat interface and API integration |
| Backend | Python, FastAPI, Pydantic, pypdf | LangChain and Groq |
| Knowledge storage | Source metadata and ignored local extraction snapshots | Local embeddings, in-memory index, then PostgreSQL with pgvector |
| Testing and tooling | pytest, Vitest, Python venv, npm lockfile | Docker where needed and GitHub Actions |

## Documentation

- [MVP requirements](docs/MVP_REQUIREMENTS.md)
- [System design](docs/SYSTEM_DESIGN.md)
- [Security and evaluation](docs/SECURITY_AND_EVALUATION.md)
- [Implementation plan](docs/IMPLEMENTATION_PLAN.md)
- [Project progress and review findings](docs/PROGRESS.md)
- [Knowledge-source inventory and licensing evidence](data/sources.json)

## Roadmap

Phase 0, Phase 1.2 local extraction and Phase 1.3 chunking are complete and approved. Phase 2 and subsequent phases require approval before work starts.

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

## Local knowledge data

`data/sources.json` records the three selected OWASP sources, observed editions and formats, content hashes, licensing evidence and unresolved questions. Input file references are relative to a separately supplied local knowledge directory; personal absolute paths are not recorded.

The local layout is `data/raw/<source-id>/<version>/` for potential local copies and `data/processed/<source-id>/<version>/` for derived content. Originals remain in the external directory and are never moved or copied by the extractor. Only PDF artifacts with explicit local-development approval in the manifest are processed: LLM Top 10 2025, AISVS 1.01 and Agentic Applications Top 10 2026. Markdown snapshots and duplicate PDFs are not extracted. License questions remain documented in the manifest.

Only `data/sources.json` is eligible for ordinary Git addition under `data/`. Raw files, processed content and other data files are ignored by default. Check staged contents before committing: ignore rules do not protect already tracked files or prevent forced additions. A verified license notice does not by itself approve ingestion or public redistribution. Source content remains governed by its own license, including applicable attribution and ShareAlike conditions.

## Running local PDF extraction

Use the backend virtual environment and install the updated requirements. From `backend/`, set the input directory to your existing local collection:

```sh
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
export AI_SECURITY_KNOWLEDGE_DIR="/path/to/your/local-knowledge"
python -m app.ingestion --input-root "$AI_SECURITY_KNOWLEDGE_DIR"
```

To extract just one approved source:

```sh
python -m app.ingestion --input-root "$AI_SECURITY_KNOWLEDGE_DIR" --source owasp-llm-top10
```

The other source IDs are `owasp-aisvs` and `owasp-agentic-top10`; repeat `--source` to select several. Input paths within the collection must match `data/sources.json`, including the existing `awasp-llm-top10` folder spelling. No documents are downloaded and no network access is needed. macOS and Linux are supported; process RSS monitoring requires `/bin/ps`. A restricted execution environment that prevents monitoring causes extraction to stop.

Each completed document is published as:

```text
data/processed/<source-id>/<version>/
├── current.json
└── runs/<run-id>/
    ├── document.json
    └── pages.jsonl
```

`document.json` contains source/license metadata, parser version, limits, warnings, empty-page numbers and a hash of `pages.jsonl`. Each page record retains the source ID, edition, original PDF hash, 1-based PDF page number, an explicitly declared PDF label if present, original extracted text, normalized text and warning counts. Printed page numbers are not guessed. NFC normalization preserves identifiers and punctuation, uses LF line endings, removes NULs/trailing whitespace and limits repeated blank lines; it does not repair layout, remove headers or join hyphenated words.

Both files are written and synchronized before one atomic `current.json` replacement publishes the run. Successful pointer replacement is the publication commit point. Failures before this point leave the previous pointer unchanged. If the final directory sync fails after replacement, the new complete pair is already visible: the result is `published_durability_uncertain`, not an unpublished failure. Publication is not rolled back; persistence across a system crash is unconfirmed. Readers must resolve the pointer once and read both files from the same run directory; `app.ingestion.pdf.current_output()` does this resolution. Old runs remain available to existing readers. Old and orphaned completed runs are retained; there is no automatic cleanup or total disk-retention limit yet.

The CLI prints a sanitized summary per source. Exit code `0` means all selected runs completed and publication durability was confirmed; `1` means manifest validation, extraction or pre-publication failure; `2` means publication committed but final directory-sync durability was not confirmed. If a batch contains both a failure and an uncertain publication, exit code `1` takes precedence and each source's summary retains its own outcome. Committed results include `publication.committed: true` and `publication.durability`; failed per-source attempts report `publication.committed: false`. Inspect `current.json` and the reported run before retrying an uncertain publication. The immutable `document.json` status describes extraction completeness, while publication outcome is reported by the CLI/API result.

Malformed manifest containers (including null or non-object sources, artifacts, approvals and file entries) are rejected through the sanitized `invalid_manifest` error. Parser/type-validation details and input values are not printed. Empty pages remain numbered with `no_text`; a wholly empty document fails. Parser warnings and empty pages set `quality_review_required`; a complete extraction is not a claim of complete or accurate text recovery. Encrypted PDFs are rejected, and OCR is not implemented.

Limits are enforced while workers run: 25 MiB input, 200 pages, 8 MiB per decoded stream, bounded parser traversal/work, a 500,000-character text-visitor budget per page, 16 MiB combined output, 60 seconds wall/CPU time and 512 MiB RSS monitoring. Linux additionally applies an address-space limit. On macOS RSS is sampled approximately every 50 ms, so memory can overshoot before termination; this is not a hard allocation ceiling or an OS sandbox. CPU, file-size and core-dump limits are set before parsing. New Python socket/child-process operations are denied and credential-bearing environment variables are not inherited.

Local results on 2026-11-26: 45 LLM pages and 80 AISVS pages with no empty pages or parser warnings; 57 Agentic pages with PDF page 56 marked `no_text`, 6 object-repair warnings and 55 missing-font-support warnings. Visual inspection showed page 56 is an image-only sponsor page with visible content, not a blank page. Representative risk text and control identifiers were readable; table geometry, headers and footers remain imperfect. The optional font dependency was not added: warnings are retained for review, and text quality is not guaranteed.

Phase 1.2 verification: 41 backend tests passed, including live CPU/file-size/time/memory controls and atomic-publication failures; 2 frontend tests, TypeScript checking, the frontend production build and `pip check` also passed. The backend's existing Starlette TestClient deprecation warning remains. The final corpus run had zero failed documents and 182 page records, of which 181 contain text. Original PDF hashes and modification times were unchanged.

Following independent review, both medium findings were fixed: publication now distinguishes failures before the commit point from uncertainty after it, and malformed manifest structures receive sanitized errors. Independent re-review closed both findings and human approval marked Phase 1.2 complete for local development. The backend suite has 74 passing tests, including regression coverage of both conditions and CLI exit codes. Existing extraction snapshots were checked without regeneration or replacement. Architecture and dependencies are unchanged by the review fixes.

## Running local document chunking

After extraction, activate the existing backend environment and run from `backend/`:

```sh
python -m app.ingestion.chunking
# Process just one approved source:
python -m app.ingestion.chunking --source owasp-aisvs
```

No additional dependencies, original PDF access, downloads or external service calls are needed. The chunker validates the manifest-approved source metadata, extraction completeness, page ordering, normalization, warnings, empty-page summary and `pages.jsonl` hash. It resolves the extraction pointer once. Pointer reads are limited to 1,024 bytes and use nonblocking, no-follow regular-file validation; malformed/non-regular pointers become sanitized snapshot errors. This detects inconsistent snapshots; it does not authenticate against malicious replacement of both extraction files by a local writer.

Chunks prefer risk/section and AISVS control boundaries, then paragraph, line, sentence and word boundaries. Whole adjacent controls may share a chunk within a subsection; oversized controls are split with their identifiers repeated in context. Numeric AISVS controls and Appendix C `AC.*` controls are recognized; `AD.*` inventory headings are preserved. Reference sections do not inherit the preceding control's ID. Unknown structure remains text rather than being discarded.

The maximum is **1,600 Python Unicode characters including heading/control context**, with **200 characters target overlap** within oversized units. Overlap may be smaller at boundaries and is reduced when context leaves a small body budget. Separate sections and intact control groups do not require overlap. These are character limits, not token limits: the embedding model/tokenizer remains undecided, and exact input sizes must be checked before Phase 2 embedding without silent truncation.

```text
data/processed/<source-id>/<version>/chunking/
├── current.json
└── runs/<run-id>/
    ├── chunking.json
    └── chunks.jsonl
```

Resolve this separate `current.json` once, then read both chunk files from that immutable run. Publication uses the same file synchronization, pointer commit point and durability-uncertainty semantics as extraction, including exit codes 0/1/2. Extraction files and their pointer are not changed. Old runs remain available and accumulate disk usage.

Each chunk stores source/license metadata, extraction hash, algorithm/configuration, risk/control IDs, heading context, body text, assembled text, PDF pages, labels and warnings. `source_spans` use **zero-based, half-open character offsets into `PageRecord.text`**, plus offsets into the chunk's `body`. They do not index `original_text`, PDF bytes or JavaScript UTF-16 code units. Heading context has its own source spans, separate from body page references. Synthetic page separators and repeated context have no fabricated body-page offsets.

Chunk IDs hash canonical content, provenance, source metadata and configuration, excluding timestamps, random run IDs and machine paths. `chunking.json` records the chunk-file hash, size distribution, exact union coverage, overlap, excluded ranges/reasons, recognized identifiers and source warnings. Narrow source-specific edge rules remove running titles, publisher URLs and page footers only from the chunking view. Every source character must be covered or explicitly excluded; provenance/coverage mismatches stop publication. Front matter, tables, appendices and sponsor text remain present.

Local Phase 1.3 results after review fixes: 88 LLM, 199 AISVS and 101 Agentic chunks, all within the character cap. The observed LLM03 "Sample Attack Scenarios" heading now separates attack examples from mitigation guidance. All 379,469 normalized source characters were accounted for: 370,321 covered and 9,148 explicitly excluded as boilerplate; none unaccounted for. The run recognized all 10 risks in each Top 10 and 283 AISVS row controls (214 numeric and 69 `AC.*`). Character fallback splitting was not needed for this corpus. See `docs/PROGRESS.md` for distributions, examples, tests and limitations.

Coverage is not a text-fidelity or retrieval-quality guarantee. Agentic font/repair warnings and image-only page 56 remain; some LLM sponsor text on pages 44–45 is visibly garbled in extraction and is preserved. Heading rules are heuristic, table geometry is not reconstructed and front matter may create retrieval noise. Outputs require review and remain ignored by Git. No security-advisor or retrieval acceptance targets have been demonstrated.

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
- `backend/app/ingestion/models.py`: validated source/page records and resource budgets.
- `backend/app/ingestion/pdf.py`: PDF extraction, normalization, safe path selection and atomic snapshot publication.
- `backend/app/ingestion/__main__.py`: CLI, isolated workers and live resource monitoring.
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

The frontend and backend run independently; API integration, chat, RAG, model calls, database persistence and deployment belong to later phases. PDF extraction is for the small approved local corpus, not arbitrary uploaded files: workers still run with the user's filesystem permissions, and Python audit hooks are not a complete security sandbox. Extracted content remains untrusted, with no OCR, table reconstruction or prompt-injection classification. Full security acceptance evaluation has not been performed. Backend tests currently emit an upstream Starlette TestClient deprecation warning about its httpx integration; tests pass. npm also reported an unapproved install script for optional macOS dependency `fsevents`; installation, tests and builds succeeded without approving it. Public deployment security controls are still pending.

Nonblocking review follow-ups remain: broader corrupt-pointer and parent-termination cleanup tests, plus a reviewed retention policy. Independent inspection found that the Agentic CFF font producing warnings declares only the space character; representative body text matched another parser. Keep its quality-review flag and warnings rather than assuming full text fidelity. Sudden parent termination during publication can leave the outcome unreported; inspect the pointer and run before retrying.

## Contributing

Read [AGENTS.md](AGENTS.md) and the relevant project documents before proposing changes. Keep changes small and within the approved phase, explain significant decisions, and add relevant tests. Run the checks above for affected components and update documentation after each milestone.

Use descriptive Conventional Commit messages, for example `feat(api): add health endpoint`, `test(frontend): verify landing page`, or `docs: clarify setup requirements`.

Before committing, inspect the complete file list and contents. Exclude secrets, personal information, local machine paths, environment files and unnecessary generated artifacts. Only include third-party documents after verifying redistribution rights. Report only implemented and evaluated capabilities; do not present planned security targets as achieved results.

## License

The application code and original project documentation are licensed under the [MIT License](LICENSE).

Third-party knowledge sources and software dependencies retain their own licensing terms; the project's MIT License does not relicense them. Verify each knowledge source's license and redistribution rights before adding its content to the repository. No third-party knowledge-source documents are included in the initial foundation.
