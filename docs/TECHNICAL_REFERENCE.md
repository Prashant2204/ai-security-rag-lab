# Technical reference

This is the current setup, operation, diagnostics and developer-check handbook for
the local application. Run backend commands from `backend/` unless stated otherwise;
`data/` paths refer to the repository root. Examples use a POSIX shell. They are
instructions for an operator, not authorization for an agent to run inference.

[README](../README.md) owns product scope and the dependency/startup entry point;
[SYSTEM_DESIGN](SYSTEM_DESIGN.md) owns architecture; [API](API.md) owns HTTP contracts;
[SECURITY](SECURITY.md) owns controls; [SOURCES](SOURCES.md) owns permissions/notices;
[EVALUATION](EVALUATION.md) owns methods/results; [BACKLOG](../BACKLOG.md) is the sole
list of unresolved work. Historical workflows and measurements remain at
[7afab22](https://github.com/Prashant2204/ai-security-rag-lab/blob/7afab22/docs/TECHNICAL_REFERENCE.md), not as current instructions.

## First-time corpus and asset preparation

1. Follow the [pinned dependency install](../README.md#install-the-pinned-dependencies)
   and start Docker with Compose. Keep `LOCAL_LIVE_INFERENCE_ENABLED="false"`.
2. Obtain the [five exact PDFs](SOURCES.md#selected-editions-and-exact-identities) separately
   and follow [PDF extraction](#pdf-extraction) with their manifest-relative paths.
3. Follow [document chunking](#document-chunking). Use the documented OWASP defaults
   and the explicit, smaller NCSC/NIST budgets to keep every chunk within the token limit.
4. [Acquire and preflight BGE](#local-embeddings-and-token-preflight) and [acquire the
   generation tokenizer](#generation-tokenizer-and-request-sizing). Network access is
   needed for acquisition. Serving uses the verified local files.
5. [Configure and start PostgreSQL](#configure-and-start), then [migrate and import](#migrate-and-import).
   The SQL import prepares and persists the embeddings for serving.
6. Follow the [corpus-backed application startup and proxy check](../README.md#corpus-backed-application).

The verified installation used Apple Silicon macOS, Python 3.12.3 and Node.js 24.22.2.
Extraction supports macOS/Linux and requires process monitoring; other platforms have
not received equivalent end-to-end installation verification. The local-first €0 budget
is not a promise that hardware, future hosting or third-party inference will be free.

## Local data and publication contracts

The manifest is the only ordinary commit-eligible file under `data/`. Originals remain
in the operator's separately supplied collection; extraction does not copy/move them.
`data/raw/<source-id>/<version>/` is reserved for potential local copies and
`data/processed/<source-id>/<version>/` holds derived snapshots. Do not force-add raw,
processed, embedding, report or environment files. Ignore rules do not protect files
already tracked or a deliberate forced addition.

Extraction and chunking each publish an immutable pair and one atomic `current.json`
pointer. Resolve a pointer once per read, and read both files from that run. Successful
pointer replacement is the commit point. Pre-commit failure preserves the old selection;
post-commit directory-sync failure means published content with uncertain crash durability,
not an unpublished failure or automatic rollback. Inspect the pointer/run before retrying
an uncertain outcome. SQL import has its own transactional activation contract below.

## PDF extraction

These commands describe current extraction. Fidelity observations are recorded in
[EVALUATION](EVALUATION.md#corpus-and-extraction-observations).

Use the backend virtual environment. From `backend/`, set the input directory to your existing local collection:

```sh
source .venv/bin/activate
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

## Document chunking

These are current CLI contracts. Do not regenerate snapshots to reproduce a frozen
historical evaluation; use its recorded artifacts and code revision.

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

## Local embeddings and token preflight

Run these commands after approved extraction/chunking. Local model loading never
acquires files implicitly. Preflight measures actual inputs; character bounds alone
do not establish token fit.

The selected English model is `BAAI/bge-small-en-v1.5` (MIT), pinned to revision `5c38ec7c405ec4b44b94cc5a9bb96e735b38267a`. LangChain's `HuggingFaceEmbeddings` runs it locally on CPU with FP32 weights, normalized 384-dimensional vectors and batch size 8. No API key or paid inference is needed. The real-model and corpus-backed setup was verified on Python 3.12 and Apple Silicon macOS. Hosted Ubuntu CI runs the [synthetic offline gate](#required-offline-checks).

From `backend/`, activate the environment with the pinned requirements installed.
Model acquisition is a separate, network-enabled operation:

```sh
source .venv/bin/activate
python -m app.embeddings acquire
```

Acquisition requests only the allowlisted files from the fixed Hugging Face repository at the pinned revision, without an authentication token. The repository `model-lock.json` records exact sizes and SHA-256 hashes. Verification precedes publication of the local model directory; pickle weights, ONNX files and remote Python code are excluded. The required files total 134,505,940 bytes (128.3 MiB), including model documentation and tokenizer configuration. Artifacts stay under ignored `data/models/`.

After acquisition, run offline preflight:

```sh
python -m app.embeddings preflight
```

This reads and validates the existing manifest-approved extraction/chunk snapshots without modifying them or regenerating chunks. It counts the complete assembled chunk text with the model's tokenizer, special tokens included. Input preparation uses newline replacement, whitespace stripping and configured lowercasing. Query counting includes the BGE instruction. With Sentence Transformers 6, the guard applies the established whole-string normalization in `preprocess`, verifies actual unpadded token IDs and rejects overflow or mismatches before the model forward pass. The limit is 512 tokens; no input is silently truncated or skipped.

The command also runs one synthetic batch of eight 512-token inputs to check CPU inference and report process memory. It does not generate or persist corpus embeddings. The full per-chunk report is written to ignored `data/embedding-preflight/report.json`; it includes snapshot/model hashes, runtime versions, token counts, overflowing IDs/pages and resource measurements. Exit codes: `0` all chunks fit, `2` completed preflight with overflow, `1` validation/setup/write failure. The current corpus returns exit `0` after verified TOC preprocessing.

Policy `aisvs-1.01-toc-leaders-v1` replaces only verified TOC dot leaders with spaces in a separate embedding view. It is restricted by the AISVS 1.01 document hash, extraction-content hash, normalized-page hashes and explicit TOC source ranges on PDF pages 2–5. Each replacement must map through the chunk's source spans to a complete verified TOC entry in the original page. Ordinary punctuation, unrelated documents, query text and page-6 prose remain unchanged. The 151 replacements affect 17 inputs; the mixed TOC/prose input decreases from 516 to 272 tokens. No chunk is dropped or split.

Original chunk text, IDs, metadata and citation spans are preserved. Corpus generation owns source-bound `prepare_chunk_input()` preprocessing before calling `embed_documents(list[str])`; that method itself has no source provenance and applies no TOC rewriting. The unused `embed_chunks()` convenience API was removed in Phase 5.5.1. Query handling is unchanged. The exact token guard still rejects any input above 512 tokens or any mismatch with the actual model input.

The report records `original_text_sha256`, `embedding_text_sha256` (after TOC replacement), and `prepared_input_sha256` (the newline-normalized string passed to LangChain, before Sentence Transformers strips/lowercases it). Replacement offsets refer only to original chunk/page text. The portable embedding configuration and its SHA-256 fingerprint include the policy version, full source scope, matching rule, replacement, model/tokenizer artifact hashes, runtime versions and encoding settings. Changing the policy changes the embedding identity; transformed offsets must never be used for citations.

### Serving query embedding cache

The API worker keeps up to **128** exact query vectors, capped at **384 KiB** of
vector payload plus bounded key and entry overhead. It uses least-recently-used
eviction and a **60-second** monotonic lifetime from insertion. Hits adjust the
eviction order without extending expiration. Expired entries are ineligible and
are removed at the next cache lookup. A new retriever starts with an empty cache.

Keys are per-retriever keyed digests of the exact selected retrieval text and
the pinned encoder configuration fingerprint. The cache holds immutable vectors
in process memory only. If the running encoder fingerprint drifts, the retriever
clears the cache and rejects the request through the existing configuration check.
Hits still require query-token and vector validation, current SQL retrieval,
source eligibility and provenance checks. An entry is written only after that
retrieval finishes successfully. Offline evaluator constructors default to an
uncached retriever. The [comparison and Redis decision](EVALUATION.md#phase-114--serving-query-embedding-cache)
record the experimental and serving results.

## Generation tokenizer and request sizing

From `backend/`, acquire only the pinned public tokenizer file during explicit setup:

```sh
python -m app.generation.budget acquire
```

The existing `tokenizers` dependency reads `tokenizer.json` from
`openai/gpt-oss-120b` at revision `b5c939de8f754692c1647ca79fbf85e8c1e70f8a`.
Expected size is 27,868,174 bytes; SHA-256 is
`0614fe83cadab421296e664e1f48f4261fa8fef6e03e63bb75c20f38e37d07d3`.
The artifact stays ignored under `data/tokenizers/`. No weights, credentials, remote
Python or source content are involved. The verified GPT-OSS-20B tokenizer has the same
hash, but the current application retains GPT-OSS-120B. Other models have no guessed
budget fallback. See [model attribution](SOURCES.md#provider-processing-review).

Runtime verifies the local file and loads it without padding, truncation or downloading.
Literal control-marker spellings count as ordinary text to avoid optimistic special-token
counts; outbound strings remain intact. Missing/corrupt/symlink/oversized assets fail closed.
Before dispatch, the SDK request is sized independently. Its computed budget must
match the interactive serialization plan. Mock SDK replay separately checks exact
outbound bytes.
Packing reuses the fixed system and envelope counts for each turn. Each candidate
still receives a privacy check and complete token and escaped UTF-8 byte sizing of
its dynamic JSON. A bounded process-local cache holds serialized application parameters
and schema bytes. Question, history and evidence bytes are outside that cache.

| Policy | Input/completion sizing | Purpose |
| --- | --- | --- |
| Interactive API | At most 8,000 estimated input **plus requested completion**, 64 KiB request; completion configured 1–2,048 | One evidence call. Schema/parameter overhead is tokenized; no invented framing/TPM safety deduction or local quota ledger. |
| Historical controlled evaluation default | At most 5,500 reserved input, 2,048 completion, 7,548 total, 64 KiB request | Preserves old byte-charged schema overhead plus 1,024 framing reserve. It is not the API quota policy. |

Interactive input allowance is 8,000 minus requested completion, not 8,000 input plus
another 2,048. Hidden provider framing can differ; valid actual input above the estimate
is recorded, not rejected solely for estimate overshoot. Inconsistent counts and requested-
completion overruns still reject. Missing usage is unknown, not zero. Reasoning tokens
are included in completion and cache counts in input; never add them again to totals.
The `generation.budget` names are retained for compatibility, but interactive values
are estimates, not guaranteed provider quota reservations. No aggregate two-call budget
or generated search hint remains.

Interactive passage packing admits whole original spans in rank order and discloses
limited evidence coverage. It does not silently clip text, authorize sources or establish
relevance. Citation IDs are limited to transmitted spans, including page-level omissions.
Original bounded question/history and all five selected candidates are independently
checked before packing. Context/query overflow remains an error rather than truncation.

## Database setup

### Prerequisites and resources

Install and start Docker Desktop with Docker Compose. The pinned image contains
PostgreSQL 17.10 and pgvector 0.8.2, with native ARM64 and AMD64
images. No emulation or local image build is needed on Apple Silicon.

Only PostgreSQL runs in Docker; extraction/model inference remain on the host.
The container is capped at 512 MiB and one CPU, uses 64 MiB shared buffers and ten
connections, and disables parallel query workers. Docker Desktop's VM has its own
memory/disk overhead outside this cap. For an 8 GB machine, start with a roughly
2 GB Docker VM allocation if practical for your other containers; this project
does not change global Docker settings. Run one import at a time and stop unused
containers. Previous host embedding runs peaked around 0.8 GiB RSS; the cap is not
a bound on the combined host/VM footprint. Imports retain the approved batch size
of eight and CPU/FP32 model settings.

The 912 current raw vectors occupy about 1.34 MiB (912 × 384 × 4 bytes). PostgreSQL tables,
indexes, JSON provenance, WAL, volume initialization and the image need additional
disk space. Keep roughly 1 GB free for the initial database/image, plus the
existing model/snapshot storage. Old corpus versions are retained; cleanup and
backup automation are not implemented.

### Configure and start

From the repository root, create the ignored `backend/.env` from the example if needed.
Generate three distinct passwords directly into the file without printing them or
putting them in shell history:

```sh
[ -f backend/.env ] || (umask 077 && cp backend/.env.example backend/.env)
backend/.venv/bin/python - <<'PY'
import os
from pathlib import Path
import secrets
from dotenv import dotenv_values

path = Path('backend/.env')
values = dotenv_values(path, interpolate=False)
lines = []
for role in ('ADMIN', 'IMPORT', 'READ'):
    key = f'DATABASE_{role}_PASSWORD'
    if not values.get(key):
        lines.append(f'{key}="{secrets.token_hex(32)}"')
if lines:
    with path.open('a') as handle:
        handle.write('\n# Local database credentials\n' + '\n'.join(lines) + '\n')
    os.chmod(path, 0o600)
print('Database credentials configured; existing values preserved.')
PY
docker compose --env-file backend/.env config --quiet
npm run db
```

Defaults: host `127.0.0.1`, port `5433`, database `rag`. Optional backend settings
are `DATABASE_HOST`, `DATABASE_PORT` and `DATABASE_NAME`; this Compose service
creates the fixed database `rag`, so leave the name unchanged for this setup.
Set `DATABASE_PORT` in the environment file if the default port is occupied.
Backend process environment overrides file values, including empty values.
Compose reads only the explicitly listed database variables into the container;
the Groq key is not passed to Docker. Avoid plain `docker compose config`, container
environment dumps and printed DSNs: they can disclose database passwords.

The named `postgres_data` volume survives container recreation and ordinary
`docker compose down`. Do not use `down --volumes` unless you intentionally want
to delete this project's database. Original files are not in this volume.
Stop just this database to release resources:

```sh
docker compose --env-file backend/.env stop db
```

The initialization SQL creates `rag_importer` and `rag_reader` on the first empty
volume only. Changing `.env` passwords does not rotate existing PostgreSQL roles.
An initialization failure can leave a partially initialized volume; inspect and
repair it before retrying, rather than assuming a restart reruns initialization.
Never delete an existing volume to resolve credentials or initialization problems
without first checking its contents and retaining any needed data.

### Migrate and import

From `backend/`, with the existing verified local model and processed snapshots:

```sh
source .venv/bin/activate
python -m app.storage migrate
python -m app.storage import
```

Migration uses `rag_admin`; import uses `rag_importer`; retrieval uses `rag_reader`
with `default_transaction_read_only=on`. HTTP serving uses the same restricted reader. The importer has
SELECT/INSERT/UPDATE on the four knowledge tables, no DELETE or schema privileges;
the reader has SELECT only. The administrative role is restricted to explicit
setup/test commands. All connections have a five-second connection timeout;
ordinary statements and lock waits are limited to 30 seconds and five seconds.

`migrate` applies numbered SQL files and their SHA-256 history in one transaction.
Repeated runs apply zero migrations. Changed/unknown applied files fail closed;
add a new migration instead of editing an applied file. The four domain tables
are `knowledge.corpora`, `documents`, `chunks` and `embeddings`; the technical
`public.schema_migrations` table records migration history.

`import` reuses approved source loading, immutable snapshot validation, local
embedding generation and the shared `embeddings.validation.validate_corpus`
association/provenance validator. Import and readback use validated plain entries;
they do not construct a LangChain memory store or provide a serving fallback.
No extraction, chunk rewriting, external inference or model downloads occur.
Original deterministic chunk IDs, complete source/license records, original
text/body, page spans and embedding input/configuration hashes are retained.
Vectors are persisted as pgvector's FP32 `vector(384)` with matching FP32 hashes.

A corpus identity hashes ordered source metadata, immutable snapshot identities
and embedding configuration. Identical re-imports validate database readback
against independently loaded original files and reuse saved vectors without
document inference. A different identity creates a complete new corpus version.
Imports serialize using a transaction advisory lock. Insertion, readback checks
and activation commit together; a failure rolls back all new rows and retains the
previous active corpus. Exactly one corpus may be active. Re-importing an older,
unchanged corpus can deliberately reactivate it. No automatic repair of corrupt
saved rows occurs.

Successful commands print counts, corpus hashes and reuse status only; failures
print fixed codes and exit nonzero. A lost connection during commit can leave the
outcome uncertain: after reconnecting, re-run the same import to verify/reuse the
stored corpus. No query/answer/history tables or automatic content logs exist.
PostgreSQL query-statement logging is disabled, including failed-statement text;
ordinary operational errors may still appear in local database logs. Keep the
volume and any backups private and outside Git; local persistence is not approval
to publish derived source content. PostgreSQL data-at-rest encryption and an OS
sandbox are not provided here.

Independent citation verification continues to require the original local
snapshots. Database readback must not replace those references. Hash checks detect
inconsistency; they do not authenticate against an administrator who changes both
records and their hashes or controls the local originals.

## Memory-only and synthetic developer CLIs

These optional local tools are separate from persisted SQL serving. Each new memory
CLI process regenerates document vectors once; it is not an embedding cache. SQL API
startup never invokes these commands and does not fall back to them on dependency failure.

```sh
# From backend/, after approved snapshots and local model setup:
python -m app.embeddings generate
python -m app.embeddings index
python -m app.embeddings query --k 5
# Synthetic pages and mocked ChatGroq only; no real corpus/key/live mode:
python -m app.generation "Which security controls should I apply?"
```

`generate_corpus` validates all selected snapshots/complete token inputs, creates one
normalized 384-dimensional vector per current chunk in batches of eight and returns
only a complete association-validated result. Records bind source/chunk/snapshot and
configuration/input hashes to FP32 vectors. Zero/nonfinite/wrong-dimensional/non-normalized
vectors, duplicate/missing IDs, configuration drift and late failures reject the whole
operation without partial output or automatic repair. CLI success prints numeric/hash
summary metadata; failure prints a fixed code. It writes no persistent vector files.

`build_index` uses LangChain's built-in `InMemoryVectorStore`, populated with the
already generated vectors through its public dictionary. `add_documents` would re-embed
text, so it is not used. Independent snapshot association validation is shared with
SQL import; only this memory wrapper constructs a search store and verifies readback.
Original text/metadata remain intact; embedding metadata is separately namespaced.
A matching hash is an integrity check, not authentication against a hostile local writer.

`query` reuses one memory index across questions and after invalid questions. `/exit`
or EOF exits; `--k` accepts integers 1–20. Retrieval validates complete input/fingerprint,
embeds each question once and fuses dense/BM25/exact-ID candidates. Metadata is copied;
returned score is raw cosine, which need not decrease with fused rank. Neither rank
nor score is confidence. Query text is not automatically saved; explicitly retained
content-bearing output must remain private. Compare retrieval backends using the
[EVALUATION commands](EVALUATION.md#retrieval-benchmark-v1).

The synthetic generation CLI builds five authored pages and uses HTTPX MockTransport
through actual ChatGroq serialization/parsing and the ordinary citation verifier.
It never loads/authorizes the real corpus or reads real provider credentials. Its
first-neighbor response fixture demonstrates plumbing, not answer quality. Optional
`--mock-response /path/to/synthetic-response.json` reads at most 64 KiB and still
requires schema/citation/output validation. For example:

```json
{"status":"insufficient_evidence","claims":[],"gaps":["Synthetic missing evidence."]}
```

Commands return exit 0 on success and sanitized failures/nonzero on rejection. No live
flag exists for the synthetic CLI. Old fixed-case evaluation uses dedicated trusted
entry points described in EVALUATION, never the ordinary API or a generic observer option.

## Private interactive inference

Preserve the existing ignored `backend/.env`. Offline startup allows `GROQ_API_KEY`
to be unset or empty. Before enabling inference, configure a valid backend-only
key in a local editor; then
set exactly:

```dotenv
LOCAL_LIVE_INFERENCE_ENABLED="true"
GROQ_MODEL="openai/gpt-oss-120b"
GROQ_MAX_COMPLETION_TOKENS="2048"
```

Missing/empty credentials reject enabled startup; malformed configured keys also
reject safely. Validation checks local configuration, not provider authentication.
`GROQ_API_KEY` must remain backend-only and belong to the previously confirmed
Global ZDR organization. Never paste the key into chat, shell commands, source
control or `VITE_` configuration. No credential-test/model-list/warm-up call is
needed. Confirm the organization's remaining quota in the Groq Console before a
session; this application cannot establish account/ZDR state through readiness.
Process environment overrides file values, including an explicit `false`; clear a
stale `LOCAL_LIVE_INFERENCE_ENABLED` override before starting. Only the literal
strings `true` and `false` are accepted. Missing means false; empty/invalid values
fail startup safely. This opt-in is independent of source authorization: startup
selects the fixed reviewed tuples in [SOURCES](SOURCES.md#selected-editions-and-exact-identities); requests cannot add sources or policy.

Stop existing backend and Vite processes with Ctrl+C, then start from the repository
root in separate terminals. Do not use reload mode, multiple workers, public binds,
tunnels or a public reverse proxy.

Database:

```sh
docker compose --env-file backend/.env up -d --wait db
```

From the repository root, start the normal backend launcher so Live operations
publication runs alongside the loopback API.

```sh
# Let the reviewed backend .env values take effect; preserve the existing key.
unset LOCAL_LIVE_INFERENCE_ENABLED GROQ_MODEL GROQ_MAX_COMPLETION_TOKENS
npm run backend
```

Frontend:

```sh
cd frontend
npm run dev
```

Open [the local interface](http://127.0.0.1:5173), reload the tab and select
**Check connection** if needed. Expect **Local resources ready** and **Local live
inference is enabled**. Neither startup nor readiness invokes Groq. Submit only
nonsensitive questions, one at a time. The frontend includes bounded recent user/assistant
text from this tab with follow-ups; clear/reload removes it. Older/oversized messages
may be omitted, with counts shown; per-request token/body sizing can still reject long contexts. All included
history is untrusted and privacy-checked; prior answers are not source evidence.
Keep previous turns nonsensitive as well. Readiness reports the startup opt-in,
not available quota, provider reachability, answer correctness or source clearance
for every possible retrieved result.

To disable: set `LOCAL_LIVE_INFERENCE_ENABLED="false"` (or remove the setting), stop
and restart the backend, then check the connection again. Changing a file or
clearing the chat does not change the running backend's policy/session.

### Cooldown and safe failures

The maintainer-confirmed organization allowances recorded during implementation were:
**30 requests/minute, 1,000 requests/day, 8,000 tokens/minute, 200,000 tokens/day**.
Groq enforces these shared quotas, including usage outside this process. No local
RPM/TPM/day ledger or interactive session-lifetime counter duplicates them. Restarting
or clearing chat does not replenish Groq quota. [Groq rate-limit documentation](https://console.groq.com/docs/rate-limits)
describes organization scope and response headers; TPM is not the model context window.

Only an **actual provider HTTP 429** establishes an interactive cooldown. Honor the
longest valid bounded `Retry-After` or token-reset duration, including when remaining
tokens are positive. Daily-request reset timing contributes only when remaining requests
are zero. Successful responses/low balances alone do not create a wait.
Missing/malformed cooldown headers supply no guessed delay and never permanently stop
the interactive process. An explicit manual retry may receive another Groq rejection;
there are no automatic retries, sleep queues or hidden additional calls.

`provider_rate_limited` is HTTP 429, including an unexpired cooldown established by
an earlier Groq rejection. Question preflight checks for an active cooldown after
input and readiness validation, before retrieval and packing. The SDK request hook
checks final admission before dispatch. `Retry-After` is returned only when known.
Local worker/body capacity uses **503 `service_busy`**, input/body sizing uses **422/413**, and timeouts
use **504/408**. None is presented as Groq quota exhaustion. The SDK still has zero
retries; cancellation retains the single active worker until actual work ends.

A confirmed numeric `Retry-After` displays a countdown and disables send and retry
until expiry, including after clearing chat. Expiry sends nothing automatically. The
backend monotonic cooldown remains authoritative across tabs and reloads. A manual
retry runs retrieval and makes a new single-call request when admitted.

### Content-free development diagnostics

The Uvicorn INFO terminal logger emits **`development_request`** at the end of
each question's ASGI handling, including early rejections. An opaque, server-generated
`request_id` joins it to **`development_inference`** if a worker starts. The HTTP
record includes the final observed status, fixed error code, intake time and total
ASGI time. Intake covers the local and body checks through handoff to parsing, or
through the initial rejection. Completion reflects the server-side ASGI send.
Client receipt remains unobserved. Disconnect, cancellation and send failure are
recorded when observed.

The worker record measures preflight, preparation, context selection, retrieval,
evidence validation, packing, verification and response validation. Stage offsets
are relative to the worker start. Preparation includes context selection and
retrieval. Context mode records whether one previous user turn was added.
Retrieval and packing report counts. The provider fields retain their existing
meaning.

- Call index/purpose (`rag_generation`), local dispatch and its offset from worker
  start, provider status/allowlisted finish reason and call duration in milliseconds.
- Validated provider prompt/completion/total counts, optional reasoning/cache counts,
  and per-turn totals. Missing/invalid/unreported counts remain null, never zero.
  Reasoning is included in completion, not added to total a second time.
- Only allowlisted quota headers, parsed as numbers: limit/remaining/reset for requests
  and tokens plus Retry-After. Reset/retry durations are seconds; absent fields are
  omitted and malformed values are null. Raw header strings and client and provider IDs are excluded.
- Failed call index, last call index, fixed failure code and existing private citation/
  answer rejection codes. Output failures use `output_sensitive_data`,
  `output_unsafe_unicode`, `output_invalid_text`, `output_instruction_disclosure` or
  `output_validation_internal_error` in `answer_failure_reason`; no field/value is retained. A provider 200 followed by application rejection is distinct
  from a failed model call. An already-active cooldown has a `preflight` failure
  and an empty call list. A cooldown reached at final admission has dispatch false
  and no provider status. Timing includes preflight/SDK parsing; it is not server compute time.
- HTTP 400 adds a per-call `provider_error_category`: exact `json_validate_failed`,
  `tool_use_failed` or `context_length_exceeded`, otherwise `unclassified_bad_request`.
  Other calls retain null. Only the SDK's parsed `error.code` is inspected; messages,
  failed generations, raw bodies and arbitrary codes are never copied into diagnostics.
  This field does not change public errors or retries and cannot diagnose older logs.

No prompt, question/history, passage, generated/rejected response, reasoning text,
credential, personal data or raw exception is logged. Metadata is scoped to the worker
turn; logging failure cannot change the answer/security outcome. The app creates no
log files. Operator terminal capture may retain these numeric records. The local
launcher also uses these records for automatic aggregate publication. The raw
trusted evaluation observer remains separate.
[Live operations runbook](#analytics-dashboard)

[Groq documents](https://console.groq.com/docs/rate-limits) request headers as **RPD**,
token headers as **TPM**. They do not expose every bucket (e.g. RPM/TPD remaining).
Unknown usage on a rejected/transport-failed call cannot establish actual token cost.
A timed-out or cancelled HTTP request can be followed by worker completion with the
same ID. The worker keeps its slot until the operation finishes.

## Tests and checks

### Fast development feedback

Run the unstaged and staged checks before the scoped tests. These Git commands
report whitespace errors and conflict markers on changed lines. New files are
covered once staged. Run formatting explicitly on the files in scope.

```sh
git diff --check
git diff --cached --check
```

After the [pinned development install](../README.md#install-the-pinned-dependencies),
use `npm run lint:backend` from the repository root for Python changes. It runs
Ruff over `backend/` with `F401`, `F821` and `F841` for unused imports, undefined
names and unused local assignments. It reports findings without fixes or a cache.

Use `npm --prefix frontend run typecheck` when a TypeScript edit needs a quick
type check. Run the applicable [offline checks](#required-offline-checks) before
handoff. For browser behavior, use the [synthetic smoke](#synthetic-browser-smoke).
For application startup, follow the [README](../README.md#getting-started).

### Shared agent instructions

Start from the repository root and use [AGENTS.md](../AGENTS.md) as the common
guide. Claude Code v2.1.277 and later can load it directly. Check `/context all`
under Memory files if a local override changes which instructions load. For
sessions without native support, Claude Code supports an `@AGENTS.md` import in
`CLAUDE.md`. Open the linked skill files from `AGENTS.md` when the client does
not list them. [Claude Code instruction loading](https://code.claude.com/docs/en/memory#agentsmd)

### Required offline checks

GitHub Actions runs **Offline quality checks** on pull requests and pushes to `main`
on the standard `ubuntu-24.04` x64 runner with Python 3.12 and the Node version in
`.nvmrc`. Protected `main` requires this check. Maintainer approval is a separate
project requirement in [AGENTS.md](../AGENTS.md#repository-standards).
See [CI configuration](../.github/workflows/ci.yml) and [recorded results](PROGRESS.md#current-checkpoint).

For local Ubuntu x64 verification, run this from the repository root after
creating `backend/.venv` and before installing `requirements-dev.txt`. The official
CPU build satisfies the same `torch==2.13.0` pin. The CI job checks the installed
build and runs `pip check`.

```sh
backend/.venv/bin/python -m pip install --only-binary=:all: --no-deps \
  'https://download-r2.pytorch.org/whl/cpu/torch-2.13.0%2Bcpu-cp312-cp312-manylinux_2_28_x86_64.whl#sha256=4ca4a9394b0c771238a4f73590fdbbc4debad85ed0fa63d026ae1b085da7d6e2'
```

After completing the [pinned dependency install](../README.md#install-the-pinned-dependencies),
run these commands from the repository root:

```sh
(cd backend && HF_HUB_OFFLINE=1 LOCAL_LIVE_INFERENCE_ENABLED=false .venv/bin/python -m pytest --offline-ci -ra)
npm --prefix frontend test
npm --prefix frontend run build
```

When migrating an existing backend virtual environment to the P1 serializer pins,
install the new pins first, then run `backend/.venv/bin/python -m pip uninstall -y orjson`
and `backend/.venv/bin/python -m pip check`. A fresh pinned environment contains
no `orjson`. For new isolated SDK rehearsals, install the current backend and
experiment pins in a separate environment. Preserve recorded historical environments
and reports for reproduction.

The required Python tests use synthetic fixtures and mocked providers with
outbound sockets denied. Tests that require PostgreSQL, pinned BGE weights or the
pinned generation tokenizer report those reasons as expected skips. Unexpected
collection or test skips and runs that execute zero tests fail the job. The
frontend and API tests share a synthetic request fixture for correction, follow-up
and reset.

The job summary binds the evidence to the exact checked-out Git SHA. It records
setup, test and build outcomes, aggregate JUnit counts, expected skip reasons and
SHA-256 digests of the tracked pins and benchmark inputs. A skipped step with
no report shows counts as unavailable. A passing test step must have usable
counts. The pinned development-only XML parser rejects DTDs and entities. If it
cannot load, the summary still reports step outcomes with JUnit counts unavailable.
Raw JUnit stays on the runner. Run Chrome and private replays locally.
[Phase 13.3 verification](EVALUATION.md#phase-133--continuous-verification-and-replay)

On Ubuntu and macOS, extraction tests need `/bin/ps` to read child-process RSS. If a
restricted shell reports `memory_monitor_unavailable`, run the checks from a
local shell that permits process inspection.

### PR security scans

The separate `Security scans` workflow runs on pull requests with read-only
repository access and checksums for both tool binaries. Gitleaks scans the
tracked commits in the PR base-to-head range, including changes removed by a
later commit. The summary records only the range and scan status. OSV-Scanner
checks the PR head's Python runtime, development and isolated experiment pins
and the npm lockfile. It queries OSV using package names and versions.
[Workflow](../.github/workflows/security.yml)

To reproduce locally, use Gitleaks 8.30.1 and OSV-Scanner 2.7.1 for your platform.
Verify the release digests, put the tools on `PATH`, and use a full checkout
with both PR commits available. [Gitleaks release](https://github.com/gitleaks/gitleaks/releases/tag/v8.30.1) ·
[OSV-Scanner release](https://github.com/google/osv-scanner/releases/tag/v2.7.1)

From the repository root, set `base` to the PR base SHA and `head` to the PR head
SHA, then run the checks.

```sh
python3 .github/scripts/check_secret_scan.py
sh .github/scripts/security_scan.sh secrets "$base" "$head"
sh .github/scripts/security_scan.sh dependencies "$head"
```

A detected secret pattern fails the scan step. Review findings locally with
Gitleaks redaction enabled and keep detailed output out of PR comments. An
incomplete scan also fails and should be retried after resolving the missing
history, tool, manifest or advisory service. Dependency findings are advisory.
Review the affected version, actual usage and available fix before proposing
changes. [Baseline and triage](EVALUATION.md#phase-134--security-scanning-and-advisory-baseline)

### Synthetic browser smoke

Install Google Chrome and use Playwright 1.58.2, the verified test version. If you
already have that module, set `PLAYWRIGHT_MODULE` to its absolute path. Otherwise
install it in a temporary directory outside the project. From the repository root:

```sh
browser_tools="$(mktemp -d)"
npm install --prefix "$browser_tools" --ignore-scripts --no-audit --no-fund --save-exact playwright@1.58.2
export PLAYWRIGHT_MODULE="$browser_tools/node_modules/playwright"
npm --prefix frontend run test:browser
```

Keep port 4173 free for the temporary Vite process. FastAPI uses a free loopback
port and Vite retargets the normal proxy rules for the test. The browser check
requires zero external page requests. Phase 14.4 verified installed Playwright
1.62.1 when the offline cache lacked 1.58.2. The command above keeps the documented
pin for a fresh setup. The negative control should exit at the Analyst/chart
agreement assertion:

```sh
npm --prefix frontend run test:browser -- --negative-control
```

### Local release and rollback rehearsal

Create a separate checkout with `git worktree add --detach <new-path> <candidate>`.
Record the candidate SHA, a known-good release SHA, the verifier revision and the
dependency pins. Copy the installed `frontend/node_modules` on the same host
when the frontend lockfile matches. Prepare a separate copy of the exact
compatible Python environment for each distinct set of pins, or create it
through the [pinned install](../README.md#install-the-pinned-dependencies).
Before starting each revision, place its copied environment at
`backend/.venv`, verify the installed runtime and development pins, and run
`python -m pip check` with that environment's interpreter. Preserve existing
environment files, assets and data in their original locations. Export
`PLAYWRIGHT_MODULE` for the installed [browser tooling](#synthetic-browser-smoke),
set `report_dir` to a new private directory outside the rehearsal checkout, and
leave loopback port 4173 free.

This historical same-pins example runs from the isolated worktree. The same
browser verifier follows each checked-out revision's frontend, API and synthetic
fixtures. For differing pins, select the matching Python environment at every
revision switch before running the build and smoke checks.

```sh
(
  set -eu
  candidate=$(git rev-parse '43f2d08^{commit}')
  known_good=$(git rev-parse 'v0.1.0^{commit}')
  verifier=$(git rev-parse 'ec66ab7^{commit}')
  driver=frontend/node_modules/.release-smoke.mjs
  git show "$verifier:frontend/scripts/check-browser.mjs" > "$driver"
  unset GROQ_API_KEY LANGCHAIN_API_KEY LANGSMITH_API_KEY
  export HF_HUB_OFFLINE=1 LOCAL_LIVE_INFERENCE_ENABLED=false
  export LANGSMITH_TRACING=false LANGCHAIN_TRACING_V2=false
  for stage in candidate rollback restored; do
    test -z "$(git --no-optional-locks status --porcelain)"
    revision=$candidate
    if [ "$stage" = rollback ]; then revision=$known_good; fi
    git switch --detach "$revision"
    git rev-parse HEAD > "$report_dir/$stage.revision"
    npm --prefix frontend run build > "$report_dir/$stage.build.log" 2>&1
    node "$driver" > "$report_dir/$stage.browser.log" 2>&1
  done
)
```

A failure stops the sequence. Preserve the logs, confirm the fixture's Vite and
FastAPI listeners have exited and its temporary directory is gone, then retry in
a fresh report directory. Verify the restored SHA and the active checkout status
before removing rehearsal-only files. The browser smoke uses Vite's development
proxy and a synthetic readiness resource. The separate build checks compilation
and bundling. [Rehearsal evidence](EVALUATION.md#phase-144--local-release-and-rollback-rehearsal)

| Recovery scope | Procedure |
| --- | --- |
| Application code | Stop the affected application processes, select the recorded compatible revision and dependencies, rebuild, and restart on loopback. Preserve existing volumes and configuration. Run the health/readiness and browser checks, then use the corpus-backed [proxy smoke](#local-asset-and-evaluation-checks) before returning a corpus-backed app to use. |
| Database | Check the applied migration ledger against the target code. A schema mismatch blocks a code-only rollback. Verify a private backup by restoring it to a disposable database before separately approving any restore of active data. [Migration contract](#migrate-and-import) |
| Corpus | Identify the last verified source snapshots and embedding fingerprint. Verify their hashes and provenance, then deliberately reactivate the matching retained corpus through the import path. Validate database readback and readiness against the original snapshots. [Import and activation](#migrate-and-import) |
| Configuration | Recover the reviewed local settings from a trusted copy, check process overrides and compatible database roles, and start with inference disabled. Handle database password rotation separately from changes to the environment file. [Local configuration](#configure-and-start) |

#### Corpus-aware rollback with differing embedding fingerprints

The [P2/P3 rehearsal](EVALUATION.md#p2p3-release-and-rollback-rehearsal) verified
the release, P1 rollback and release restoration using different dependency
pins and their matching retained corpora in a disposable local database.

1. Record the original corpus inventory, active ID and migration ledger. Clone
   the local database containing both verified corpora to a uniquely named
   disposable database using a local administrator connection to a separate
   maintenance database when the source has no open sessions. Keep the existing
   data volume and database intact. Use the existing database roles and pass the
   disposable `DATABASE_NAME` and required local credentials only to the backend
   and import processes. Keep credentials out of logs and the worktree.
2. Copy the approved local model bundle, tokenizer and processed snapshots into
   the worktree. At each revision, use the matching verified environment,
   compare the applied migration ledger with its migration files, and verify
   the model lock and embedding configuration fingerprint against the retained
   corpus. Before every import, set `rehearsal_db` to the independently recorded
   name of the disposable clone. From `backend/`, use the matching interpreter
   and the same scoped importer configuration for both commands below. The
   check queries the effective database through the importer's connection helper.
   A missing name, mismatch or connection/query failure must stop the rehearsal
   before import.

   ```sh
   .venv/bin/python - "$rehearsal_db" <<'PY' && .venv/bin/python -m app.storage import
   import sys
   from app.storage.database import connect

   expected = sys.argv[1]
   if not expected:
       raise SystemExit("disposable_database_name_missing")
   with connect() as connection:
       actual = connection.execute("SELECT current_database() AS name").fetchone()["name"]
   if actual != expected:
       raise SystemExit("disposable_database_mismatch")
   print("Verified disposable database target")
   PY
   ```

   Before starting the application, require `reused: true`, the recorded
   corpus ID and expected counts, and exactly one active matching corpus.
3. Keep ports 8000, 5173 and 4173 free for the rehearsal. Build the frontend,
   start FastAPI and Vite on loopback with inference disabled, and run
   `npm --prefix frontend run test:integration` from the rehearsal root to verify
   health, corpus-backed readiness and disabled-generation responses. Stop
   those listeners, then run the [synthetic browser smoke](#synthetic-browser-smoke).
   Repeat for the rollback and restored release with the matching environment.
4. Verify the restored clone inventory and active corpus, remove the disposable
   database, and compare the original inventory and migration ledger with the
   before snapshot. Return the database service to its prior running or stopped
   state. Keep the revision-bound logs, pin checks, import receipts, build
   manifests and evidence hashes in a private report directory.

This procedure covers retained-corpus activation with a compatible schema.
Backup restoration, schema downgrade and active-data recovery require their own
rehearsal.

### Local asset and evaluation checks

With the pinned model and tokenizer already present, run
`RUN_LOCAL_EMBEDDING_TESTS=1 RUN_LOCAL_GENERATION_TESTS=1 python -m pytest -ra`.
Use the [disposable PostgreSQL wrapper](#disposable-postgresql-tests) to cover
database-backed cases. With the local app and corpus running and inference disabled,
the existing Vite proxy smoke check runs with `npm run test:integration` in `frontend/`.

Record the revision, commands, test mode, passed/skipped counts and reasons, asset
identities and provider mode. Report synthetic, pinned-asset and PostgreSQL
checks separately from retrieval metrics and live answer effectiveness.

### Offline evaluation replay

From the repository root, use `npm --silent run eval:offline` with `baseline`,
`judge` or `paired`. The launcher uses the pinned backend environment, disables
generation and tracing, and records the checkout SHA and working-tree status on
stderr. Create a private output directory before each replay and save stderr with
the report to preserve that identity.

```sh
report_dir=$(mktemp -d "$PWD/data/evaluation/replay.XXXXXXXX")
```

The baseline needs approved local processed snapshots, BGE weights, the pinned
tokenizer and the private Phase 9.1 dataset. It uses local embeddings and creates
a new private report. [Baseline method](EVALUATION.md#phase-91--offline-advisor-baseline)

```sh
cases="$PWD/data/evaluation/phase9-1/cases.json"
npm --silent run eval:offline -- baseline --dataset "$cases" \
  --sha256 506b624e78c72c0ee20bed472214386f12b39be2f05e9bd2146674012fd71969 \
  --output "$report_dir/baseline.json" 2> "$report_dir/baseline.stderr"
```

Judge replay needs only the already recorded assessment batch and its frozen
reference. With the private artifacts present, take both digests from
`artifacts_sha256` in the matching lock. Stop if either file fails verification.
The frozen-v2 author-scripted mock batch is an example of a scoring check.
[Frozen-v2 lock and method](EVALUATION.md#phase-122--revised-v2-review-candidate)

```sh
judge_dir="$PWD/data/evaluation/phase12-2/frozen-v2"
reference="$judge_dir/holdout-author-reference.json"
assessments="$judge_dir/holdout-mock-assessments.json"
reference_sha=8b835311bc588bff3d4901e44ec1d65f2cca1c215944317161da27576d497b7b
assessments_sha=9e7a4ce08d3fbb7ae78733b150db65b419c03ad914e5ac8524e799482620690f
printf '%s  %s\n' "$reference_sha" "$reference" "$assessments_sha" "$assessments" | shasum -a 256 -c &&
  npm --silent run eval:offline -- judge --reference "$reference" \
    --sha256 "$reference_sha" --assessments "$assessments" \
    > "$report_dir/judge.json" 2> "$report_dir/judge.stderr"
```

Keep replay inputs and reports under ignored `data/evaluation/` directories.
Judge replay checks the recorded grades against the frozen rubric. Live answer
quality and independent rubric adjudication require separate evidence.

### Paired mock evaluation

Use the tracked synthetic fixtures to rehearse repeated Judge comparisons. Run
from the repository root with a fresh `report_dir` as above. Omit `--repetitions`
for one run per arm.

```sh
fixtures="$PWD/backend/tests/fixtures"
npm --silent run eval:offline -- paired \
  --reference "$fixtures/paired-reference.json" \
  --sha256 5018fb1f26be322e2fa8c2f991772b315af9b5f85da6222ccafc83c1ed93ce1c \
  --script "$fixtures/paired-script.json" \
  --script-sha256 dba06efa80636bd13e71839a93cbac0cf782d492f3d0bf868c6de4d6324ee6af \
  --repetitions 3 > "$report_dir/paired.json" 2> "$report_dir/paired.stderr"
```

For a new replay, freeze both input digests first. The runner rejects duplicate
JSON object keys at any depth in either input. The script binds to one Judge
reference digest and maps every verified case ID to steps in each arm. Supply one
reusable step or one step per planned repeat. Assessment steps use the same packet
digest in both arms. Steps can include simulated token usage, delay or failure.

The runner executes serially and alternates the first arm between repeats. The
ceilings are eight repeats, 64 attempted slots and 48,000 tokens each for mock
reservations and reported usage. Use `--max-attempts`, `--max-reserved-tokens` and
`--max-reported-tokens` to tighten each budget. `--deadline-ms` defaults to 10,000
and accepts up to 30,000. It covers the scheduled run and can cancel a pending
mock delay. Invalid plans are rejected before execution. A stop returns exit status
1 with completed, failed and unexecuted slots preserved. A scripted usage overrun
is retained as a failed slot. The runner has zero retries, uses only frozen scripts,
and blocks Python socket connection attempts during execution.

The report includes claim and rubric matches for each valid slot. Consistency
compares normalized assessments within an arm and is unknown until it has two
valid results. Disagreements compare pairs with two valid results. Ineligible
reference cases remain visible. If all cases are ineligible, supply empty arms.
The report completes with zero attempts and retains each case outcome.
`mock_usage_observations` counts attempts with at least one reported token value,
including zero. Missing usage stays unknown and the aggregate is a lower bound
from available fields. Latency measures local replay and scoring.
[Verification results](EVALUATION.md#phase-143--paired-offline-evaluation-verification)

### Failure-to-regression workflow

1. Select one recoverable failure. Record the observed outcome and the first
   stage that lost evidence or violated the expected behavior. Verify the input,
   selected history, corpus and original spans against available archive hashes.
   Keep only permitted material in a fresh private directory under `data/evaluation/`.
2. Freeze the case, legitimate controls, applicable rubric and acceptance gates
   before editing. Record the dataset and input digests. Treat inspected cases as
   development evidence and label previously scored cases as regression controls.
3. Use the existing [offline replay](#offline-evaluation-replay) with the same
   inputs and scope for both arms. For retrieval, compare ranked results, packed
   groups, provenance, guardrails and request budgets. For released answers, use
   the [review worksheet](EVALUATION.md#contextual-assessment-worksheet) on the
   captured packet. B2 records test setup, action and expected observable result.
   B3 records the expected status and fixed clarification code when applicable.
   Use mocks for response contracts and keep their results distinct from human
   review of recorded answers.
4. Preserve both reports, the candidate revision or patch, and failed gates.
   Record the adoption decision with the evidence. Report archived gaps as
   unavailable and keep raw rejected content out of the replay. A new live
   comparison requires separate approval.

[Phase 14.2 walkthrough](EVALUATION.md#phase-142--contextual-applicability-regression)

### Isolated LangGraph experiment

The normal backend suite runs the static import-boundary tests in
`tests/test_import_boundary.py`. They parse the serving package and reject
standard imports from the offline evaluation package or LangGraph. Synthetic
fixtures exercise the rejection without editing serving code.

For new macOS rehearsals, create a fresh Python 3.12 environment with the current
[backend development pins](../backend/requirements-dev.txt) and the
[checksum-pinned experiment packages](../backend/evaluation/requirements-langgraph.txt).
Keep the historical `data/evaluation/phase12-4-langgraph/.venv` and its reports
for reproducing the recorded Phase 12.4 results.

Run the setup from the repository root in one terminal. The new directory is
ignored by Git. Continue only after installation, dependency and serializer
checks succeed. The setup changes into `backend/` and keeps the two path
variables available for either rehearsal in the same terminal.

```sh
mkdir -p data/evaluation &&
rehearsal_dir=$(mktemp -d "$PWD/data/evaluation/langgraph-rehearsal.XXXXXXXX") &&
python3.12 -m venv "$rehearsal_dir/.venv" &&
rehearsal_python="$rehearsal_dir/.venv/bin/python" &&
"$rehearsal_python" -m pip install --no-deps --only-binary=:all: -r backend/requirements-dev.txt &&
"$rehearsal_python" -m pip install --no-deps --only-binary=:all: --require-hashes -r backend/evaluation/requirements-langgraph.txt &&
"$rehearsal_python" -m pip check &&
"$rehearsal_python" -B -c 'from importlib.util import find_spec; assert find_spec("orjson") is None, "orjson must be absent"' &&
cd backend &&
printf 'Rehearsal environment: %s\n' "$rehearsal_dir"
```

From `backend/` in the same terminal, use the fresh interpreter.

```sh
env -u GROQ_API_KEY -u LANGSMITH_API_KEY -u LANGCHAIN_API_KEY \
  HF_HUB_OFFLINE=1 LOCAL_LIVE_INFERENCE_ENABLED=false \
  LANGSMITH_TRACING=false LANGCHAIN_TRACING_V2=false \
  "$rehearsal_python" -B \
  -m evaluation.langgraph_experiment --repetitions 150
```

Use separate invocations with `--engine direct` and `--engine graph` for
peak process memory. [Experiment results](EVALUATION.md#phase-124--offline-langgraph-experiment)

### Offline LangSmith tracing rehearsal

The local Codex skill directory contains `langchain-agent-tracing`,
`langchain-agent-monitoring`, and `langchain-agent-experiments`. The rehearsal
used `langchain-agent-tracing`, the maintained successor to `langsmith-trace`.
These skills are developer procedures. Application code enforces the experiment's
data and export boundaries. [Upstream skill migration](https://github.com/langchain-ai/langsmith-skills#where-each-skill-went)

The rehearsal reads three non-secret destination settings from the ignored
`data/evaluation/phase12-4-langgraph/.env.langsmith` file. Reuse the existing
configuration. If the file is absent on another machine, create it with these
settings.

```dotenv
LANGSMITH_ENDPOINT=https://eu.api.smith.langchain.com
LANGSMITH_AGENT_ID=ai-security-rag-lab-experiment
LANGSMITH_AGENT_ENVIRONMENT=local
```

Use the fresh environment from the [isolated LangGraph setup](#isolated-langgraph-experiment).
From `backend/` in the same terminal, save the local capture in the new rehearsal
directory. The subshell refuses to overwrite an existing output file.

```sh
(
  set -C
  env -u GROQ_API_KEY -u LANGSMITH_API_KEY -u LANGCHAIN_API_KEY \
    HF_HUB_OFFLINE=1 LOCAL_LIVE_INFERENCE_ENABLED=false \
    LANGSMITH_TRACING=false LANGCHAIN_TRACING_V2=false \
    "$rehearsal_python" -B \
    -m evaluation.langsmith_experiment > "$rehearsal_dir/langsmith-rehearsal.json"
)
```

The command disables automatic tracing, blocks network connections and validates
the SDK payload through an in-memory transport using a dummy credential. The
destination settings verify serialization. Hosted delivery is separately
approved per experiment. [Hosted pilot record](EVALUATION.md#phase-124--hosted-langsmith-experiment)

From `backend/`, use the same interpreter to check the rehearsal and serving
boundary.

```sh
env -u GROQ_API_KEY -u LANGSMITH_API_KEY -u LANGCHAIN_API_KEY \
  HF_HUB_OFFLINE=1 LOCAL_LIVE_INFERENCE_ENABLED=false \
  LANGSMITH_TRACING=false LANGCHAIN_TRACING_V2=false \
  "$rehearsal_python" -B -m pytest --offline-ci -ra \
  evaluation/test_langsmith_experiment.py tests/test_import_boundary.py
```

When the private hosted pilot scripts are available, include
`../data/evaluation/phase12-4-langgraph/test_hosted_migration.py` in the same
invocation. It uses socket-denied fixtures for v2 rules pagination, project
routing, and the per-trace retention gate.

### Disposable PostgreSQL tests

Tests create and drop a uniquely named disposable database using the configured
administrator; they never truncate the `rag` corpus. Run from `backend/`:

```sh
.venv/bin/python - <<'PY'
import os
import pytest
from psycopg.conninfo import make_conninfo
from app.storage.database import connect

with connect(admin=True) as admin:
    info = admin.info
    os.environ['TEST_DATABASE_ADMIN_DSN'] = make_conninfo(
        host=info.host, port=info.port, dbname=info.dbname,
        user=info.user, password=info.password,
    )
raise SystemExit(pytest.main(['tests/test_storage.py', 'tests/test_postgres_retrieval.py', 'tests/test_api.py', '-ra']))
PY
```

Coverage includes import rollback/reuse, vector/provenance checks, scoped versus full
retrieval, API resource lifecycle and mock-provider failures. `TEST_DATABASE_ADMIN_DSN`
is for disposable tests. Without it, integration cases skip explicitly. For the
complete asset-backed suite, use the same wrapper with
`pytest.main(['-ra'])` and set `RUN_LOCAL_GENERATION_TESTS=1` plus
`RUN_LOCAL_EMBEDDING_TESTS=1` when the pinned assets are already present.
Do not print the DSN or passwords. SQL tests create/drop a fresh uniquely named
`test_storage_*` database and do not truncate the application corpus.

## Analytics dashboard

Start the backend with `npm run backend` for automatic **Live operations**
publication. After using the Advisor, open [Analytics](http://127.0.0.1:5173/analytics)
and select **Live operations**. If the view is already open, use **Refresh snapshots**
to read the latest file. The API reads three fixed, uncached files under ignored
`data/evaluation/analytics/`, with independent missing, invalid and available states
and a 256 KiB limit per file. Navigation to Analytics reloads the frontend and
clears the current in-memory conversation.

The companion checks for updates once a second and retains up to 512 recent
request IDs in memory. It pairs HTTP and worker events by generated ID, retains
the first event of each kind per request and leaves missing measurements explicit.
Events over 4 KiB or sent when the socket is full may be dropped. The capture
window shows receipt times for retained events. Each launch keeps the last saved
snapshot visible until it has events of its own. Only `local_operational.json` is
replaced. On a write failure the companion preserves the previous file and retries.
If the aggregate fails validation, it discards that capture and starts collecting
again. An abrupt shutdown can lose unpublished events.

### Manual snapshot publication

Use the existing publisher to import saved events or replay fixtures. Stop the
automatic collector first if importing into Live operations. From the repository
root, the command below accepts a JSON array with
`--traces` or one or more files of JSON event lines with `--trace-jsonl`. Select
only matching `development_request` and `development_inference` records for
one cohort. Captured terminal prefixes are outside the JSON. Inputs are limited
to 10,000 events and 16 MiB in total. The existing projection joins records and
derives percentiles. Publishing atomically replaces just the selected cohort.

```sh
cd backend
HF_HUB_OFFLINE=1 LOCAL_LIVE_INFERENCE_ENABLED=false .venv/bin/python -B \
  -m evaluation.analytics_snapshot --cohort local_operational --traces /local/path/trace-events.json
```

Use `local_operational` for captured local operation, `mock` for simulated
provider evaluation, and `archived_live` for an archived live Advisor evaluation.
These are operator-assigned cohort labels. Supply `--window START END` with
ISO 8601 offsets when the observed capture bounds are known. With an existing
Phase 11 replay, `--cohort mock --phase11-replay ../data/evaluation/phase11-closeout/final-replay.json`
uses the measured warm batch and its available resource measurements.
[Existing trace projection](EVALUATION.md#phase-121--offline-evaluation-foundations)

For browser verification, use the [synthetic browser smoke](#synthetic-browser-smoke).

### Performance Analyst

Open the Analyst panel from the analytics header. Choose a suggested question
or enter a supported equivalent. Each turn uses the displayed cohort revision.
Refresh when the snapshot has changed. Switching the cohort or refreshing
resets the tab-local Analyst chat. Normal startup serves the deterministic
baseline. The Chrome smoke uses a trusted mock to exercise AI prioritization,
measured comparisons and deterministic handling of missing usage.

Run the mock Analyst tests from `backend/`. When the pinned tokenizer is
already available, exercise the serialized SDK request budgets with it.

```sh
env -u GROQ_API_KEY HF_HUB_OFFLINE=1 LOCAL_LIVE_INFERENCE_ENABLED=false \
  RUN_LOCAL_GENERATION_TESTS=1 .venv/bin/python -B -m pytest -q tests/test_analyst.py
```

### Performance Analyst pilot

Rehearse the frozen pilot with the pinned tokenizer and socket denial. Run from
`backend/`. The default command verifies the immutable lock, replays the SDK
mock and writes separate rehearsal reports under ignored `data/evaluation/phase12-3-analyst/`.

```sh
env -u GROQ_API_KEY HF_HUB_OFFLINE=1 LOCAL_LIVE_INFERENCE_ENABLED=false \
  .venv/bin/python -B -m evaluation.analyst_pilot
```

Live execution requires separate approval of the exact lock SHA. The operator runner
accepts it via `--live-approved-lock`, validates the frozen inputs and rehearses exact
SDK serialization before loading the existing backend-only credential. Keep other
Groq traffic paused during the pilot and retain the established Groq Free and Global
ZDR settings. The runner writes a single private `live-v1/` ledger. An existing
ledger blocks reruns, including after a partial run or a stop.
[Frozen holdout, budgets and gates](EVALUATION.md#phase-123--performance-analyst-pilot-preparation)

The frozen-v1 live ledger is closed. Use the default command above for offline
rehearsal. [Live results](EVALUATION.md#frozen-v1-live-analyst-pilot)

## Configuration and troubleshooting

Backend process environment overrides `.env`, including empty values. Loading does not
mutate the environment or interpolate file variables. `SecretStr` excludes the Groq key
from repr/serialization, and provider construction requires explicit valid credentials
rather than inheriting SDK environment fallback. Offline startup permits an absent key;
enabled inference rejects absent/malformed configuration. No configuration syntax check
proves authentication. `VITE_APP_TITLE` is optional browser-visible configuration only.

Correct missing assets, source/snapshot identity, database credentials or local environment
before restarting the backend. Dependency failure is sticky; requests never auto-download,
reconnect, reload or repair resources. Restart explicitly to change settings or corpus.
An initialized retriever pins its corpus even if a different import becomes active.
Use one worker; reload/multiple workers duplicate initialization and complicate measurement.

Observe only fixed error codes and the allowlisted diagnostics above. A source authorization
failure is not insufficient evidence; a provider 400/429 or invalid answer is not a successful
refusal. Valid insufficient-evidence status becomes an application-authored notice.
A 429 cooldown expires without sending a request; manual retries can encounter another
shared-quota rejection. A 503 busy response is local capacity, not provider quota.
Never print full environment files, container environments, credentials, DSNs or provider bodies
while troubleshooting. Historical missing rejected text cannot be recovered by enabling raw logs.

The dev frontend and Vite preview proxy the existing API routes locally. A deployed static
bundle needs separately reviewed same-origin API routing; no backend CORS expansion or public
proxy configuration is supplied. Inspect [API](API.md) and [SECURITY](SECURITY.md) for precise
HTTP/resource boundaries. All unresolved work is tracked only in [BACKLOG](../BACKLOG.md).
