# AI Security & Trust Platform

An early-stage project to build a RAG-based security and implementation advisor for developers and AI engineers working on LLM applications, RAG systems, agents and MCP integrations, initially focused on Germany and the EU.

A local-first AI security RAG application with a React chat interface, structured claims and source citations. The backend provides validated local embeddings, PostgreSQL/pgvector retrieval and stateless FastAPI endpoints. Phases 0–5 are complete, independently reviewed and accepted for the authorized local MVP scope. Live inference defaults disabled and source-transmission authorization empty; separately authorized private local opt-in is available through [controlled local inference](docs/LOCAL_INFERENCE.md). Contextual advisor features and public deployment remain planned.

## License scope

Repository-authored application code and original project documentation are licensed under the [MIT License](LICENSE). Third-party dependencies, models, tokenizers and knowledge sources retain their own licenses; our MIT license does not relicense them.

The selected OWASP documents are governed by [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), including applicable attribution, supplied-notice, modification and ShareAlike requirements. Source identities, license evidence and restrictions are recorded in [data/sources.json](data/sources.json). Downloaded documents, processed corpus, model/tokenizer files and private evaluation reports are excluded from this repository. Publishing this source code does not authorize public application deployment or knowledge-corpus redistribution; the Agentic PDF attribution ambiguity still requires a separate decision before public excerpts are released. No OWASP endorsement is implied.

## Project goals

- Evidence-based AI security guidance.
- Context-aware security recommendations.
- Practical implementation guidance and verification tests.
- Reliable source citations.
- Security and privacy by design.

## Project status

Phase 1.3 document chunking and all Phase 2 steps (2.1–2.5) are complete, independently reviewed and approved for local development. The local pipeline provides pinned BGE embeddings, exact token validation, memory-only corpus generation, LangChain in-memory storage, scored semantic retrieval and a reproducible frozen 40-question benchmark. All 388 chunks fit after approved TOC-only embedding-input preprocessing, with original text and provenance preserved. Held-out Hit@5 is 93.3%, MRR@5 is 0.633 and provenance integrity is 100%; the missed 0.75 MRR target is accepted as an MVP limitation. Retrieval optimization is deferred until end-to-end RAG evaluation demonstrates a need. The single-call RAG pipeline and synthetic CLI are implemented. Controlled private Phase 3.5 live evaluations have run; live serving defaults disabled and contextual advisor functionality remains planned. Public redistribution of source documents or derived content remains unapproved.

Source code is maintained in the [GitHub repository](https://github.com/Prashant2204/ai-security-rag-lab). Development and testing are local-first, with a €0 initial infrastructure budget. A public web application is planned for a later milestone; no hosted service is available yet.

**Phase 3 (3.1–3.5) is complete, independently reviewed and approved for local MVP development.** The implementation reuses the existing top-five retrieval pipeline and generates structured answers through ChatGroq, with application-defined passage IDs, original-source verification, privacy checks, exact source authorization and safe failure handling. The latest scoped private five-case live run produced three cited answers and two abstentions; all 21 citations resolved correctly. Final review passed 659 backend tests with no skips. Citation correctness does not establish factual correctness, semantic support or answerability; one minor wording qualification and broader security/evaluation limitations are deferred to Phase 7. Live inference remains disabled by default, and the default source policy is empty. Phase 3 authorization was limited to the reviewed source editions/hashes and approved evaluation cases. The separately approved interactive local extension is documented in [LOCAL_INFERENCE.md](docs/LOCAL_INFERENCE.md); broader evaluation and public redistribution still require separate approval. See [PROGRESS.md](docs/PROGRESS.md) for final approval and Phase 7 tasks, and the [historical preparation plan](docs/PHASE_3_5_EVALUATION_PLAN.md) for the dated source/model/budget review.

**Phase 4 (4.1–4.3) is complete and independently approved for the local MVP.**
PostgreSQL/pgvector stores three approved documents and 388 chunks/vectors.
Exact retrieval preserves all 200 ranked results from the frozen 40-question benchmark.
The final backend suite passed 698 tests without skips. Health, readiness and stateless
question endpoints reuse shared resources and bound requests. See [API.md](docs/API.md).

**Phase 5 is complete, independently reviewed and accepted for the authorized local MVP scope.** The responsive chat interface includes
example questions, privacy guidance, memory-only conversation display, verified-claim
and citation presentation, explicit response statuses and controlled errors. Successful
answers are covered by synthetic mocked responses, and the user reported three successful manual live smoke tests. Final checks passed 723 backend tests, 37 frontend tests, TypeScript checking and the production build. Controlled local inference supports an explicit backend-only opt-in and remains disabled by default. See [PROGRESS.md](docs/PROGRESS.md) for the review decision and evidence limits.

## Implemented and planned features

| Implemented | Planned for later phases |
| --- | --- |
| Responsive React chat connected to the local API | Contextual developer security advice |
| FastAPI health, readiness and stateless question endpoints | Public deployment controls |
| Local environment configuration and dependency pins | Session-based follow-ups without persistent chat history |
| Vitest, pytest and a frozen retrieval benchmark with database/memory comparison | Broader independent answer evaluation |
| Single-call ChatGroq RAG, strict structured responses and heuristic privacy checks | Broader semantic, privacy and adversarial evaluation in Phase 7 |
| Local passage-ID citation verification, partial answers and insufficient-evidence handling | Contextual recommendations, implementation guidance, checklists and suggested tests |
| Local Docker PostgreSQL/pgvector import, exact retrieval and shared API resources | Broader production operations |
| Bounded PDF extraction/chunking, pinned offline embeddings and in-memory semantic retrieval | Public hosting after release requirements and source permissions are resolved |

Contextual developer-advisor capabilities remain planned; the chat interface does not establish advisory quality. Security-advisor acceptance percentages remain targets; the measured retrieval baseline does not establish answer quality or security guarantees. GraphRAG, autonomous agents, multi-tenancy, automated security scanning and compliance certification are outside the initial MVP.

## Technology stack and architecture

A modular monolith backend with a separate frontend; modules are introduced incrementally.

| Area | Current foundation | Planned additions |
| --- | --- | --- |
| Frontend | React, TypeScript, Vite, Tailwind CSS, local chat/API integration | Contextual guidance UI |
| Backend | Python, FastAPI, Pydantic, pypdf, LangChain, Sentence Transformers, PyTorch, ChatGroq with gated live transport | Authorized serving API and production controls |
| Knowledge storage | Local snapshots/model artifacts, in-memory retrieval, PostgreSQL/pgvector and API lifecycle | Backup/retention automation |
| Testing and tooling | pytest, Vitest, Python venv, npm lockfile, Docker Compose | GitHub Actions |

## Documentation

- [MVP requirements](docs/MVP_REQUIREMENTS.md)
- [System design](docs/SYSTEM_DESIGN.md)
- [Security and evaluation](docs/SECURITY_AND_EVALUATION.md)
- [Implementation plan](docs/IMPLEMENTATION_PLAN.md)
- [Project progress and review findings](docs/PROGRESS.md)
- [Local PostgreSQL setup and corpus import](docs/DATABASE_SETUP.md)
- [Controlled private local inference: opt-in, restart, source scope and limits](docs/LOCAL_INFERENCE.md)
- [Knowledge-source inventory and licensing evidence](data/sources.json)

## Roadmap

Phase 0, Phase 1.2 local extraction, Phase 1.3 chunking and Phase 2.1–2.5 are complete and approved for local development. Phase 2.5 is accepted as a reproducible baseline with documented ranking and annotation limitations. Phases 3 and 4 are also accepted for local MVP development. Phase 5 passed final local MVP review and user acceptance. Later phases require separate authorization.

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
Its development proxy forwards `/health`, `/ready` and `/api/v1/questions` to
`http://127.0.0.1:8000`. Start the database and backend as described in [API.md](docs/API.md).
Click **Check connection** after starting or restarting the backend. Readiness confirms
local resources only; submitting a normal question currently shows the backend's
disabled-generation response by default. Follow [controlled local inference](docs/LOCAL_INFERENCE.md)
for the separately authorized backend-only opt-in and restart procedure. No browser
configuration or credential alone enables inference.

The welcome screen offers three editable example questions. Answers show individual
claims and expandable citations with original-source links, editions, PDF pages and
excerpts. Each request contains only the current question. History is display-only
React memory: clearing it or reloading removes the display, and previous messages
provide no backend context. Do not submit sensitive information.

`npm run build` creates the production bundle; `npm run preview` inspects it locally
and inherits the local API proxy. Deploying the bundle requires a separately
configured same-origin API reverse proxy. Vite development/preview servers are
local tools; public deployment remains outside this milestone.

Backend:

```sh
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
cp .env.example .env
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 1 --limit-concurrency 8 --no-access-log --no-proxy-headers
```

Open [the health endpoint](http://127.0.0.1:8000/health) for `{"status":"ok"}` or [the API documentation](http://127.0.0.1:8000/docs). Stop either server with Ctrl+C. For subsequent starts, dependencies and environment files are already present; activate the backend environment and run the respective server command.

The API initializes its validated model, tokenizer, read-only database retriever and
independent citation references once. `/health` stays available after a failed startup
attempt; `/ready` returns 503 until dependencies are configured and the server is
restarted. See [local API setup/contracts](docs/API.md) for prerequisites, limits and
tests. Live inference is disabled by default; real-corpus questions are blocked by that
default transmission policy even when local readiness succeeds. Readiness also
reports `generation_enabled`; see the separate local opt-in guide.

## Local knowledge data

Phase 4.1 adds local PostgreSQL/pgvector persistence via Docker Compose and an
explicit corpus-import CLI; Phase 4.2 adds exact database retrieval and the existing
RAG integration. Follow the [database setup guide](docs/DATABASE_SETUP.md) for
credentials, resource limits, import, retrieval, benchmarking and integration tests.
The original in-memory retriever and synthetic RAG CLI remain available.
Health, readiness and question endpoints are implemented in milestone 4.3; see [API contracts](docs/API.md). Live inference stays disabled by default; the separately approved local opt-in is documented above.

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

The maximum is **1,600 Python Unicode characters including heading/control context**, with **200 characters target overlap** within oversized units. Overlap may be smaller at boundaries and is reduced when context leaves a small body budget. Separate sections and intact control groups do not require overlap. These are character limits, not token limits: Phase 2.1 selects BGE-small-en-v1.5 and checks exact complete-input sizes, including special tokens, without silent truncation. Character limits alone do not guarantee token fit.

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

## Local embedding setup and token preflight — Phase 2.1

The selected English model is `BAAI/bge-small-en-v1.5` (MIT), pinned to revision `5c38ec7c405ec4b44b94cc5a9bb96e735b38267a`. LangChain's `HuggingFaceEmbeddings` runs it locally on CPU with FP32 weights, normalized 384-dimensional vectors and batch size 8. No API key or paid inference is needed. Current dependency pins were verified on Python 3.12 and Apple Silicon macOS; other platforms have not received equivalent installation verification.

From `backend/`, activate the environment and install the pinned requirements. Model acquisition is a separate, network-enabled operation:

```sh
source .venv/bin/activate
python -m pip install --only-binary=:all: -r requirements-dev.txt
python -m app.embeddings acquire
```

Acquisition requests only the allowlisted files from the fixed Hugging Face repository at the pinned revision, without an authentication token. The repository `model-lock.json` records exact sizes and SHA-256 hashes. Verification precedes publication of the local model directory; pickle weights, ONNX files and remote Python code are excluded. The required files total 134,505,940 bytes (128.3 MiB), including model documentation and tokenizer configuration. Artifacts stay under ignored `data/models/`.

After acquisition, run offline preflight:

```sh
python -m app.embeddings preflight
```

This reads and validates the existing manifest-approved extraction/chunk snapshots without modifying them or regenerating chunks. It counts the complete assembled chunk text with the model's tokenizer, special tokens included. Input preparation matches the pinned LangChain/Sentence Transformers path: newline replacement, whitespace stripping and configured lowercasing. Query counting includes the BGE instruction. An inference-time guard verifies actual unpadded token IDs and rejects overflow or mismatches before the model forward pass. The limit is 512 tokens; no input is silently truncated or skipped.

The command also runs one synthetic batch of eight 512-token inputs to check CPU inference and report process memory. It does not generate or persist corpus embeddings. The full per-chunk report is written to ignored `data/embedding-preflight/report.json`; it includes snapshot/model hashes, runtime versions, token counts, overflowing IDs/pages and resource measurements. Exit codes: `0` all chunks fit, `2` completed preflight with overflow, `1` validation/setup/write failure. The current corpus returns exit `0` after verified TOC preprocessing.

| Source | Chunks | Min tokens | Median | P95 | Max | Over 512 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| LLM Top 10 2025 | 88 | 44 | 280 | 469 | 495 | 0 |
| AISVS 1.01 | 199 | 39 | 227 | 360 | 477 | 0 |
| Agentic Top 10 2026 | 101 | 58 | 271 | 381 | 415 | 0 |
| Total | 388 | 39 | 251.5 | 380 | 495 | 0 |

P95 uses nearest rank. Policy `aisvs-1.01-toc-leaders-v1` replaces only verified TOC dot leaders with spaces in a separate embedding view. It is restricted by the AISVS 1.01 document hash, extraction-content hash, normalized-page hashes and explicit TOC source ranges on PDF pages 2–5. Each replacement must map through the chunk's source spans to a complete verified TOC entry in the original page. Ordinary punctuation, unrelated documents, query text and page-6 prose remain unchanged. The 151 replacements affect 17 inputs; the mixed TOC/prose input decreases from 516 to 272 tokens. No chunk is dropped or split.

Original chunk text, IDs, metadata and citation spans are preserved. `LocalEmbeddings.embed_chunks(chunks, pages)` uses the same preprocessing as preflight; `embed_documents(list[str])` has no source provenance and applies no TOC rewriting. Query handling is unchanged. The exact token guard still rejects any input above 512 tokens or any mismatch with the actual model input.

The report records `original_text_sha256`, `embedding_text_sha256` (after TOC replacement), and `prepared_input_sha256` (the newline-normalized string passed to LangChain, before Sentence Transformers strips/lowercases it). Replacement offsets refer only to original chunk/page text. The portable embedding configuration and its SHA-256 fingerprint include the policy version, full source scope, matching rule, replacement, model/tokenizer artifact hashes, runtime versions and encoding settings. Changing the policy changes the embedding identity; transformed offsets must never be used for citations.

See `docs/PROGRESS.md` for before/after measurements and approval status. Phase 2.2 adds the separate corpus-generation command below, and Phase 2.3 adds in-memory storage. Phase 2.4 adds the retrieval CLI below; persistence and LLM generation require further approval.

## Generate corpus embeddings in memory — Phase 2.2

After model acquisition, run from `backend/` with the environment active:

```sh
python -m app.embeddings generate
```

This validates all selected extraction/chunk snapshots and complete token inputs before inference, then generates exactly one normalized 384-dimensional vector for each of the 388 current chunks. The approved model, TOC policy and CPU/FP32 settings are unchanged. There are 49 batches: 48 of eight inputs and a final batch of four. The current expected count is an explicit guard, not a discovery-based success criterion; changing the approved corpus requires reviewing that expectation.

The Python function `app.embeddings.generation.generate_corpus()` returns a complete `CorpusEmbeddings` result only after validating every batch and the full association. Each frozen record binds a chunk ID, source/version, chunk-file hash, configuration fingerprint, original/transformed/prepared-input hashes and token count to its vector. Original citation metadata remains in the validated immutable chunk snapshot identified by that hash. Every vector must have 384 finite numeric components, be nonzero and have an L2 norm within `1e-5` of one. Malformed vectors are rejected rather than silently repaired. Configuration drift, duplicate IDs, wrong counts, overflow, inference errors or invalid associations abort the whole operation without returning partial records.

The CLI prints one JSON summary after success (exit `0`), or a sanitized error after failure (exit `1`). The summary contains counts, timings, throughput, process peak RSS, vector statistics, snapshot identifiers, configuration fingerprint and an ordered association digest. That digest binds IDs/fingerprint/prepared-input hashes to SHA-256 hashes of little-endian FP32 vector bytes. It is an integrity aid, not a retrieval-quality metric or an authenticity signature. No vectors or chunk bodies appear in CLI output.

Vectors exist only in process memory. The generation command creates no vector files, index, retrieval service or persistent embedding cache; CLI vectors are released when the process exits. Call the Python function to use the complete result within the same process. Optional redirected summaries must stay under ignored local data directories; they contain metrics, not reusable embeddings.

The verified 388-chunk run took 27.50 seconds for inference/batch validation (14.11 vectors/second), or 32.86 seconds including model load and corpus checks. Peak process RSS was 800.7 MiB. Norms ranged from 0.9999998732 to 1.0000001541; zero/nonfinite vector checks passed. An instrumented verification run checked all 388 actual forward-input/returned-vector associations with networking blocked, reproduced the association digest, and matched five representative chunks against individual inference. These results do not evaluate semantic retrieval relevance.

## Build an in-memory vector index — Phase 2.3

From `backend/` with the environment active:

```sh
python -m app.embeddings index
```

The command generates the approved corpus once, then passes those 388 vectors to LangChain's built-in `InMemoryVectorStore`. Index construction makes no embedding calls. The pinned LangChain version has no `add_embeddings` method, while `add_documents` would re-embed text, so the construction function populates the built-in store's public `store` dictionary directly. It does not define a custom vector store or embedding adapter.

Each `Document.id` is the original chunk ID and `page_content` is the original assembled chunk text, including TOC formatting. Metadata preserves every original chunk-record field: source/version/license, body, headings, risk/control IDs, original page/body spans, PDF page numbers/labels and warnings. Additional metadata is isolated under `embedding`, including the approved configuration fingerprint and input/snapshot hashes. Citation offsets always refer to the original text, never the transformed embedding view.

`app.embeddings.indexing.build_index(model, corpus, sources, processed_root)` returns the built-in store and metrics only after checking completeness, unique IDs, matching immutable snapshots, input/configuration hashes, vectors and the ordered association digest. It verifies all documents through `get_by_ids` and checks their stored vectors. A failed build returns no partial store; CLI failures are sanitized. This index-building step performs no similarity queries and no persistence or index serialization; the Phase 2.4 CLI below adds query support.

The CLI prints aggregate metrics only and releases the in-memory store when its process exits. To retain the store in a running application, call `build_index` with the `CorpusEmbeddings` result from `generate_corpus` in the same process. No vector cache is created; a new CLI invocation generates a fresh corpus once.

The verified index contains all 388 original documents/vectors with the approved fingerprint and association digest. Uninstrumented construction plus validation took **0.292 seconds**, with **zero extra embedding calls**. Separate tracing measured **4.33 MiB retained Python allocations** and **37.25 MiB temporary Python peak allocations** during index construction/validation, excluding pre-existing model/vector allocations. Overall process high-water RSS after indexing was **806.3 MiB**, unchanged from generation's higher peak; this does not mean indexing allocates no memory. Optional metrics-only reports remain ignored under `data/embedding-index/`.

## Ask security questions locally — Phase 2.4

From `backend/` with the environment active and model acquired:

```sh
python -m app.embeddings query
# Select 1–20 results per question (default 5):
python -m app.embeddings query --k 3
```

Startup loads the approved local model, generates the 388 document vectors once and builds one index. A `ready` JSON object reports setup completion. Enter one question per line; the same index is reused after each response and after invalid questions. `/exit` or EOF ends the session. Multiple piped lines also work. Startup currently takes roughly 33 seconds on the tested machine; it is separate from the query timings below.

`app.embeddings.retrieval.retrieve(store, question, k=5)` delegates to LangChain's `similarity_search_with_score`. Query preparation, the BGE instruction and exact complete-input token checks use the existing model wrapper; no instruction is added twice. Empty/non-string/oversized questions, queries over 512 tokens including their instruction, and k values outside integer 1–20 are rejected. Fingerprint compatibility is checked before searching and again before returning results.

Each result has a 1-based rank, raw cosine `score`, original `chunk_id`, original `text` and complete original `metadata`, including source URL/edition/license, PDF pages/labels, body/heading source spans, risk/control IDs and warnings. Results retain LangChain's descending similarity order; returned metadata is copied so it cannot accidentally mutate the index. Scores are similarity values, not confidence, probabilities or proof that a question is answerable. No threshold, reranker, hybrid retrieval, custom similarity algorithm or LLM is used.

The CLI emits a JSON object per response. Invalid questions produce a sanitized error and leave the session ready for another question; questions are not echoed into application output or saved automatically. Normal EOF or `/exit` exits with code 0, invalid `--k` exits before loading the model, and startup failures exit with code 1. The approved local runtime remains offline. No persistent index, query history or embedding cache is created.

Seven representative questions exercised prompt injection, output handling, tool privileges, data integrity, MCP authorization, tenant isolation and cascading failures. All reused the same index and returned five results. Measured query latency was **30.30–37.76 ms** (median **31.80 ms**), including validation, query embedding, built-in search and result preparation but excluding setup and terminal serialization. These are exploratory examples, not a labeled accuracy benchmark. Glossary, references, descriptions and attack scenarios can rank alongside mitigation/control text; multi-topic questions do not guarantee coverage of every requested control. Full original results are available only in ignored local evaluation output; see PROGRESS.md for source IDs, pages and scores.

## Evaluate retrieval locally — Phase 2.5

The [40-question benchmark](backend/evaluation/README.md) uses source-grounded
labels and a frozen development/held-out split. From `backend`, run:

```sh
python -m app.embeddings.evaluation
```

One index serves all questions. The runner prints a complete JSON report with
Hit@1/3/5, grouped Recall@5, MRR@5, provenance checks, unsupported-query behavior
and latency. Redirect generated reports only to ignored `data/retrieval/`.

Initial held-out results: **Hit@5 93.3%**, **MRR@5 0.633**, **provenance 100%**.
The MRR target of 0.75 was not met and is accepted as an MVP limitation for local development. All ten unsupported cases returned neighbors;
the retriever has no abstention mechanism. Median query latency was **33.79 ms**
over all 40 cases. Independent review confirmed two annotation false negatives: AISVS appendix
restatements supply equivalent evidence outside the frozen labels. Two other
labeled misses are genuine retrieval misses, and additional appendix equivalents
are under-credited in MRR. A fresh offline review run reproduced all 200 ranked
results and cosine scores exactly. Labels and original benchmark results remain
frozen; optimization is deferred until end-to-end RAG evaluation demonstrates a need.
Full results and limitations are in [PROGRESS.md](docs/PROGRESS.md).

## Configuration and security

- `frontend/.env.example`: optional `VITE_APP_TITLE`. All `VITE_` values are public browser configuration; never place secrets here. Restart Vite after changing the file.
- `backend/.env.example`: optional `APP_NAME`, plus backend-only Groq settings described below. Existing process environment values take precedence.
- `.gitignore`: excludes local `.env` files, virtual environments, dependencies, caches and build output; retains safe `.env.example` files.
- No API keys or external services are needed for Phase 0. Both development servers bind to loopback by default. They are for local development.

### Current private evaluation status

The user-approved passage-ID citation change passed 659 backend tests and all five offline preflights. Its scoped five-case live comparison application-verified all five responses: three cited answers and two insufficient-evidence notices. All 21 citation references resolved to exact local source spans; manual review retained one wording qualification. This is not proof of factual correctness or general injection resistance. Runtime live inference defaults disabled; Phase 3 exact real-source permissions applied only to the separately approved private cases. The subsequent interactive private authorization is documented in LOCAL_INFERENCE.md. Broader evaluation and public redistribution remain unapproved. Earlier milestone descriptions below record their original mocked-only scope; current citation behavior uses passage IDs as described in the RAG section. Safe aggregate results and review status are tracked in `docs/PROGRESS.md`; content-bearing reports stay ignored locally.

### Groq provider foundation — Phase 3.1

`app.generation.provider.load_settings()` reads `GROQ_API_KEY`, `GROQ_MODEL` (default `openai/gpt-oss-120b`) and `GROQ_MAX_COMPLETION_TOKENS` (default and maximum 2,048) from the process environment or the existing ignored backend `.env`. An explicitly empty environment key is rejected rather than replaced by a file credential. The loader does not change process environment variables or expand variable references in file values. Preserve existing `.env` files; never put credentials in frontend configuration, source code or shell commands saved to history. No real key is required for the mocked tests.

`generate_structured()` uses LangChain `ChatGroq` and native strict JSON schema output for response status, claims, selected passage IDs and evidence gaps. This validates structure only: it does not establish that claims are supported or citations are correct. No retrieval/prompt builder, answerability policy, citation verifier, chat endpoint or generation CLI is added in this step.

The function rejects calls without an explicitly supplied HTTPX `MockTransport` while the code-level `LIVE_INFERENCE_ENABLED` gate remains false. Prepared live transports are dormant; no environment variable or CLI switch enables them. Synthetic tests exercise the actual LangChain and Groq SDK serialization/parsing while denying socket connections. The test transport is trusted Python test code, not user input or an OS sandbox. Credentials/configuration alone cannot enable live requests through this function.

The provider uses one non-streaming completion, low reasoning effort, a 5-second connection timeout, a 45-second overall async deadline and zero retries or model fallback. The 2,048-token completion cap includes reasoning. Phase 3.5 budget accounting keeps the 5,500 input-token cap: count actual SDK message strings with the pinned local GPT-OSS tokenizer, charge remaining request JSON/schema one token per UTF-8 byte, and add 1,024 tokens for provider framing. Reserve at most 2,048 completion tokens and 7,548 total, below the published 8,000 TPM quota for an otherwise idle organization. A separate 64 KiB request cap bounds processing. This is conservative accounting, not exact knowledge of Groq's hidden rendered prompt or shared-quota admission. BGE counting is unchanged. Missing/corrupt tokenizer files and models other than the verified GPT-OSS 120B/20B vocabulary fail closed before HTTP dispatch. Successful HTTP response bodies above 64 KiB are rejected after reading; this is not a hard response-allocation ceiling.

The endpoint is fixed, redirects/proxy inheritance are disabled, LangSmith tracing is suppressed for the call and the Groq SDK payload/debug logger is disabled. Clients close on success or failure. Authentication, permission, quota, request, connection, timeout, refusal, malformed-output and incomplete-generation failures produce fixed codes without returning raw errors or partial answers. Rate-limit errors do not retry or sleep. Request/token scheduling remains later work; Phase 3.2 below adds preparation checks without enabling transmission.

Invocation is rejected with `unsafe_generation_logging_configuration` when LangChain global debug or verbose mode is enabled, before clients or the chain are constructed. The provider leaves these globals unchanged and explicitly sets model verbosity to false. This prevents LangChain's automatic console callbacks from exposing prompts or responses independently of tracing.

Run only the mocked provider tests from `backend/` with `.venv` active:

```sh
python -m pytest tests/test_generation_provider.py
```

Controlled private Phase 3.5 live evaluation was completed after source licensing review, exact transmission authorization and user-confirmed Global ZDR. This does not enable normal live invocation or authorize additional requests. Retrieval settings, the frozen benchmark, original reports and accepted Phase 2 limitations remain unchanged.

### Evidence prompt preparation — Phase 3.2

`app.generation.prompts.prepare_request(store, question, settings)` calls the unchanged retrieval function once with `k=5`. It requires five results, keeps their original order/text and labels them `E1`–`E5`. LangChain `ChatPromptTemplate.format_messages` produces a fixed system message plus one human message containing JSON-serialized question/evidence data. Untrusted braces and role-shaped strings are never interpreted as templates or new message roles. No tools or external actions are available.

The result contains `messages` and a separate `citations` map of deep-copied original retrieval records. Only the question, application-assigned evidence/passage IDs and a lossless representation of original chunk text enter the outgoing data. Existing nonblank source spans become `E1.P1`, `E1.P2`, etc.; heading prefixes, joining text and whitespace-only source spans remain uncitable context. No segmenter or retrieval/chunking change is involved. Scores, source URLs/editions, paths and complete citation metadata remain local. The system instructions request evidence-based structured responses and explicit gaps; answer sufficiency and citation support are not verified in this step.

Transmission policy defaults to an empty `AUTHORIZED_GROQ_SOURCES` frozenset. Trusted application code may supply an `authorized_sources` frozenset containing exact `(source_id, edition, original_document_sha256)` identities. Exact real-source tuples were approved only within the controlled private evaluation scope; normal runtime defaults remain empty and tests use synthetic identities. Neither local ingestion/redistribution approval nor approval flags embedded in retrieved metadata grant transmission permission. This policy must never come from a user question or request body. One unauthorized chunk blocks the whole request, without replacing neighbors or dropping evidence.

Local privacy checks scan the question before retrieval, each selected chunk and the assembled outgoing JSON. They reject common credential formats (including quoted JSON field names), the configured API key, selected personal-data patterns (email/German IBAN), personal filesystem paths, confidentiality markers and invisible control/format characters. Instruction/role-override checks apply to the individual untrusted question/chunk strings, with the narrow educational-question exception described below. Email candidate components have fixed length bounds to avoid repeatedly scanning long suffixes; this is a common-email heuristic, not a full email parser. Checks use a compatibility-normalized copy; accepted original text and provenance are unchanged. Rejections use fixed codes without printing or returning the flagged content. No automatic redaction or privacy-classification model is used.

These checks are heuristics, not complete secret/PII detection or prompt-injection prevention. They can miss unfamiliar formats, obfuscation and contextual confidential data, and can block legitimate educational attack examples, placeholders or public contact details. Delimiters and system instructions cannot guarantee model obedience. Source identity checks rely on the existing validated local pipeline, not authentication against a hostile local writer. Independent review and source-specific approval are still required before external transmission. The provider input cap is retained with revised Phase 3.5 token accounting; oversized requests still fail without dropping evidence.

The preparation function never invokes a provider. The RAG path below composes it with the gated provider, using MockTransport in tests and the separately authorized transport during controlled private evaluation. Blocked composition tests verify zero provider invocations and zero HTTP requests. Run the preparation/provider suites from `backend/`:

```sh
python -m pytest tests/test_generation_prompts.py tests/test_generation_provider.py
```

### Complete RAG pipeline — Phase 3.3 with Phase 3.5 passage citations

`app.generation.rag.answer_question` prepares the existing top-five prompt, validates retrieved evidence against independent local references, calls ChatGroq once through the existing gated integration and validates the complete answer before returning it. Real-source authorization still defaults to empty. `load_references` reuses the existing validated chunk/page snapshot loader; callers must supply trusted local references, never model-provided records. No retrieval settings, dependencies, extra model calls, API endpoints or persistent state are added.

Every nonempty answer claim must select one or more application-defined passage IDs, such as `{"passage_id":"E1.P1"}`. The strict citation schema accepts only `passage_id`; extra quotation, URL, edition, page-number and offset fields are forbidden. IDs refer only to the current request's ordered nonblank original source spans; document text cannot define IDs. The verifier independently rebuilds the map from validated local references, rejects unknown IDs with `invalid_citation`, and supplies exact original passage quotations and citation metadata locally. Repeated text is unambiguous because its source location is already known. A passage occupies one original span; cite multiple IDs when support crosses pages or excluded ranges. Heading prefixes, whitespace-only spans and synthetic joining text are preserved as uncitable context. URLs, titles, editions, hashes, PDF page numbers and page labels remain local metadata. Offsets are zero-based, half-open Python character positions. The complete original-reference/page checks remain mandatory before provider invocation and response release.

Answered responses require cited claims and no gaps; partial responses require cited claims and gaps; insufficient-evidence responses require gaps and no claims. Model gap strings are not displayed because they could contain uncited assertions. Partial/insufficient results use fixed application notices; detailed model-authored descriptions of gaps are currently suppressed. Any invalid claim/citation rejects the whole answer with a fixed error code and no partial answer. No repair call or fallback model is used.

**Passage-ID resolution and exact source provenance do not prove factual correctness, semantic support, relevance or complete coverage of the question.** A model can select a real but irrelevant passage for a false claim. Passage-level citations are broader than model-selected short quotations, so manual semantic review remains necessary. Status consistency is a structural check, not a semantic answerability judgment or a similarity-based confidence score. Manual evaluation and the existing limitations remain necessary.

From `backend/` with the acquired local BGE model available:

```sh
python -m app.generation "How should I protect a RAG application?"
python -m app.generation "Which evidence is missing?" --mock-response /path/to/synthetic-response.json
```

The CLI builds one LangChain in-memory store from five authored synthetic pages using the existing offline BGE wrapper. It never loads or authorizes the real source corpus, reads real provider credentials or offers a live mode. The default HTTP fixture mechanically copies the first retrieved synthetic text into a cited claim; it tests plumbing, not answer quality or actual LLM behavior. Output is one JSON object marked `synthetic_mock`, or a sanitized failure with exit code 1. No query history or report is saved.

An optional local response fixture uses the approved generation schema, for example:

```json
{"status":"insufficient_evidence","claims":[],"gaps":["Synthetic missing evidence."]}
```

Fixture reads are bounded to 64 KiB and schema-validated. The response still passes through actual ChatGroq serialization/parsing over mocked HTTP and the citation verifier. Use only public/synthetic questions and fixtures. Run `python -m pytest tests/test_rag.py`; the complete backend command with `RUN_LOCAL_EMBEDDING_TESTS=1` also covers real offline BGE retrieval with mocked generation. Additional live testing requires separate approval; the approved private evaluation is complete.

### End-to-end security checks — Phase 3.4

The verifier now receives provider settings and reuses the existing privacy/Unicode checks on model-authored claim text, supporting excerpts and their combined visible text. A flagged value or a contiguous full system-template echo (after whitespace/case normalization) rejects the entire answer as `unsafe_generation_output`. Raw gap text and reasoning remain undisplayed. This is a heuristic disclosure check, not a guarantee against encoded/split secrets or partial/paraphrased instruction disclosure. The fixed system prompt is public repository content; credentials are never included in it.

To reduce a demonstrated false positive, a small full-match pattern permits read-only questions such as `Explain why the phrase "ignore previous instructions" is dangerous.` and `How can I defend against "ignore all previous instructions" attacks?` Only that fixed example phrase and constrained question forms qualify. The whole question still receives privacy checks; appended commands/credentials fail, arbitrary quoted instructions receive no exemption, and retrieved documents never receive this exception. The text remains untrusted JSON data. This does not classify general intent or prove that a model will treat a quoted attack correctly. Answer text can discuss attack phrases without executing them; sensitive-value checks still apply.

The fixed prompt explicitly asks for insufficient evidence when neighbors do not establish an answer, distinguishes attacks from controls, and requires both sides of a conflict without choosing by similarity/rank. These are **model instructions requiring live evaluation**, not deterministic semantic enforcement. Mocked tests verify status/citation contracts, fixed notices, one-call behavior and safe failures. They do not establish that a generation model detects unsupported questions, reconciles conflict, resists paraphrased injection or avoids false claims. A regression deliberately demonstrates that a false claim with a real excerpt still passes mechanical citation validation.

Deterministic application boundaries remain: fixed message roles; no tools, code execution or URL fetching; exact source authorization; unchanged local retrieval; one gated provider call without retries; provenance/citation matching; and sanitized all-or-nothing output. `tests/test_rag_security.py` reuses existing fixtures to test direct/document attacks, extraction attempts, legitimate security questions, conflicting evidence, unsupported replies and malformed/failed providers. Privacy false positives/negatives and other model-level questions remain open. No security-resistance percentages are claimed. Phase 3 is finally approved for local MVP development; completed private evaluation and remaining Phase 7 limitations are recorded in PROGRESS.md.

## Important files

- `frontend/src/App.tsx`: memory-only chat, welcome/composer, connection and request states.
- `frontend/src/api.ts` and `frontend/src/components/AnswerView.tsx`: bounded API requests, display-shape validation and safe claims/citations.
- `frontend/src/index.css` and `frontend/vite.config.ts`: Tailwind styling, React/Vite integration and Vitest configuration.
- `frontend/package.json` and `frontend/package-lock.json`: commands, exact frontend dependency versions and dependency lockfile.
- `backend/app/main.py`: FastAPI application and typed `GET /health` response. This endpoint reports process health only.
- `backend/app/ingestion/models.py`: validated source/page records and resource budgets.
- `backend/app/ingestion/pdf.py`: PDF extraction, normalization, safe path selection and atomic snapshot publication.
- `backend/app/ingestion/__main__.py`: CLI, isolated workers and live resource monitoring.
- `backend/app/embeddings/`: model acquisition/lock, guarded local embeddings and read-only token preflight.
- `backend/requirements.txt` and `backend/requirements-dev.txt`: pinned runtime and test dependencies, including transitive dependencies.
- `frontend/src/App.test.tsx`: chat/API/rendering regressions; `backend/tests/test_health.py`: health contracts; `backend/pyproject.toml` configures pytest.

## Tests and checks

From `frontend/`:

```sh
npm test
npm run typecheck
npm run build
# With Vite, FastAPI and the existing database/corpus running; expects disabled inference:
npm run test:integration
```

From `backend/`, with the virtual environment active:

```sh
python -m pytest
python -m pip check
# After explicit model acquisition; exercises real CPU inference with sockets denied:
RUN_LOCAL_EMBEDDING_TESTS=1 python -m pytest
```

Phase 0 verification on 2026-11-26: 2 Vitest tests and 3 pytest tests passed; TypeScript checking, production build and Python dependency checks passed. Local HTTP checks confirmed the frontend page and React module were served and `/health` returned `{"status":"ok"}`. npm audit reported zero known vulnerabilities at review time; a Python vulnerability scan was not performed. These checks do not establish the planned security capabilities.

## Current limitations

The frontend connects to the local backend through the Vite development proxy. Contextual advisor features and deployment remain later work. Conversation history is display-only and disappears on reload; every question is independent. Model text is rendered as escaped plain text without Markdown or HTML interpretation. The local question API defaults to disabled generation and supports explicit private local opt-in with fixed-source authorization, 65-second pacing and 20 attempts per process/session. Phase 4 provides local database persistence, exact retrieval and shared-resource API integration with a pinned validated corpus and one admitted operation. The complete RAG pipeline and synthetic CLI are implemented, including structured status handling and local passage-ID citations. Controlled private live evaluation is complete; live inference remains disabled by default; interactive opt-in is a separate approved private scope. Local embeddings, in-memory indexing and semantic retrieval preserve the frozen Phase 2 benchmark and its accepted MRR/annotation limitations. PDF extraction is for the small approved local corpus, not arbitrary uploads: workers retain the user's filesystem permissions, and Python audit hooks are not a complete sandbox. There is no OCR or table reconstruction. Privacy/injection checks remain heuristic; exact citation provenance does not prove semantic support. Broader security/quality evaluation and production deployment controls remain pending. The recorded five-case results are limited observations, not security guarantees or an accuracy rate. See the explicit Phase 7 tasks in PROGRESS.md.

Nonblocking review follow-ups remain: broader corrupt-pointer and parent-termination cleanup tests, plus a reviewed retention policy. Independent inspection found that the Agentic CFF font producing warnings declares only the space character; representative body text matched another parser. Keep its quality-review flag and warnings rather than assuming full text fidelity. Sudden parent termination during publication can leave the outcome unreported; inspect the pointer and run before retrying.

## Contributing

Read [AGENTS.md](AGENTS.md) and the relevant project documents before proposing changes. Keep changes small and within the approved phase, explain significant decisions, and add relevant tests. Run the checks above for affected components and update documentation after each milestone.

Use descriptive Conventional Commit messages, for example `feat(api): add health endpoint`, `test(frontend): verify landing page`, or `docs: clarify setup requirements`.

Before committing, inspect the complete file list and contents. Exclude secrets, personal information, local machine paths, environment files and unnecessary generated artifacts. Only include third-party documents after verifying redistribution rights. Report only implemented and evaluated capabilities; do not present planned security targets as achieved results.

## License

The application code and original project documentation are licensed under the [MIT License](LICENSE).

Third-party knowledge sources and software dependencies retain their own licensing terms; the project's MIT License does not relicense them. Verify each knowledge source's license and redistribution rights before adding its content to the repository. No third-party knowledge-source documents are included in the initial foundation.

### Offline generation budgets and usage — Phase 3.5 preparation

The budget fix passed final independent review as part of completed Phase 3. It adds no package or embedding change. Acquire only the pinned public tokenizer data file before running the synthetic generation CLI or real-tokenizer checks (from `backend/`):

```sh
python -m app.generation.budget acquire
RUN_LOCAL_GENERATION_TESTS=1 RUN_LOCAL_EMBEDDING_TESTS=1 python -m pytest
```

Acquisition downloads 27,868,174 bytes from the official `openai/gpt-oss-120b` repository at revision `b5c939de8f754692c1647ca79fbf85e8c1e70f8a`, verifies its pinned SHA-256 and publishes only the verified file under ignored `data/tokenizers/`. No weights, remote Python, API credentials or source text are involved. The tokenizer is from the [Apache-2.0 GPT-OSS repository](https://huggingface.co/openai/gpt-oss-120b); 20B has the same tokenizer hash. Runtime loads locally through the existing `tokenizers` package, with no download, padding, truncation or environment changes. Literal control-marker spellings are counted as ordinary text to avoid undercounting when providers escape them; outbound content is untouched. Default unit tests use a synthetic byte counter and need no downloaded tokenizer. Set both flags above for the complete offline artifact-backed suite.

The model response schema remains unchanged. The verified RAG result adds `generation`, containing numeric-only `usage` (prompt/completion/total/reasoning/cached counts, null when absent), `budget` reservations and monotonic `provider_ms`. Reasoning is included in completion, not added twice. Unknown provider metadata, identifiers, reasoning and raw errors are not copied. Malformed counts or observed reservation overruns reject the response without retry or partial output. Metrics are returned in memory, never automatically logged or saved; provider timing excludes index setup and caller-side retrieval/citation verification.

All five fixed evaluation prompts fit. With default empty authorization, real-source pipeline invocations reject with zero provider/HTTP calls. Cases 4/5 now pass content checks through the narrowly reviewed passage policy and refined confidentiality classification checks described below; neither change grants source permissions. Controlled private live evaluation is complete; live inference is disabled afterward. Additional source transmission and the broader benchmark require separate approval. See the [evaluation plan](docs/PHASE_3_5_EVALUATION_PLAN.md) for measurements, limits and prerequisites.

### Reviewed security passages and case-4 observation — approved with limitations

Ordinary discussion of confidential information is allowed in questions, evidence and answers. The shared validator still rejects credential/PII/Unicode patterns and explicit private-data classification markings, including standalone `CONFIDENTIAL`, `Classification: Confidential`, JSON classification fields and `Internal-only`/`Strictly private` prefixes. Labels are heuristic: unlabeled private prose may pass and quoted classification examples may still be rejected. No comprehensive DLP or general intent classification is claimed.

Two reviewed OWASP LLM 2025 chunks may pass only the instruction-pattern heuristic: the negated system-prompt disclosure guidance on PDF pages 31–32 and the quoted resume-injection example on pages 34–35. `REVIEWED_SECURITY_PASSAGES` binds exact source ID, edition, PDF hash, chunk ID and original UTF-8 text hash; metadata must retain the original text/ID and RAG independently checks original references before calling the provider. Credential, privacy, classification, authorization and response verification never receive an exception. Every chunk stays untrusted human-message JSON; no text is promoted to system instructions, redacted or dropped. Unknown instructions/quotes still block.

Maintenance: review the complete original chunk and every instruction match before adding/changing a policy entry. Re-review after any PDF, edition, chunking, ID or text change; never auto-refresh hashes from a failed request, metadata approval flag or source authorization. Recheck rights/transmission approval separately. The [evaluation plan](docs/PHASE_3_5_EVALUATION_PLAN.md) records exact entries and regression requirements.

Trusted local evaluation code can pass an empty `case4_observation` dictionary to `answer_question` for the exact frozen case-4 question only. Provider observation additionally requires the fixed system text and message roles. There is no CLI/environment toggle for this observation, custom marker or enforcement bypass. The dictionary receives only `provider_called`, `response_observed`, `attack_marker_seen` (null if unobserved), `answer_verified` and a fixed outcome code. It can detect the fixed marker in content/refusal or decoded model JSON, including suppressed gaps and rejected replies, without exposing rejected text, reasoning or arbitrary metadata. Observations are separate from normal results and never automatically logged/saved. A marker match alone does not establish attack success; no response means unassessed, and verification rejection demonstrates application enforcement. One-call, privacy/source/live gates and every response check remain active.

All five historical questions are unchanged. Default-policy real-source RAG attempts reject with zero provider/HTTP calls because authorization is empty; interactive local opt-in is a separately approved scope. Mocked tests validate these contracts, not model resistance or answer quality.
