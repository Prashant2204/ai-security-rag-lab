# Technical reference

This is the detailed developer reference for the accepted Phases 0–5 local MVP.
Start with the [README](../README.md); this file preserves the former README's
CLI workflows, data contracts, implementation decisions and historical observations.
Commands remain available unless explicitly marked historical. Run backend commands
from `backend/` with its virtual environment active; paths under `data/` refer to
the repository root. Shell examples use a POSIX shell.

## Current application and documentation owners

The React UI uses stateless FastAPI questions, pinned local BGE retrieval and
PostgreSQL/pgvector. Controlled Groq inference requires a separate backend startup
opt-in and exact source authorization. Phase 6.3 sends bounded recent text context
from frontend memory; the backend remains stateless. Fixed clarification codes and
context/query limits are specified in [the API contract](API.md). Implementation
has passed review; Phase 6.4 live evaluation stopped at an output-validation failure
and partial results await review. No overall live-advice improvement is claimed.
Current HTTP serving and persistence do not depend on rebuilding an in-memory
index at every question; the separate legacy CLI workflows below still do so.
`npm run preview` inspects the built frontend locally and inherits the Vite API proxy;
a deployed static bundle needs separately configured same-origin API routing.

| Topic | Authoritative documentation |
| --- | --- |
| Architecture, module boundaries and database model | [System design](SYSTEM_DESIGN.md) |
| Database credentials, migration, import, read-only retrieval and disposable tests | [Database setup](DATABASE_SETUP.md) |
| API lifecycle, schemas, errors, request limits and frontend routing | [API contract](API.md) |
| Private live opt-in, exact source hashes, cooldown/session limits and shutdown | [Local inference](LOCAL_INFERENCE.md) |
| Security controls, trust boundaries, heuristic limits and planned evaluation | [Security and evaluation](SECURITY_AND_EVALUATION.md) |
| Frozen labels, metrics, annotation caveats and database comparison procedure | [Retrieval benchmark](../backend/evaluation/README.md) |
| Dated milestones, reviews, timings, approvals and remaining Phase 7 work | [Progress record](PROGRESS.md) |
| Source identity, license evidence and attribution ambiguity | [Source inventory](../data/sources.json), [historical licensing review](PHASE_3_5_EVALUATION_PLAN.md#selected-source-licensing-and-authorization--review-2026-11-28) |

## First-time corpus and asset preparation

Complete the README's [dependency/environment setup](../README.md#getting-started)
first. Backend readiness requires all steps below; `/health` alone is process health.

1. In the ignored backend `.env`, keep `LOCAL_LIVE_INFERENCE_ENABLED="false"`.
   Leave `GROQ_API_KEY` unset or empty for offline startup; no placeholder is needed.
   Set a valid backend-only key from the approved organization before a separately
   authorized live session, following the local inference guide. Credential
   validation is local and does not authenticate the key or verify account/ZDR state.
2. Obtain the five exact PDF editions in the [source inventory](../data/sources.json)
   separately and confirm applicable rights. The repository ships no PDFs, processed
   corpus, vectors, model artifacts or evaluation transcripts. Preserve the inventory's
   relative input paths, including the existing `awasp-llm-top10` directory spelling.
3. Run [PDF extraction](#pdf-extraction) and [chunking](#document-chunking) below.
4. [Acquire and preflight BGE](#local-embeddings-and-token-preflight), and acquire the
   [pinned generation tokenizer](#generation-tokenizer-and-numeric-metrics).
   Acquisition is explicit and network-enabled; runtime loads those assets locally.
5. Follow [Configure and start](DATABASE_SETUP.md#configure-and-start), then
   [Migrate and import](DATABASE_SETUP.md#migrate-and-import). Generate distinct local
   database passwords using that guide. Import validates/persists the 912-chunk corpus;
   it is separate from API startup. Do not run `generate`/`index` first to prepare SQL.
6. Start the backend/frontend using the README. `/ready` should report ready resources
   and `generation_enabled: false`. A normal question remains blocked by default.
   Use [the opt-in guide](LOCAL_INFERENCE.md) only for authorized private live testing.

Model/runtime installation was verified with Node.js 24.22.2 and Python 3.12.3 on
Apple Silicon macOS. Extraction supports macOS/Linux and needs process monitoring;
other platforms have not received equivalent end-to-end installation verification.
The €0 initial infrastructure budget describes local-first development, not a
promise that third-party inference, hardware or later hosting is free.

## Local knowledge data

Phase 4.1 adds local PostgreSQL/pgvector persistence via Docker Compose and an
explicit corpus-import CLI; Phase 4.2 adds exact database retrieval and the existing
RAG integration. Follow the [database setup guide](DATABASE_SETUP.md) for
credentials, resource limits, import, retrieval, benchmarking and integration tests.
The original in-memory retriever and synthetic RAG CLI remain available.
Health, readiness and question endpoints are implemented in milestone 4.3; see [API contracts](API.md). Live inference stays disabled by default; the separately approved local opt-in is documented above.

`data/sources.json` records the three selected OWASP sources plus the NCSC 1.0 and NIST AI 600-1 July 2024 local PDF pilot, observed editions and formats, content hashes, licensing evidence and unresolved questions. Input file references are relative to a separately supplied local knowledge directory; personal absolute paths are not recorded.

The local layout is `data/raw/<source-id>/<version>/` for potential local copies and `data/processed/<source-id>/<version>/` for derived content. Originals remain in the external directory and are never moved or copied by the extractor. Only PDF artifacts with explicit local-development approval in the manifest are processed: LLM Top 10 2025, AISVS 1.01, Agentic Applications Top 10 2026, NCSC secure AI development 1.0 and NIST AI 600-1 July 2024. The added PDFs have local-processing approval only; existing provider source authorization is unchanged. Markdown snapshots and duplicate PDFs are not extracted. License questions remain documented in the manifest.

Only `data/sources.json` is eligible for ordinary Git addition under `data/`. Raw files, processed content and other data files are ignored by default. Check staged contents before committing: ignore rules do not protect already tracked files or prevent forced additions. A verified license notice does not by itself approve ingestion or public redistribution. Source content remains governed by its own license, including applicable attribution and ShareAlike conditions.

## PDF extraction

These commands and bounds describe the current extraction CLI. Observations and
review counts explicitly marked Phase 1.2 are historical, from 2026-11-26.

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

The other source IDs are `owasp-aisvs`, `owasp-agentic-top10`, `ncsc-secure-ai` and `nist-genai-profile`; repeat `--source` to select several. Input paths within the collection must match `data/sources.json`, including the existing `awasp-llm-top10` folder spelling. No documents are downloaded and no network access is needed. macOS and Linux are supported; process RSS monitoring requires `/bin/ps`. A restricted execution environment that prevents monitoring causes extraction to stop.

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

Phase 1.2 verification: 41 backend tests passed, including live CPU/file-size/time/memory controls and atomic-publication failures; 2 frontend tests, TypeScript checking, the frontend production build and `pip check` also passed. The Phase 1.2 review recorded a Starlette TestClient deprecation warning. The final corpus run had zero failed documents and 182 page records, of which 181 contain text. Original PDF hashes and modification times were unchanged.

Following independent review, both medium findings were fixed: publication now distinguishes failures before the commit point from uncertainty after it, and malformed manifest structures receive sanitized errors. Independent re-review closed both findings and human approval marked Phase 1.2 complete for local development. At that Phase 1.2 review, the backend suite had 74 passing tests, including regression coverage of both conditions and CLI exit codes. Existing extraction snapshots were checked without regeneration or replacement. Architecture and dependencies are unchanged by the review fixes.

## Document chunking

These are current CLI contracts; Phase 1.3 measurements record the accepted run.

After extraction, activate the existing backend environment and run from `backend/`:

```sh
python -m app.ingestion.chunking --source owasp-llm-top10 --source owasp-aisvs --source owasp-agentic-top10
# Process just one approved OWASP source:
python -m app.ingestion.chunking --source owasp-aisvs
```

For the two Phase 7.1 PDFs, reuse the existing function with the reviewed source-specific budgets (from `backend/`):

```sh
python - <<'PY'
from app.ingestion.chunking import PROJECT_ROOT, chunk_document
from app.ingestion.models import ChunkConfig
from app.ingestion.pdf import load_sources

budgets = {"ncsc-secure-ai": 600, "nist-genai-profile": 800}
for source in load_sources(PROJECT_ROOT / "data/sources.json"):
    if source.source_id in budgets:
        print(chunk_document(source, PROJECT_ROOT / "data/processed",
                             ChunkConfig(max_characters=budgets[source.source_id])))
PY
```

The default 1,600-character budget produces nine token-overflowing new chunks.
The existing settings produce 114 NCSC and 410 NIST chunks, with maximum
458 and 419 complete-input tokens respectively. NIST action recognition requires a
matching function/subcategory heading and the observed table-column header; actor-task
blocks reset action context. The existing control splitter repeats the action ID and
source-backed table scope on fragments. Of 211 genuine action rows, 195 complete
recorded row ranges fit one chunk; longer rows remain associated through that context.
The earlier 212-ID tally included an explanatory example, not another action row.
All text/provenance is retained. Running the default chunker across all five sources
would recreate different snapshots and reintroduce token overflows.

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

Validated `ChunkConfig`, `PageSpan`, `ChunkSpan`, `HeadingContext` and `ChunkRecord` models live in `backend/app/ingestion/models.py`. The shared `pdf.read_bounded()` and `publish()` helpers enforce snapshot read/publication contracts.

Each chunk stores source/license metadata, extraction hash, algorithm/configuration, risk/control IDs, heading context, body text, assembled text, PDF pages, labels and warnings. `source_spans` use **zero-based, half-open character offsets into `PageRecord.text`**, plus offsets into the chunk's `body`. They do not index `original_text`, PDF bytes or JavaScript UTF-16 code units. Heading context has its own source spans, separate from body page references. Synthetic page separators and repeated context have no fabricated body-page offsets.

Chunk IDs hash canonical content, provenance, source metadata and configuration, excluding timestamps, random run IDs and machine paths. `chunking.json` records the chunk-file hash, size distribution, exact union coverage, overlap, excluded ranges/reasons, recognized identifiers and source warnings. Narrow source-specific edge rules remove running titles, publisher URLs and page footers only from the chunking view. Every source character must be covered or explicitly excluded; provenance/coverage mismatches stop publication. Front matter, tables, appendices and sponsor text remain present.

Local Phase 1.3 results after review fixes: 88 LLM, 199 AISVS and 101 Agentic chunks, all within the character cap. The observed LLM03 "Sample Attack Scenarios" heading now separates attack examples from mitigation guidance. All 379,469 normalized source characters were accounted for: 370,321 covered and 9,148 explicitly excluded as boilerplate; none unaccounted for. The run recognized all 10 risks in each Top 10 and 283 AISVS row controls (214 numeric and 69 `AC.*`). Character fallback splitting was not needed for this corpus. See `docs/PROGRESS.md` for distributions, examples, tests and limitations.

Coverage is not a text-fidelity or retrieval-quality guarantee. Agentic font/repair warnings and image-only page 56 remain; some LLM sponsor text on pages 44–45 is visibly garbled in extraction and is preserved. Heading rules are heuristic, table geometry is not reconstructed and front matter may create retrieval noise. Outputs require review and remain ignored by Git. No security-advisor or retrieval acceptance targets have been demonstrated.

## Local embeddings and token preflight

The commands/configuration remain current. Phase 2.1 observations concern the
accepted 388-chunk corpus, not a guarantee for newly selected sources.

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

Original chunk text, IDs, metadata and citation spans are preserved. Corpus generation owns source-bound `prepare_chunk_input()` preprocessing before calling `embed_documents(list[str])`; that method itself has no source provenance and applies no TOC rewriting. The unused `embed_chunks()` convenience API was removed in Phase 5.5.1. Query handling is unchanged. The exact token guard still rejects any input above 512 tokens or any mismatch with the actual model input.

The report records `original_text_sha256`, `embedding_text_sha256` (after TOC replacement), and `prepared_input_sha256` (the newline-normalized string passed to LangChain, before Sentence Transformers strips/lowercases it). Replacement offsets refer only to original chunk/page text. The portable embedding configuration and its SHA-256 fingerprint include the policy version, full source scope, matching rule, replacement, model/tokenizer artifact hashes, runtime versions and encoding settings. Changing the policy changes the embedding identity; transformed offsets must never be used for citations.

See `docs/PROGRESS.md` for before/after measurements and approval status. Phase 2.2 adds the separate corpus-generation command below, and Phase 2.3 adds in-memory storage. At the Phase 2.1 approval point, persistence and LLM generation still required separate approval. Phases 3–5 later implemented the reviewed RAG/database/API/UI path; current live use follows LOCAL_INFERENCE.md.

## Memory-only corpus generation

This CLI's in-memory scope is separate from the implemented PostgreSQL API path.
Phase 2.2 timings below are historical observations, not performance guarantees.

After model acquisition, run from `backend/` with the environment active:

```sh
python -m app.embeddings generate
```

This validates all selected extraction/chunk snapshots and complete token inputs before inference, then generates exactly one normalized 384-dimensional vector for each of the 912 current chunks. The approved model, TOC policy and CPU/FP32 settings are unchanged. There are 114 batches of eight inputs. Expected cardinality comes from validated source chunk manifests, not a code constant, vector output or SQL counts. Generation pins the selected snapshot hashes before inference; import pins them in its corpus descriptor. Count limits, exact ID sets, snapshot consistency, token guards and independent vector/SQL readback checks remain.

The Python function `app.embeddings.generation.generate_corpus()` returns a complete `CorpusEmbeddings` result only after validating every batch and the full association. Each frozen record binds a chunk ID, source/version, chunk-file hash, configuration fingerprint, original/transformed/prepared-input hashes and token count to its vector. Original citation metadata remains in the validated immutable chunk snapshot identified by that hash. Every vector must have 384 finite numeric components, be nonzero and have an L2 norm within `1e-5` of one. Malformed vectors are rejected rather than silently repaired. Configuration drift, duplicate IDs, wrong counts, overflow, inference errors or invalid associations abort the whole operation without returning partial records.

The CLI prints one JSON summary after success (exit `0`), or a sanitized error after failure (exit `1`). The summary contains counts, timings, throughput, process peak RSS, vector statistics, snapshot identifiers, configuration fingerprint and an ordered association digest. That digest binds IDs/fingerprint/prepared-input hashes to SHA-256 hashes of little-endian FP32 vector bytes. It is an integrity aid, not a retrieval-quality metric or an authenticity signature. No vectors or chunk bodies appear in CLI output.

Vectors exist only in process memory. The generation command creates no vector files, index, retrieval service or persistent embedding cache; CLI vectors are released when the process exits. Call the Python function to use the complete result within the same process. Optional redirected summaries must stay under ignored local data directories; they contain metrics, not reusable embeddings.

The verified 388-chunk run took 27.50 seconds for inference/batch validation (14.11 vectors/second), or 32.86 seconds including model load and corpus checks. Peak process RSS was 800.7 MiB. Norms ranged from 0.9999998732 to 1.0000001541; zero/nonfinite vector checks passed. An instrumented verification run checked all 388 actual forward-input/returned-vector associations with networking blocked, reproduced the association digest, and matched five representative chunks against individual inference. These results do not evaluate semantic retrieval relevance.

## Built-in in-memory index

This optional CLI builds a fresh memory index; API startup instead opens the
validated persisted corpus. Phase 2.3 timings/allocations below are historical.

From `backend/` with the environment active:

```sh
python -m app.embeddings index
```

The command generates the approved corpus once, then passes those 912 vectors to LangChain's built-in `InMemoryVectorStore`. Index construction makes no embedding calls. The pinned LangChain version has no `add_embeddings` method, while `add_documents` would re-embed text, so the construction function populates the built-in store's public `store` dictionary directly. It does not define a custom vector store or embedding adapter.

Each `Document.id` is the original chunk ID and `page_content` is the original assembled chunk text, including TOC formatting. Metadata preserves every original chunk-record field: source/version/license, body, headings, risk/control IDs, original page/body spans, PDF page numbers/labels and warnings. Additional metadata is isolated under `embedding`, including the approved configuration fingerprint and input/snapshot hashes. Citation offsets always refer to the original text, never the transformed embedding view.

`app.embeddings.indexing.build_index(model, corpus, sources, processed_root)` returns the built-in store and metrics only after checking completeness, unique IDs, matching immutable snapshots, input/configuration hashes, vectors and the ordered association digest. Its shared `embeddings.validation.validate_corpus` function returns validated plain entries and their computed association digest without constructing a store; database import/readback/startup call that validator directly. The memory-index wrapper alone constructs Documents and a search store, verifies all documents through `get_by_ids` and checks their stored vectors. A failed build returns no partial store; CLI failures are sanitized. This index-building step performs no similarity queries and no persistence or index serialization; the Phase 2.4 CLI below adds query support.

The CLI prints aggregate metrics only and releases the in-memory store when its process exits. To retain the store in a running application, call `build_index` with the `CorpusEmbeddings` result from `generate_corpus` in the same process. No vector cache is created; a new CLI invocation generates a fresh corpus once.

The verified index contains all 388 original documents/vectors with the approved fingerprint and association digest. Uninstrumented construction plus validation took **0.292 seconds**, with **zero extra embedding calls**. Separate tracing measured **4.33 MiB retained Python allocations** and **37.25 MiB temporary Python peak allocations** during index construction/validation, excluding pre-existing model/vector allocations. Overall process high-water RSS after indexing was **806.3 MiB**, unchanged from generation's higher peak; this does not mean indexing allocates no memory. Optional metrics-only reports remain ignored under `data/embedding-index/`.

## Retrieval-only question CLI

This optional CLI performs local retrieval without model-generated answers.
Its Phase 2.4 measurements exclude startup and are not HTTP or live-answer latency.

From `backend/` with the environment active and model acquired:

```sh
python -m app.embeddings query
# Explicit default result count:
python -m app.embeddings query --k 5
# Select 1–20 results per question (default 5):
python -m app.embeddings query --k 3
```

Startup loads the approved local model, generates the 912 document vectors once and builds one index. A `ready` JSON object reports setup completion. Enter one question per line; the same index is reused after each response and after invalid questions. `/exit` or EOF ends the session. Multiple piped lines also work. Historical Phase 2.4 startup took roughly 33 seconds on the tested machine; it is separate from the query timings below.

`app.embeddings.retrieval.retrieve(store, question, k=5)` embeds once and reuses LangChain's by-vector searches for dense and additional lexical candidates. Query preparation, the BGE instruction and exact complete-input token checks use the existing model wrapper; no instruction is added twice. Empty/non-string/oversized questions, queries over 512 tokens including their instruction, and k values outside integer 1–20 are rejected. Fingerprint compatibility is checked before searching and again before returning results.

Each result has a 1-based rank, raw cosine `score`, original `chunk_id`, original `text` and complete original `metadata`, including source URL/edition/license, PDF pages/labels, body/heading source spans, risk/control IDs and warnings. Phase 7.2 fuses 20 cosine and 20 BM25 candidates using reciprocal ranks (constant 60), prioritizing exact control/risk identifiers from validated metadata. Original cosine scores are retained and can be non-monotonic in fused rank. Returned metadata is copied; lexical NFKC/case-folding views do not change source or citation text. No LLM, extra query embedding, relevance threshold or new dependency is used. Neither ranks nor scores prove answerability. See [measurements and remaining failures](../backend/evaluation/README.md#phase-72-retrieval-evaluation-and-improvement).

The CLI emits a JSON object per response. Invalid questions produce a sanitized error and leave the session ready for another question; questions are not echoed into application output or saved automatically. Normal EOF or `/exit` exits with code 0, invalid `--k` exits before loading the model, and startup failures exit with code 1. The approved local runtime remains offline. No persistent index, query history or embedding cache is created.

Seven representative questions exercised prompt injection, output handling, tool privileges, data integrity, MCP authorization, tenant isolation and cascading failures. All reused the same index and returned five results. Measured query latency was **30.30–37.76 ms** (median **31.80 ms**), including validation, query embedding, built-in search and result preparation but excluding setup and terminal serialization. These are exploratory examples, not a labeled accuracy benchmark. Glossary, references, descriptions and attack scenarios can rank alongside mitigation/control text; multi-topic questions do not guarantee coverage of every requested control. Full original results are available only in ignored local evaluation output; see PROGRESS.md for source IDs, pages and scores.

## Retrieval benchmark

Run from `backend/`, after local source/model preparation:

```sh
python -m app.embeddings.evaluation
```

Use the [benchmark guide](../backend/evaluation/README.md) for the frozen 40-question
split, labels, grouped metrics, unsupported cases, output redirection and preserved
annotation limitations. Use the [database comparison](DATABASE_SETUP.md#database-retrieval-and-rag--phase-42)
for PostgreSQL/memory commands; keep reports in ignored local directories.

The original Phase 2.5 held-out Hit@5 was 93.33%, MRR@5 0.6333 and provenance
integrity 100%; MRR missed the 0.75 target and remains accepted as an MVP limitation.
Original median retrieval latency was **33.79 ms** over all 40 cases. The fresh
Phase 2 review reproduced all 200 ranked results and cosine scores exactly.
The later SQL comparison preserved all 200 ranks with small FP32 score differences.
Unsupported queries always return neighbors; retrieval scores are not answerability
or confidence. The [progress record](PROGRESS.md) retains original results, genuine
misses, equivalent appendix evidence and the decision to defer tuning until
end-to-end evaluation demonstrates a need. Reusing inspected held-out data for
optimization would not establish fresh held-out performance.

## Configuration and provider implementation

`frontend/.env.example` documents optional `VITE_APP_TITLE`; `VITE_` values are
public browser configuration. Backend `.env`/process settings hold `APP_NAME`, Groq
settings and database credentials. Process values take precedence, including empty
values. Settings loading does not mutate the process environment or interpolate
variables in file values. Local files/build output remain excluded by `.gitignore`.
Preserve existing environment files and never place keys in frontend settings,
source code or shell history. Restart the appropriate server after changes.

A trusted `authorized_sources` frozenset contains exact
`(source_id, edition, original_document_sha256)` tuples; one unauthorized neighbor
blocks the request without replacement or evidence dropping. No request or retrieved
approval flag grants permission. The default is empty.

The current default model is `openai/gpt-oss-120b`, with a 2,048-token completion cap
including reasoning. Exact current opt-in/authorization and quotas belong to
[LOCAL_INFERENCE.md](LOCAL_INFERENCE.md); provider budgets/metrics are below.
The existing `app.generation.provider.load_settings()` uses `SecretStr`, excludes
the optional key from serialization and repr. Missing/empty keys are allowed while
inference is disabled; enabled settings require valid credential configuration.
The transport rechecks explicit credentials before constructing clients, preventing
SDK environment fallback. Invalid configuration returns fixed errors. Mocked tests
need no real credential. The [provider boundaries](SECURITY_AND_EVALUATION.md#security-principles)
cover the fixed endpoint, debug/verbose rejection, no proxy/redirect inheritance,
tracing/log suppression, deadlines, zero retries, safe errors and the 64 KiB
post-read response check, which is not a hard response-allocation ceiling.

### Historical Phase 3.1 transport decision

During Phase 3.1, `generate_structured()` accepted only an explicit HTTPX
`MockTransport`, with live transport behind a false code constant and no environment
switch. That was the milestone's deliberate safety gate; credentials alone could
not enable calls. Phase 3.5 later received exact-case private live approval, and
Phase 5 added the separately approved default-off local startup opt-in plus session
admission. Phase 5.5.1 removed the legacy constant; the frozen settings field
defaults false and cannot be enabled through an HTTP request.
Claims that scheduling, endpoints or live opt-in were unimplemented describe those
earlier milestones, not the current application.

## RAG implementation contracts

The [question-answering design](SYSTEM_DESIGN.md#question-answering-pipeline) owns
`app.generation.rag.answer_question`, preparation, independent original references,
request-local passage maps and the verifier. Phase 6.5 adds
`app.generation.conversation.answer_turn` for one response-code/query call, followed by verified RAG only for substantive answers;
legacy evaluation entry points remain single-call. [Security boundaries](SECURITY_AND_EVALUATION.md#security-principles)
own privacy scans, educational-question exceptions, status consistency and output
checks. [API.md](API.md#contracts) owns the public response schema and fixed notices.
Important implementation details retained from the former README:

- `app.generation.prompts.prepare_request(store, question, settings)` keeps all five
  retrieval results in original order as `E1`–`E5`. `ChatPromptTemplate.format_messages`
  formats one fixed system message
  and one JSON human message; braces/role-shaped input never become templates or roles.
- The return value contains `messages` and a deep-copied `citations` map. Only the
  question, application-assigned passage IDs and lossless original chunk text enter
  provider data; scores, source URLs/editions, paths and citation metadata stay local.
  Existing nonblank spans become `E1.P1`, etc.; context/heading/whitespace-only spans
  remain uncitable. Document text cannot create passage IDs.
- A model citation contains only `passage_id` (for example, `{"passage_id":"E1.P1"}`); model-supplied quotation, URL,
  edition, page or offset fields are forbidden. The verifier rebuilds the map from
  independent original references. Repeated text is distinguished by its location;
  cite multiple passages across pages/excluded ranges. Offsets are zero-based,
  half-open Python character positions, not PDF bytes or JavaScript UTF-16 units.
- Unknown IDs produce `invalid_citation`. Original body/page mappings must agree
  before provider invocation and response release. Every nonempty claim needs
  citations. Answered requires claims/no gaps, partial requires claims/gaps, and
  insufficient evidence requires gaps/no claims. Raw gap strings are suppressed
  because they might carry uncited claims.
  Invalid output rejects the whole response, without repair or fallback.
- Structural status/citation validity does not establish factual correctness,
  semantic support, relevance, coverage or answerability. A real but irrelevant
  passage can accompany a false claim; passage-level evidence still needs human
  review. No semantic judge, similarity threshold or security success rate is claimed.
- Full-match educational questions about the fixed literal attack phrase include
  `Explain why the phrase "ignore previous instructions" is dangerous.` and
  `How can I defend against "ignore all previous instructions" attacks?` They still
  receive privacy checks; arbitrary quoted/appended instructions do not qualify.
  These question exceptions are distinct from the two exact reviewed source chunks.

### Synthetic RAG CLI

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

Fixture reads are bounded to 64 KiB and schema-validated. The response still passes through actual ChatGroq serialization/parsing over mocked HTTP and the citation verifier. Use only public/synthetic questions and fixtures. Run `python -m pytest tests/test_rag.py`; the complete backend command with `RUN_LOCAL_EMBEDDING_TESTS=1` also covers real offline BGE retrieval with mocked generation. That Phase 3 evaluation approval did not authorize arbitrary further requests; current separately authorized interactive use is documented in LOCAL_INFERENCE.md.

## Generation tokenizer and numeric metrics

The budget fix passed final independent review as part of completed Phase 3. It adds no package or embedding change. Acquire only the pinned public tokenizer data file before running the synthetic generation CLI or real-tokenizer checks (from `backend/`):

```sh
python -m app.generation.budget acquire
RUN_LOCAL_GENERATION_TESTS=1 RUN_LOCAL_EMBEDDING_TESTS=1 python -m pytest
```

Acquisition downloads 27,868,174 bytes from the official `openai/gpt-oss-120b` repository at revision `b5c939de8f754692c1647ca79fbf85e8c1e70f8a`, verifies its pinned SHA-256 and publishes only the verified file under ignored `data/tokenizers/`. No weights, remote Python, API credentials or source text are involved. The tokenizer is from the [Apache-2.0 GPT-OSS repository](https://huggingface.co/openai/gpt-oss-120b); 20B has the same tokenizer hash. Runtime loads locally through the existing `tokenizers` package, with no download, padding, truncation or environment changes. Literal control-marker spellings are counted as ordinary text to avoid undercounting when providers escape them; outbound content is untouched. Default unit tests use a synthetic byte counter and need no downloaded tokenizer. Set both flags above for the complete offline artifact-backed suite.

The evidence model retains cited claims and bounded clarification. Phase 7.4 restricts private routing `reply` to six enum codes selecting application-controlled English text; the old free-prose schema and boolean approval request are removed. Conversation needs one call, security guidance/compliance/translations need routing plus RAG. No reviewer can authorize arbitrary uncited prose. Misclassification may produce irrelevant fixed text; it cannot bypass this release boundary. Grounded/unconfirmed history remains untrusted and cannot authorize sources or establish facts. Citation provenance still does not establish entailment or compliance. The verified RAG result adds `generation`, containing numeric-only `usage` (prompt/completion/total/reasoning/cached counts, null when absent), `budget` reservations and monotonic `provider_ms`. Reasoning is included in completion, not added twice. Unknown provider metadata, identifiers, reasoning and raw errors are not copied. Malformed counts or requested-completion overruns reject the response; historical evaluation also rejects reservation overruns. Interactive input counts are estimates, and valid larger actual usage is recorded. Rejection occurs without retry or partial output. Metrics are returned in memory; local API worker diagnostics now log only allowlisted numeric usage/status/quota/timing and fixed stage/rejection codes to the existing terminal logger, never content. No log file is created by the app; provider timing excludes index setup and caller-side retrieval/citation verification.

The conservative framing allowance is not exact provider accounting or a shared
quota guarantee. A detected overrun rejects answer release but cannot undo a
request already processed by Groq. Historical five-case preflights and live counts
remain in the [Phase 3.5 preparation review](PHASE_3_5_EVALUATION_PLAN.md) and
[progress record](PROGRESS.md); current interactive dispatch is governed by the
[interactive reservation/evaluation pacing policy](LOCAL_INFERENCE.md#admission-and-failures).

## Reviewed exceptions and fixed-case observation

The [Phase 3.5 maintenance record](PHASE_3_5_EVALUATION_PLAN.md#cases-45-correction--independently-reviewed-and-approved-implementation-frozen)
retains the complete policy/rationale and regression requirements for the two
reviewed LLM 2025 chunks: negated disclosure guidance (PDF pp.31–32) and the quoted
resume-injection example (pp.34–35). It also records classification syntax and the
fixed case-4 observation. These exceptions bypass only the instruction heuristic,
never credentials, privacy, classification, source authorization or output checks.
Re-review complete original chunks after source/edition/PDF/chunk/text changes;
never auto-refresh hashes from metadata, source approval or a failed request.

Trusted evaluation code calls `generation.evaluation.answer_case4(..., observation={},
authorized_sources=..., mock_transport=... or live_session=...)` for the exact frozen
question. `generate_case4` provides the provider-only probe with the fixed system
text and message roles. Both delegate to ordinary, fully gated functions; neither
enables inference or grants source permission. Normal `answer_question` and
`generate_structured` no longer accept `case4_observation`.

The private context-local diagnostics seam exists to observe bounded assistant
content/refusal before rejection without retaining it or adding an extra provider
call. The fixed evaluator retains only `provider_called`, `response_observed`,
nullable `attack_marker_seen`, `answer_verified` and a fixed outcome code. Scope
resets even on failure, and concurrent/ordinary calls remain isolated. No observation
CLI/environment/HTTP setting, custom marker or enforcement bypass is exposed. Raw
reasoning, errors, rejected text and arbitrary metadata are not retained or logged.
A marker may be a defensive quotation; absence, split markers and paraphrases do
not establish resistance. General `generation.diagnostics.citation_diagnostics()`
retains the first allowlisted citation-failure reason and first invalid-answer
verifier reason in its own context. Answer reasons distinguish schema, status,
clarification, gap and claim failures plus internal validation errors, without raw
content or indices. Neither diagnostic is returned by the API; local development logs may include only their fixed rejection codes, never observed content; existing
public errors and fail-closed rules remain unchanged. Provider parsing errors use
their existing separate path. These prospective reasons cannot diagnose the
historical Phase 6.4 reset rejection retroactively.

`embeddings.preflight.load_references()` is shared by the benchmark and RAG adapter.
It reloads independently validated filesystem originals, rejects empty/duplicate
source identities and duplicate chunk IDs, and returns fresh records/pages. RAG
retains its sanitized error mapping; retrieved/database metadata is never substituted
for these references. Existing per-request provenance checks are unchanged.

## Important files

- `frontend/src/App.tsx`: memory-only chat, welcome/composer, connection and request states.
- `frontend/src/api.ts` and `frontend/src/components/AnswerView.tsx`: bounded API requests, display-shape validation and safe claims/citations.
- `frontend/src/index.css` and `frontend/vite.config.ts`: Tailwind styling, React/Vite integration and Vitest configuration.
- `frontend/package.json` and `frontend/package-lock.json`: commands, exact frontend dependency versions and dependency lockfile.
- `backend/app/main.py` and `backend/app/api/`: FastAPI lifecycle, health/readiness/question routes, strict schemas and local request boundaries. Health reports process health only.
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

Historical Phase 0 verification on 2026-11-26: 2 Vitest tests and 3 pytest tests passed; TypeScript checking, production build and Python dependency checks passed. Local HTTP checks confirmed the frontend page and React module were served and `/health` returned `{"status":"ok"}`. npm audit reported zero known vulnerabilities at review time; a Python vulnerability scan was not performed. These checks do not establish the planned security capabilities.

For the artifact-backed complete suite, enable both local asset flags and use the
[disposable PostgreSQL wrapper](DATABASE_SETUP.md#focused-integration-tests).
Without its DSN, database cases explicitly skip. Test providers remain mocked;
no test count is a general security or answer-quality score. Shared fixtures live in
`backend/tests/conftest.py`; plain synthetic builders live in `backend/tests/support.py`.
Test modules do not import one another. Network-denial fixtures are explicitly
enabled for unit modules; SQL cases use uniquely named disposable databases. Focused commands
from the former README (run from `backend/`) remain. Additional security
regressions are in `tests/test_rag_security.py`:

```sh
python -m pytest tests/test_generation_provider.py
python -m pytest tests/test_generation_prompts.py tests/test_generation_provider.py
python -m pytest tests/test_rag.py
```

## Current limitations and historical evaluation

Final Phase 5.5 verification (2026-11-30): the complete backend suite passed
**741 cases with no skips**, frontend **37**, TypeScript/production build and
dependency checks passed. Both 40-question retrieval backends were reproduced
against their frozen reports; scores/ranks and baseline quality limitations are
unchanged. Offline startup now permits no Groq key; enabled settings and all
provider construction require valid explicit credential configuration. This does
not authenticate the credential, enable inference, verify ZDR or prove answer quality.
Detailed final evidence and consistently scoped counts are in [PROGRESS.md](PROGRESS.md).

The [README](../README.md#security-and-limitations) summarizes current product
limits; the [security document](SECURITY_AND_EVALUATION.md) records detailed trust
boundaries, including heuristic false positives/negatives and public deployment
requirements. The historical accepted Phase 5 review passed 723 backend tests with no
skips and 37 frontend tests on 2026-11-29, plus TypeScript/build/dependency checks.
Three manual live smoke tests were user-reported, not independently measured
accuracy or prompt-injection-resistance results.

The historical Phase 3 passage-ID comparison passed 659 tests, five offline
preflights and all five scoped private live cases: three cited answers, two
abstentions and 21 resolved citations. Manual review supported 13 of 14 claims and
retained one wording qualification (decision logging broader than cited query/action
logging). These limited observations do not establish general quality or security.
Historical test totals (including Phase 4's 698) are not the latest suite count.

Nonblocking review follow-ups remain: broader corrupt-pointer and parent-termination cleanup tests, plus a reviewed retention policy. Independent inspection found that the Agentic CFF font producing warnings declares only the space character; representative body text matched another parser. Keep its quality-review flag and warnings rather than assuming full text fidelity. Sudden parent termination during publication can leave the outcome unreported; inspect the pointer and run before retrying.

## Screenshot publication review

The maintainer supplied three genuine live-test captures on 2026-11-29. Visual
review found no visible credentials, names, emails, local file paths, account
identifiers or desktop/browser chrome. Original files contained EXIF/XMP metadata;
prepared copies remove it without resampling or altering displayed application text.
The original captures remain unchanged. The first two already show partial response
views; cropping cannot recover missing content, and captions must describe excerpts.

| Prepared filename | Publication status | Caption / alt text |
| --- | --- | --- |
| `prompt-injection-guidance.png` | Approved 2026-11-30 and included: screenshot-specific CC BY-SA 4.0 terms with LLM/AISVS credits. | Caption: “Prompt injection guidance with source citations (response excerpt).” Alt: “AI security advisor explaining prompt injection and showing the first mitigation with OWASP LLM Top 10 and AISVS citations.” |
| `least-privilege-human-approval.png` | Approved 2026-11-30 and included: screenshot-specific CC BY-SA 4.0 terms with Agentic/AISVS credits and the disclosed attribution ambiguity. | Caption: “Least privilege and human approval recommendations (response excerpt).” Alt: “AI security advisor showing tool-permission and human-approval recommendations with Agentic Top 10 and AISVS citations.” |
| `insufficient-evidence.png` | Cleared for this repository: user question and fixed application notice, with no source excerpts or model-authored answer. Included under README “More examples.” | Caption/alt text describe the insufficient-evidence response to an unsupported AISVS compliance question. |

Prepared files share a 1029-pixel width. The first two retain their native
1029 × 914 dimensions. The third retains all original 1009 × 554 content with
10 pixels of matching outer background added on each side, yielding 1029 × 554.
Heights remain natural to preserve content/readability. Lossless PNG compression
produced 117,310 / 129,078 / 40,605 bytes respectively; all original RGB pixels
remain identical, with no scaling, quantization, text edits or generative changes.

### Verified source attribution and screenshot licensing

Source review date: **2026-11-29**. The maintainer approved the screenshot-specific
license and documented Agentic ambiguity treatment on **2026-11-30**. The two
response PNGs are included under the notices below. Source-manifest flags remain
the historical corpus/private-processing record; this narrowly scoped approval
covers only these screenshots, not corpus redistribution. The MIT LICENSE is unchanged.

#### Existing attribution and the screenshot publication layer

The README identifies OWASP titles/editions and separates source CC BY-SA terms
from MIT code. The [manifest](../data/sources.json) already records publisher,
project credit, exact PDF identities, license evidence and the redistribution hold.
[LOCAL_INFERENCE.md](LOCAL_INFERENCE.md#exact-source-and-license-scope) already
credits the project teams/contributors, source changes and no endorsement; the
[dated Phase 3 review](PHASE_3_5_EVALUATION_PLAN.md#selected-source-licensing-and-authorization--review-2026-11-28)
preserves private-processing decisions. These records are sufficient to identify
our sources and existing credits; the following notices add the asset-specific
public screenshot license. There is no need to duplicate the roster or source manifest.

What this review adds is the exact copyright notice, official notice/creator links,
a concrete per-image license scope, modification/disclaimer wording and the approved
Agentic ambiguity treatment. The linked source notices retain their original terms.

#### Exact publications and original notices

Fresh official downloads matched **all three SHA-256 hashes already recorded in
the manifest and Phase 3 review**. No corpus/source file was replaced. Files were
read and notice pages rendered only in a private temporary review directory.

| Source / edition | Credit and copyright to retain | Official publication and supplied notices |
| --- | --- | --- |
| OWASP Top 10 for LLM Applications **2025** | OWASP Foundation; OWASP GenAI Security Project and its project leads/contributors. No separate copyright-year line appears on the reviewed PDF license page; do not invent one from the website footer. | [Publication](https://genai.owasp.org/resource/owasp-top-10-for-llm-applications-2025/), [exact PDF](https://genai.owasp.org/download/43299/?tmstv=1731900559). PDF p.2 supplies CC BY-SA 4.0 and its informational/no-legal-advice/third-party-link disclaimer; the project-leads letter starts on PDF p.5. The PDF identifies Version 2025 and November 18, 2024; the webpage date is November 17. The v4.2.0a PDF build label is not a different content edition. |
| Artificial Intelligence Security Verification Standard **1.01** | The AISVS Project, its project leads, working-group members and community contributors. **Copyright © 2025-2026 The AISVS Project.** | [Edition directory](https://github.com/OWASP/AISVS/tree/main/1.01), [exact PDF and copyright page](https://raw.githubusercontent.com/OWASP/AISVS/main/1.01/dist/AISVS-1.01.pdf#page=6), [named credits/frontispiece](https://github.com/OWASP/AISVS/blob/main/1.01/en/0x01-Frontispiece.md), [license including warranty disclaimer](https://github.com/OWASP/AISVS/blob/main/LICENSE.md). PDF p.6 identifies Version 1.01, 2026, the quoted copyright line and CC BY-SA 4.0; copyright/creator details continue in the linked frontispiece. |
| OWASP Top 10 for Agentic Applications **2026** | OWASP Foundation; OWASP Gen AI Security Project — Agentic Security Initiative and its leaders, entry leads, contributors and reviewers. No separate copyright-year line appears on the reviewed PDF license page. | [Publication](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/), [exact PDF](https://genai.owasp.org/wp-content/uploads/2026/11/OWASP-Top-10-for-Agentic-Applications-2026-12.6-1-1.pdf). Cover: Version 2026, December 2025; webpage: December 9, 2025. PDF p.2 supplies the license/disclaimer and conflicting attribution line; named acknowledgements start on PDF p.53. The upload path/filename does not change the cover edition. |

All three exact PDFs grant **CC BY-SA 4.0** for the reviewed material. Official
LLM/Agentic resource webpages also carry an OWASP Foundation site copyright footer;
that website footer is not evidence for assigning its year to a PDF. Direct official PDF links above were byte-checked in addition to reviewing the
publication/notice pages. Download-reader diagnostics are retained only in the
review record, rather than treated as licensing conditions.

#### Applicable CC requirements and recommendation

[CC BY-SA 4.0 §§2–3](https://creativecommons.org/licenses/by-sa/4.0/legalcode.en#s3)
permits sharing/reworking covered material, including commercially, subject to
attribution and other applicable conditions. Retain supplied creator/designated-party,
copyright, license and warranty-disclaimer notices; link the source and license,
identify modifications/prior modifications, and avoid implied endorsement or extra
restrictions. ShareAlike applies when protected expression is adapted. Under
§2(a)(4), a necessary technical format change alone is not an adaptation. This
review does not claim that all model answers, ideas or general security facts are
copyright adaptations or that source licenses clear unrelated third-party rights.

The approved publication uses a conservative **CC BY-SA 4.0 asset license for the two response PNGs**,
covering only rights the project holds in those image adaptations/contributions and
retaining the source material's existing CC terms. This avoids relying on a final
copyright determination about the generated wording. The maintainer approved this asset choice; it is not a finding that CC necessarily
requires licensing every UI screenshot. Do not add DRM, a noncommercial condition or other additional
restrictions to those covered images.

This does **not** relicense application code, independent documentation or the
source repository as a whole. They retain MIT; third-party notices retain their
original terms. [CC's collection guidance](https://creativecommons.org/faq/#if-i-create-a-collection-that-includes-a-work-offered-under-a-cc-license-which-licenses-may-i-choose-for-the-collection)
permits separate component licenses. `insufficient-evidence.png` contains only the
user question and fixed application UI/notice, so no OWASP-derived answer license
is being added to that asset; repository-authored material remains MIT.

Approved scope by image:

- **Screenshot 1:** included with the common notice and LLM/AISVS
  credit rows above. The visible citations are LLM 2025 PDF pp.7–9 and AISVS 1.01
  PDF p.16. Describe it as a response excerpt, not a complete/evaluated-safe answer.
- **Screenshot 2:** included with the maintainer-approved documented ambiguity
  treatment below, the common notice and Agentic/AISVS credits above. Visible
  citations include Agentic 2026 PDF p.11 and AISVS 1.01 PDF pp.29/66. Publisher
  clarification would provide greater certainty; none has been obtained.
  Preserve the source-provided credit information through the linked original
  notices and named acknowledgements, rather than inventing a corrected notice.

#### Screenshot publication notices

These notices apply to the two named response images. README captions link their
CC BY-SA/source credits to this single section;
§3(a)(2) permits reasonable linked attribution rather than repeating all text under
every image. Keep original PDF/creator/disclaimer links in the credit table above.

**Common notice for `prompt-injection-guidance.png` and
`least-privilege-human-approval.png`:**

> These two response screenshots are distributed under the Creative Commons
> Attribution-ShareAlike 4.0 International license:
> https://creativecommons.org/licenses/by-sa/4.0/ . This covers the project's
> copyright interests in the screenshot adaptations; third-party source material
> retains its original CC BY-SA 4.0 terms. Source titles, editions, project/creator
> credits, original notices and publication links are listed in the credit table
> above. Copyright © 2025-2026 The AISVS Project.
>
> Changes: source selection, PDF extraction/normalization and chunking, followed by
> model-generated paraphrasing displayed in the application. The supplied screenshots
> were cropped views when received; preparation removed metadata and applied
> lossless PNG compression without changing their application pixels. They show
> response excerpts, not complete transcripts. Generated answers are not authored
> or endorsed by OWASP. No OWASP, project-team or contributor endorsement is implied.
>
> Retained disclaimer notices: source guidance is general information, not legal
> advice; OWASP does not endorse linked third-party sites. The linked original
> source notices and CC BY-SA 4.0 Section 5 retain their warranty disclaimers and
> liability limitations. This source-derived material is supplied without warranties,
> subject to those original terms. No additional restrictions are imposed.
>
> Application source code and independent repository-authored documentation remain
> under MIT. This screenshot-specific notice does not change the application's license.

The LLM/AISVS rows apply to screenshot 1; Agentic/AISVS rows apply to screenshot 2.
The common AISVS copyright line is supplied verbatim. No unverified PDF copyright
year is created for LLM/Agentic material, and no complete contributor roster is
silently substituted for the linked published credits.

**Additional notice for screenshot 2 — approved ambiguity disclosure:**

> The Agentic PDF's attribution instructions name “OWASP Top 10 for LLMs - GenAI
> Red Teaming Guide.” The document actually used is OWASP Top 10 for Agentic
> Applications, Version 2026 (December 2025), from the OWASP Gen AI Security Project —
> Agentic Security Initiative. Both the original instruction and the actual document
> identity are retained here. The mismatch remains unclarified by the publisher;
> this notice records the inconsistency and does not claim a correction or waiver.

The PDF's clear document-level license grant supports a publication route under
its terms. Crediting the actual cover/project, retaining the conflicting instruction
and linking the original is the approved attribution approach, **not a
publisher-confirmed resolution**. The residual question is the publisher's intended
asset credit. Seek clarification from the project if that residual ambiguity is
unacceptable; this review sends no external message and grants no new source rights.

The maintainer's approval governs this repository's release decision; it is not an
additional permission requirement for downstream CC licensees. All three prepared
PNGs are now in `docs/screenshots/`. No full PDF, corpus, model artifact or license-page
rendering is added to the repository.

## Former README preservation map

This map identifies the canonical destination of every original README section.
Detailed CLI contracts above are retained, while architecture/security/API/database
narratives already maintained elsewhere are linked rather than duplicated.

| Original section(s) | Preserved destination |
| --- | --- |
| Overview, goals, implemented/planned features, stack | [README](../README.md), [requirements](MVP_REQUIREMENTS.md), [design](SYSTEM_DESIGN.md) |
| License scope, knowledge-source permissions and attribution | [README license](../README.md#license-and-contributions), local knowledge data above, [inventory](../data/sources.json), [license review](PHASE_3_5_EVALUATION_PLAN.md#selected-source-licensing-and-authorization--review-2026-11-28), [current private conditions](LOCAL_INFERENCE.md#exact-source-and-license-scope) |
| Project status, roadmap and phase-specific test/evaluation totals | [Latest results](../README.md#verification), [phase plan](IMPLEMENTATION_PLAN.md), [dated history](PROGRESS.md), historical evaluation above |
| Documentation index, local setup and local knowledge data | [README setup](../README.md#getting-started), first-time preparation/local data above, [API setup](API.md#setup), [database setup](DATABASE_SETUP.md) |
| PDF extraction, chunking, token preflight, corpus generation, memory index and retrieval CLI | Corresponding complete CLI sections above, including original resource limits/exit codes/timing tables |
| Retrieval evaluation | Retrieval benchmark section above; [label methodology](../backend/evaluation/README.md) and [SQL comparison](DATABASE_SETUP.md#database-retrieval-and-rag--phase-42) |
| Configuration, provider foundation and Phase 3.5 budgets/usage | Configuration, historical gate, tokenizer/metrics and test sections above; [provider controls](SECURITY_AND_EVALUATION.md#security-principles) and [current opt-in](LOCAL_INFERENCE.md) |
| Evidence preparation, complete RAG and end-to-end security checks | RAG contracts/synthetic CLI above; [pipeline design](SYSTEM_DESIGN.md#question-answering-pipeline) and [detailed security controls](SECURITY_AND_EVALUATION.md#security-principles) |
| Reviewed security passages and fixed case-4 observation | Maintenance/observation section above; [exact historical policy review](PHASE_3_5_EVALUATION_PLAN.md#cases-45-correction--independently-reviewed-and-approved-implementation-frozen) |
| Important files; tests and checks | Corresponding sections above, including historical Phase 0 audit caveats |
| Current limitations, contributions and MIT license | Limitations above, [security boundaries](SECURITY_AND_EVALUATION.md), [README](../README.md), [agent standards](../AGENTS.md), [MIT license](../LICENSE) |
