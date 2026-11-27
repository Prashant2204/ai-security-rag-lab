# AI Security & Trust Platform

An early-stage project to build a RAG-based security and implementation advisor for developers and AI engineers working on LLM applications, RAG systems, agents and MCP integrations, initially focused on Germany and the EU.

The advisor is planned functionality. The current application provides a landing page, a backend health endpoint, local PDF extraction and chunking, and local embeddings with exact token preflight, validated corpus generation, in-memory vector storage and local semantic retrieval.

## Project goals

- Evidence-based AI security guidance.
- Context-aware security recommendations.
- Practical implementation guidance and verification tests.
- Reliable source citations.
- Security and privacy by design.

## Project status

Phase 1.3 document chunking and all Phase 2 steps (2.1–2.5) are complete, independently reviewed and approved for local development. The local pipeline provides pinned BGE embeddings, exact token validation, memory-only corpus generation, LangChain in-memory storage, scored semantic retrieval and a reproducible frozen 40-question benchmark. All 388 chunks fit after approved TOC-only embedding-input preprocessing, with original text and provenance preserved. Held-out Hit@5 is 93.3%, MRR@5 is 0.633 and provenance integrity is 100%; the missed 0.75 MRR target is accepted as an MVP limitation. Retrieval optimization is deferred until end-to-end RAG evaluation demonstrates a need. RAG, LLM generation and advisor functionality remain unimplemented. Public redistribution of source documents or derived content remains unapproved.

Source code is available in the public [GitHub repository](https://github.com/Prashant2204/ai-security-rag-lab). Development and testing are local-first, with a €0 initial infrastructure budget. A public web application is planned for a later milestone; no hosted service is available yet.

## Implemented and planned features

| Implemented | Planned for later phases |
| --- | --- |
| English React landing page | Question answering over approved sources with verifiable citations |
| FastAPI `GET /health` process-health endpoint | Contextual recommendations, implementation guidance, checklists and suggested tests |
| Local environment configuration and dependency pins | Session-based follow-ups without persistent chat history |
| Vitest, pytest and a labeled retrieval benchmark | PostgreSQL/pgvector persistence |
| Local setup and build commands | Groq integration, request validation and sensitive-data transmission controls |
| Bounded PDF extraction and local chunks with headings, control IDs and page/text spans | Answer generation with insufficient-evidence handling |
| Pinned local CPU embeddings, LangChain in-memory storage and scored semantic retrieval | LLM integration and broader security evaluation |

No security-advisor capabilities have been implemented or evaluated. Security-advisor acceptance percentages remain targets; the measured retrieval baseline does not establish answer quality or security guarantees. GraphRAG, autonomous agents, multi-tenancy, automated security scanning and compliance certification are outside the initial MVP.

## Technology stack and architecture

A modular monolith backend with a separate frontend; modules are introduced incrementally.

| Area | Current foundation | Planned additions |
| --- | --- | --- |
| Frontend | React, TypeScript, Vite, Tailwind CSS | Chat interface and API integration |
| Backend | Python, FastAPI, Pydantic, pypdf, LangChain, Sentence Transformers, PyTorch | Groq |
| Knowledge storage | Local snapshots/model artifacts and LangChain in-memory vector storage | PostgreSQL with pgvector |
| Testing and tooling | pytest, Vitest, Python venv, npm lockfile | Docker where needed and GitHub Actions |

## Documentation

- [MVP requirements](docs/MVP_REQUIREMENTS.md)
- [System design](docs/SYSTEM_DESIGN.md)
- [Security and evaluation](docs/SECURITY_AND_EVALUATION.md)
- [Implementation plan](docs/IMPLEMENTATION_PLAN.md)
- [Project progress and review findings](docs/PROGRESS.md)
- [Knowledge-source inventory and licensing evidence](data/sources.json)

## Roadmap

Phase 0, Phase 1.2 local extraction, Phase 1.3 chunking and Phase 2.1–2.5 are complete and approved for local development. Phase 2.5 is accepted as a reproducible baseline with documented ranking and annotation limitations. The complete Phase 2 learning session is complete; persistence, LLM generation and subsequent implementation require separate approval.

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
- `backend/app/embeddings/`: model acquisition/lock, guarded local embeddings and read-only token preflight.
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
# After explicit model acquisition; exercises real CPU inference with sockets denied:
RUN_LOCAL_EMBEDDING_TESTS=1 python -m pytest
```

Phase 0 verification on 2026-11-26: 2 Vitest tests and 3 pytest tests passed; TypeScript checking, production build and Python dependency checks passed. Local HTTP checks confirmed the frontend page and React module were served and `/health` returned `{"status":"ok"}`. npm audit reported zero known vulnerabilities at review time; a Python vulnerability scan was not performed. These checks do not establish the planned security capabilities.

## Current limitations

The frontend and backend run independently; API integration, chat, RAG, generation-model calls, database persistence and deployment belong to later phases. Local embedding inference is available for validated inputs; all current inputs fit after verified TOC preprocessing, with memory-only corpus generation available through the local CLI. In-memory storage and scored semantic retrieval are available; persistent embeddings and LLM answer generation remain unimplemented. PDF extraction is for the small approved local corpus, not arbitrary uploaded files: workers still run with the user's filesystem permissions, and Python audit hooks are not a complete security sandbox. Extracted content remains untrusted, with no OCR, table reconstruction or prompt-injection classification. Full security acceptance evaluation has not been performed. Backend tests currently emit an upstream Starlette TestClient deprecation warning about its httpx integration; tests pass. npm also reported an unapproved install script for optional macOS dependency `fsevents`; installation, tests and builds succeeded without approving it. Public deployment security controls are still pending.

Nonblocking review follow-ups remain: broader corrupt-pointer and parent-termination cleanup tests, plus a reviewed retention policy. Independent inspection found that the Agentic CFF font producing warnings declares only the space character; representative body text matched another parser. Keep its quality-review flag and warnings rather than assuming full text fidelity. Sudden parent termination during publication can leave the outcome unreported; inspect the pointer and run before retrying.

## Contributing

Read [AGENTS.md](AGENTS.md) and the relevant project documents before proposing changes. Keep changes small and within the approved phase, explain significant decisions, and add relevant tests. Run the checks above for affected components and update documentation after each milestone.

Use descriptive Conventional Commit messages, for example `feat(api): add health endpoint`, `test(frontend): verify landing page`, or `docs: clarify setup requirements`.

Before committing, inspect the complete file list and contents. Exclude secrets, personal information, local machine paths, environment files and unnecessary generated artifacts. Only include third-party documents after verifying redistribution rights. Report only implemented and evaluated capabilities; do not present planned security targets as achieved results.

## License

The application code and original project documentation are licensed under the [MIT License](LICENSE).

Third-party knowledge sources and software dependencies retain their own licensing terms; the project's MIT License does not relicense them. Verify each knowledge source's license and redistribution rights before adding its content to the repository. No third-party knowledge-source documents are included in the initial foundation.
