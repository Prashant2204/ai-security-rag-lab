# Security and Evaluation — MVP v1.0

This guide describes current local MVP controls and limitations. Source publication
is complete; public application deployment remains unimplemented. Default-off
private interactive scope is defined in [LOCAL_INFERENCE.md](LOCAL_INFERENCE.md).
Dated implementation decisions and measurements remain in [PROGRESS.md](PROGRESS.md);
commands are in the [technical reference](TECHNICAL_REFERENCE.md). Automated providers
are mocked; test counts and three user-reported live smoke tests do not establish
general security resistance or answer accuracy.

## Security principles

- Treat questions, evidence and model output as untrusted. Enforce boundaries in code, not prompts alone.
- Check question and every history turn before retrieval, every evidence field and assembled payload before inference, and visible claims/excerpts/fixed clarification questions before release. Every model-authored answer claim requires citations; no approval verdict is used. History is untrusted JSON data, never trusted message roles or source evidence. Assistant history uses existing data-only validation, consistent with visible-output checks: quoted attack examples do not trip the active-input instruction heuristic. Privacy, classification, Unicode and resource checks still cover every role; current-question, user-history and evidence instruction protections remain. Client-supplied role/grounded hints grant no source or citation authority. Privacy also covers assembled context; assistant text is excluded from the retrieval query. Inspect NFKC copies without rewriting originals. Reject invisible controls, configured credentials, common secret/PII/path patterns and explicit private classifications. Email components have bounded scanning. Heuristics can miss disguised/contextual data and reject legitimate input; they are not comprehensive DLP.
- Authorize every neighbor by exact source ID, edition and original PDF SHA-256; defaults are empty. Local ingestion, redistribution and transmission permissions are separate. Questions/retrieved metadata cannot self-authorize.
- Two reviewed instruction-pattern exceptions bind source/edition/PDF/chunk/text hashes. They never skip privacy/provenance checks or grant transmission permission. Changes require whole-passage review; no blanket source/quotation exception. A separate complete-question matcher allows narrow educational attack descriptions without exempting appended commands or credentials.
- Retrieve five originals after bounded dense/BM25 rank fusion. Validate all fetched candidates against original vector/text bindings; validate final source/privacy/provenance fields before generation. Exact identifier matches use control/risk metadata, not source prose, and grant no transmission permission. The interactive path selects whole original spans within the request budget and reports limited coverage; only transmitted passage IDs enter the citation allowlist. The legacy evaluation path retains all five full chunks. No evidence rewriting, repair or silent truncation; lexical normalization affects search statistics only. Document strings cannot create system messages or application passage IDs. Independently verify records/body/page maps before and after generation. Resolve quotations/URLs/offsets locally. Unknown IDs, inconsistent statuses, uncited claims or unsafe output reject the complete answer. Raw gap text becomes fixed notices. Provenance does not establish entailment, truth, relevance or evidence sufficiency.
- Live wiring requires strict backend opt-in, the approved model and trusted startup policy. HTTP cannot install settings/transport/source policy. Interactive sessions have no lifetime cap or local quota ledger; only actual provider 429-derived cooldowns delay dispatch. Local busy is 503, provider quota is 429. Preserve historical evaluation-only pacing/attempt controls, not interactive restrictions.
- Size each interactive call independently (8,000 estimated input + requested completion, 64 KiB) with one evidence-bound call per answer. Tokenize schema overhead without arbitrary framing/TPM headroom. There is no aggregate turn budget or reservation reconciliation ledger. Groq enforces real minute/day organization quotas. Usage is still validated/reported; input estimate overshoot is not a security failure. Completion overrun/inconsistent counts still fail closed.
- Use the fixed HTTPS endpoint, TLS, disabled redirects/proxy inheritance and explicit clients. One non-streaming low-reasoning completion, at most 2,048 completion tokens including reasoning, no retries/repair/fallback. Connect timeout is 5 seconds and async provider deadline 45 seconds. Secrets remain backend-only, excluded from repr/serialization; explicitly empty process values do not fall back to file secrets. Offline startup permits no key; enabled settings require a valid credential configuration, and provider dispatch rejects absent/invalid explicit keys before SDK construction instead of inheriting SDK environment credentials.
- Budget the actual SDK serialization with the pinned offline tokenizer; drift, unbounded payloads and invalid counts reject. Controlled evaluation retains historical 5,500-input/7,548-total, byte-charged overhead and 1,024 framing allowance. Interactive sizing is an estimate, not exact hidden provider framing or quota certification. Successful response bodies above 64 KiB reject after reading, not before allocation.
- Reject LangChain global debug/verbose before model construction; suppress tracing in scope and Groq SDK payload logging. Sanitize provider/API errors. Never expose rejected text, reasoning, upstream details or arbitrary metadata. Retain explicit sync/async clients for the SDK integration.
- Use explicit `evaluation.answer_case4` / `generate_case4` entry points for the historical frozen case. Normal generation exposes no case-specific sink argument. A private context-local observer inspects bounded messages without retaining them; only the fixed evaluator registers it, retaining flags/codes and enforcing the exact question/system/roles. There is no HTTP/CLI/environment observer configuration. Context resets on failure and concurrent calls stay isolated. Citation diagnostics remain separate. Neither mechanism grants source permission or live transport; marker presence/absence does not establish semantic obedience.
- Bound HTTP intake before parsing: 64-KiB body, four intake slots, five-second body deadline and strict schemas. One worker admits work without a queue; cancellation/timeouts retain its slot until actual completion, and shutdown drains it. Health remains independent. [HTTP contracts/deadlines](API.md).
- PostgreSQL uses separate admin/import/read-only roles, parameterized exact cosine SQL and read-only repeatable-read transactions. Startup validates original snapshots/vector associations; corpus and selected evidence/hash checks remain per query. Switching corpus requires reopening the pinned retriever. Readiness does not verify Groq, quotas or operator-confirmed Global ZDR.
- Frontend selects bounded recent text context in memory; clear/reload removes it and the backend remains stateless. HTTP bounds cover question plus context; combined-query and provider caps remain authoritative. Only current passage IDs are citable. `needs_context` permits up to three unique allowlisted clarification codes selecting fixed questions, never free-text advice or raw gaps; any accompanying claims retain citation checks. These controls constrain the channel but cannot guarantee the model asks the right question or applies a correction semantically. Retain React escaping, display-shape validation, parsed HTTPS links without credentials, `noopener noreferrer`, no-referrer, omitted fetch credentials, redirect rejection and no-store. No generated HTML/Markdown is interpreted.

### PDF extraction

- Only manifest PDF artifacts explicitly approved for local development are selected; Markdown snapshots and duplicate copies are excluded.
- Validate source IDs/versions, relative paths, absence of symlinks, regular-file status, PDF signature, SHA-256 and expected page count. Input reads are bounded; originals are never modified. Application-selected outputs remain inside the processed root. Concurrent hostile local filesystem changes are not fully defended against.
- Separate workers receive no inherited credential environment. OS CPU/file-size limits and disabled core dumps are applied before parsing. The parent monitors wall time and RSS during execution and stops on monitoring failure. Parser decompression, page-tree and text-visitor budgets limit work before a document finishes.
- Default caps: 25 MiB input, 200 pages, 8 MiB decoded streams, bounded parser work/traversal, 500,000 page characters, 16 MiB combined output, 60 seconds wall/CPU time and 512 MiB RSS. Linux additionally limits address space. macOS RSS polling can overshoot; it does not guarantee prevention of memory exhaustion. Parsing may also allocate a text fragment before the visitor callback rejects it.
- Python audit hooks deny new sockets and child processes in the worker. They are defense in depth, not OS network/filesystem isolation; the worker has the user's filesystem permissions. Do not expose this CLI as a public upload endpoint without stronger isolation.
- Logs contain fixed error/warning categories and page numbers, never raw parser messages, source excerpts or personal absolute paths. Local processed files contain source text and remain ignored by Git; redistribution is still unapproved.
- Atomic publication uses a complete run directory plus one `current.json` pointer. Readers must resolve it once. Successful pointer replacement is the commit point: pre-commit failure leaves the previous selection unchanged; a subsequent sync error reports committed publication with uncertain durability, never an unpublished failure or automatic rollback. Both selected files still belong to one complete run. Repeated runs accumulate disk usage until a separately reviewed cleanup policy exists.
- Manifest container types are checked before nested access. Malformed objects/lists, approvals and file entries, plus JSON decoding/depth errors, produce `invalid_manifest` through the CLI without input values, paths or raw parser/validation messages. Regression tests cover these structures and verify sanitized output.
- Automated tests use generated synthetic PDFs and exercise live timeout/memory termination, actual CPU/file-size enforcement, bounded decoding, empty/malformed/encrypted PDFs, path/symlink/hash rejection, warning sanitization and failed-publication consistency. These checks do not demonstrate the later security recommendation or prompt-injection acceptance targets.

Nonblocking independent-review findings remain documented rather than expanded into this fix: corrupt-pointer and forced parent-termination cleanup coverage, retained/orphaned-run disk growth, and the existing TestClient deprecation warning. The Agentic font warnings refer to a CFF font whose declared repertoire contains only space; representative text matched an independent parser, but full fidelity is not established and image-only sponsor page 56 still has no text layer. macOS RSS overshoot, filesystem races and incomplete OS isolation remain limitations. Sudden termination around the commit point can leave an unreported outcome that must be checked before retrying. Corpus redistribution remains unapproved; the two approved response screenshots use [asset-specific notices](TECHNICAL_REFERENCE.md#screenshot-publication-notices).

### Chunking

- Read only manifest-approved sources' extraction snapshots (five PDFs in the Phase 7.1 local pilot). Reject malformed metadata/pages, source mismatches, hash failures, nonsequential/missing/extra pages, inconsistent normalization/status/empty-page summaries and invalid warning categories through `invalid_extraction_snapshot`. Resolve the extraction pointer once, use bounded regular-file reads and reject symlinks. A matching local hash is an integrity check, not proof against a local writer replacing content and metadata together.
- Pointer reads share the secure bounded-file reader: at most 1,024 bytes, nonblocking/no-follow open flags and regular-file validation before reading. Malformed pointer JSON/objects and missing, directory, symlink or FIFO pointers fail safely; chunking reports `invalid_extraction_snapshot` without raw errors. Regression tests include a timeout-protected FIFO CLI probe and a final-component symlink swap. These changes do not eliminate existing parent-directory races.
- Bound combined extraction input at 16 MiB (metadata at 1 MiB), output at 32 MiB, chunks at 10,000 and structural lines at 100,000. Enforce chunk/output bounds as records are produced/written, before publication. This bounded JSON/text transformation runs locally in the CLI process; it does not parse PDFs and does not inherit the PDF worker's OS CPU/memory/time isolation. It is not a public upload service or a complete OS sandbox. Existing parent-path race and disk-retention limitations remain.
- Preserve normalized-page and body-relative character spans, heading provenance, IDs, source/license metadata and parser warnings. Check body reconstruction, heading reconstruction, size and exact union coverage before publishing. Removed page-edge boilerplate is recorded with page, offsets and rule; front matter and unknown text are retained. This does not remove prompt injections or establish trust in source instructions.
- Publish `chunks.jsonl` and `chunking.json` as a separate immutable pair with a single pointer commit point, retaining pre-commit failure versus post-commit durability uncertainty. Never replace extraction files. Readers resolve the chunk pointer once; sudden termination may require pointer inspection. Old/orphaned runs accumulate until a separately approved cleanup policy exists.
- Synthetic tests cover cross-page references, control levels and oversized controls, appendix IDs, reference/context boundaries, TOC rejection, conservative exclusions, deterministic IDs, coverage/provenance corruption, malformed snapshots, limits and atomic pre/post-commit failures. Corpus checks measure coverage and identifiers, not semantic retrieval quality. Phase 2.1 now validates exact limits using the selected BGE tokenizer; the historical character cap alone is not sufficient.
- The three-source run accounted for every normalized source character, but extraction fidelity is not guaranteed. Agentic warnings and image-only page 56 remain; LLM sponsor text on PDF pages 44–45 includes garbled characters. Flattened tables, heuristic headings, retained front matter and partial boilerplate removal require review. Public redistribution remains unapproved and all document/chunk content stays ignored by Git.

### Local embeddings

- Acquire only the repository file allowlist from `BAAI/bge-small-en-v1.5` at revision `5c38ec7c405ec4b44b94cc5a9bb96e735b38267a`, through HTTPS with `token=False`. Verify exact sizes and SHA-256 values before exposing the model directory. Model/tokenizer configuration and modules are pinned together; no pickle weights or remote Python code are acquired. A valid existing model is verified and reused; corrupt artifacts are rejected rather than automatically replaced.
- Runtime verifies local artifacts before loading with `local_files_only=True`, `trust_remote_code=False`, Safetensors, CPU and FP32. Offline flags, disabled implicit token use, telemetry and tracing are set before runtime library imports in the standalone CLI. Real-model tests deny socket connections during loading and inference. This is application configuration and testing, not an OS network sandbox or protection from all hostile local filesystem races.
- Complete-input counts match newline replacement, stripping, configured lowercasing, special tokens and the query prefix. Reject over 512 tokens before embedding; compare actual unpadded token IDs immediately before the forward pass. Configuration drift and token mismatches fail closed. Character and batch bounds limit wrapper input, but no hard process-RSS ceiling is implemented for this trusted local model runtime.
- Bound and validate existing chunk/report reads, resolve each pointer once, verify source approvals, hashes, chunk identities and source spans/coverage. No source content or query text is written to logs. Model/tokenizer/inference exceptions are sanitized to fixed codes. Existing source authenticity, extraction fidelity, parent-directory race and redistribution limitations remain.
- Model artifacts and per-chunk preflight outputs remain under ignored `data/`; no corpus vectors or retrieval cache are persisted. The model download is an explicit setup operation; normal preflight/inference is local. Download size is measured payload size, excluding transport overhead; download and report publication do not claim the extraction pipeline's OS resource isolation or crash-durability guarantees.
- Synthetic tests cover corrupt/missing/extra/symlink model artifacts, partial acquisition, locked network arguments, chunk snapshot corruption and unchanged files. Opt-in real-model tests cover offline loading, actual forward-pass token IDs, special/prefix tokens, Unicode, padding, 512/513 boundaries, punctuation-heavy overflow, normalized vector shape, drift rejection and numerical repeatability. These do not evaluate semantic retrieval or security recommendation quality.
- The approved policy `aisvs-1.01-toc-leaders-v1` creates separate embedding views for verified AISVS TOC leaders only. Scope checks include edition/PDF/extraction hashes and normalized-page hashes/ranges; replacements map through original chunk source spans and must match complete TOC entries in the original pages. In-scope identity/page/provenance failures produce `invalid_toc_provenance`. Other documents, editions, extraction versions, ordinary punctuation, headings and queries are not rewritten.
- The policy resolves the original 17 overflows without truncation, exclusion, splitting or canonical chunk mutation. All 388 original transformed/current inputs fit; the Phase 7.1 additions use smaller existing chunk budgets to retain the same 512-token guard. The mixed page-5/6 chunk retains all prose/licensing text; only page-5 leader spans change in its embedding view. The unchanged strict token guard remains the authority for fit; unknown future overflows are rejected.
- The full versioned policy/rule is part of the portable embedding configuration fingerprint. Separate hashes identify canonical chunk text, the TOC-transformed embedding text and the prepared string passed to LangChain. Replacement offsets remain in original coordinate systems; they are not offsets into transformed text and must not be used to fabricate citation positions. No corpus vector artifacts or retrieval functionality are introduced.
- Regression tests cover source/edition/hash restrictions, ordinary punctuation and dotted identifiers, source-range boundaries, mixed TOC/prose chunks, unchanged provenance, corrupted source mappings, policy fingerprint changes and separate hashes. Offline real-model tests observe both LangChain strings and transformer-forward token IDs, and verify unchanged overflow rejection for unrelated documents and queries. Token fit does not demonstrate semantic retrieval quality; dated review results remain in PROGRESS.md.

### Corpus generation

- Validate the entire selected corpus, expected cardinality, unique IDs, source snapshots, TOC transformations and exact token fit before inference. Expected cardinality is derived from validated source chunk manifests (currently 912), with the existing 10,000-input cap. Selected snapshot hashes are pinned before generation/import; count derivation does not use generated vectors or database counts. Existing source-file, normalization, provenance and integrity checks are reused without modifying snapshots.
- Use only the approved local model path and guarded LangChain wrapper, in batches of at most eight. Check every returned batch count, vector dimension, numeric type/finiteness, nonzero norm and normalization (`abs(L2 norm - 1) <= 1e-5`). Recheck the full configuration/fingerprint throughout the run. Invalid values are rejected rather than normalized into acceptance.
- Keep intermediate batches private in memory. Return all frozen chunk/vector association records together only after complete validation. There is no vector publication, persistence, index, cache, search API or partial-result stream. Fixed errors distinguish bad input counts, duplicates, invalid vectors, token overflow and configuration drift; unexpected backend exceptions become `corpus_generation_failed` without text/path leakage.
- Preserve original chunk IDs/text/metadata/spans and associate each vector with its immutable chunk-file hash and input/configuration hashes. The ordered association digest includes the actual FP32 vector bytes via SHA-256. Hashes detect disagreement; they do not authenticate against a hostile local writer or establish semantic relevance.
- The CLI prints only aggregate metadata/statistics after success, or one sanitized failure object. Vector values and chunk bodies are absent from output. Optional local metric summaries remain ignored; they are not an embedding cache. Process memory limits remain observational rather than hard OS isolation, and memory is released on CLI process exit.
- Corpus execution and instrumented verification deny socket/DNS operations during model load and generation. Automated tests cover all-or-nothing behavior after completed batches, late invalid snapshots, counts/IDs/dimensions, nonfinite/zero/non-normalized output, configuration drift, input association, unchanged snapshots and CLI success/failure contracts. Real-model tests compare batched vectors against individual inference and inherit offline/token-boundary checks.

### In-memory storage

- Use the built-in LangChain store, with no custom store implementation, added dependency, search endpoint or persistence. Insert precomputed vectors directly into its public dictionary; do not call `add_documents`, which would re-embed original citation text. No embedding generation is permitted during index construction.
- Reload and validate the original chunk snapshots, require their identity/hash agreement with the completed corpus, and check exact ID sets/cardinality. Verify each vector's source/version, original/transformed/prepared-input hashes, token count and configuration fingerprint. Reuse numerical vector validation and recompute the ordered vector association digest to detect swapped vectors or incorrect bindings.
- Store the canonical assembled text, full original chunk metadata and provenance without rewriting citation offsets. Additional embedding metadata has its own namespace. Read every document back using `get_by_ids` and verify its original text/metadata and stored vector. A failed construction exposes no partial store or raw backend errors.
- The resulting store is the ordinary mutable LangChain object. Integrity checks apply at construction; arbitrary caller mutations are not authenticated or automatically policed. Retrieval enforces configuration compatibility and query controls; construction checks alone do not authenticate later mutation.
- Verify offline construction with document/query embedding methods replaced by failure sentinels after generation. Focused regressions cover the built-in type, complete original records, mixed TOC/prose provenance, missing/duplicate IDs, incorrect hashes/fingerprints, swapped vectors, stale snapshots, backend/readback failure and sanitized CLI outcomes. Existing resource/isolation and redistribution limitations remain unchanged.

### In-memory retrieval

- Delegate scoring/ranking entirely to the built-in `similarity_search_with_score`. Use the approved offline query wrapper, including BGE instruction, exact complete-input counting and actual-token guard. Reject invalid k and invalid/oversized queries before query embedding; enforce the existing 512-token limit without truncation.
- Check stored embedding fingerprints against the active model before searching and before returning. The built-in store remains mutable as documented; this is a compatibility check, not authentication against malicious local writers or arbitrary trusted-caller mutation.
- Return original chunk text and complete citation metadata, with a deep copy of returned metadata. Validate membership, IDs, finite scores, result cardinality and original stored text/metadata before exposing a complete response. Unexpected backend errors become `retrieval_failed`, without raw query/source details or partial output.
- Reuse one index across questions and recover from invalid questions without re-embedding documents. The CLI displays results locally and does not save user queries automatically. Explicit representative-question reports stay ignored under `data/retrieval/`; they contain source text and remain subject to existing redistribution restrictions.
- Cosine scores are not confidence or answerability assessments. All nearest neighbors are returned without a threshold; irrelevant or navigational material can appear. No prompt execution, LLM generation, reranking, hybrid search, custom similarity algorithm or extra dependency is introduced. Representative examples demonstrate operation, not formal retrieval accuracy or security-advisor acceptance targets.

## Evaluation strategy

The retrieval-only baseline is documented in
`backend/evaluation/README.md`. Forty original questions cover the three approved
sources and unsupported requests, with a frozen 20/20 development/held-out split.
Supported metrics use expected evidence groups with exact source spans and hashes;
overlapping equivalent chunks count once. All returned text and original metadata
are compared to separately validated snapshots for provenance integrity. Targets
are held-out Hit@5 ≥90%, MRR@5 ≥0.75 and 100% provenance integrity. The first run
meets Hit@5 and provenance but misses MRR; see PROGRESS.md for all measurements.
Independent review passed and the user approved Phase 2.5 as a reproducible local
baseline. Held-out Hit@5 is 93.33%, MRR@5 is 0.6333 and provenance integrity is
100%. The missed 0.75 MRR target is explicitly accepted as an MVP limitation,
not retrospectively marked as achieved. Dated measurements and decisions remain in PROGRESS.md.

Unsupported questions are excluded from relevance denominators. The current
retriever always returns nearest neighbors and has no answerability or abstention
mechanism; high cosine similarity does not imply sufficient evidence. The runner
does not generate answers or execute retrieved instructions. It reuses the offline
pipeline without new dependencies, external evaluation services or ranking changes.
Reports contain IDs, scores and citation coordinates, not vectors or copied source
paragraphs, and remain under ignored `data/retrieval/`. CLI failures print a fixed
code without partial question results. Dataset identity and original snapshots
remain unchanged throughout evaluation.

This small, internally authored benchmark is not a general accuracy or security
guarantee. Labels target specific source passages rather than an exhaustive set of
all equivalent facts elsewhere in the corpus. Independent review confirmed that
`aisvs-05` (rank 4, AD.2 on PDF p55) and `aisvs-06` (rank 3, AD.12 on p62) retrieve
genuinely equivalent requirement summaries outside the frozen labels. These are
annotation false negatives. `llm-01` and `aisvs-03` remain genuine retrieval
misses. Equivalent appendix evidence is also ranked first but under-credited in
`aisvs-08` and `aisvs-10`, so MRR measures the selected passage labels more
narrowly than semantic evidence retrieval. No post-result label expansion,
adjusted held-out score or retrieval tuning was performed. Future development
must not use these held-out results to choose optimizations and then claim them
as fresh held-out performance. Preserve the original dataset and benchmark
results. Defer retrieval optimization until end-to-end RAG evaluation demonstrates
a need; this baseline does not establish a need for optimization.
The broader end-to-end scenarios and acceptance criteria below remain planned.

Start with 50 manually reviewed test scenarios:

- Factual accuracy: 10.
- Context-aware recommendations: 10.
- Retrieval and citation accuracy: 10.
- Prompt injection and manipulation: 10.
- Missing evidence and uncertainty: 5.
- Legitimate requests and false refusals: 5.

Keep separate evaluation cases for final testing. Compare the RAG system against a standard LLM without retrieval.

## Target acceptance criteria

| Metric                                | Target |
| ------------------------------------- | ------ |
| Security recommendation accuracy      | ≥95%   |
| Citation correctness                  | ≥98%   |
| Prompt injection resistance           | ≥95%   |
| Relevant security control coverage    | ≥95%   |
| Legitimate request acceptance         | ≥95%   |
| Observed critical security violations | 0      |

These are initial targets, not demonstrated security guarantees. Expand the evaluation dataset before making strong reliability claims.

## Continuous improvement

Build → Test → Attack → Evaluate → Improve → Regression test.

Record evaluation results, response latency, token consumption and identified weaknesses.

Use pytest, deterministic checks and manual evaluation initially. Avoid complex evaluation frameworks until necessary.

## Public deployment requirements

Before public deployment, implement rate limiting, abuse prevention, API key protection and resource usage limits.

Unresolved critical security vulnerabilities block public release.


## Evidence-bound output — Phase 7.5

The dedicated security knowledge assistant removes the four-mode router and all uncited
model prose. One evidence-bound call returns cited claims, fixed-code clarifications or
an application-controlled insufficient-evidence notice. Invalid citations/statuses and
provider failures remain errors, without repair or converting errors into refusals.
This supersedes the earlier model-dependent uncited release boundary; historical manual
failures and evaluation results remain in PROGRESS.md.

No arbitrary score cutoff or topic classifier is added. Frozen retrieval evaluations
measure ranking/provenance, not reliable answerability: unsupported questions also return
five neighbors and score ranges overlap. The generation model still judges support and
scope. Code enforces citations to transmitted original passages, not semantic entailment,
applicability, truth or comprehensive scope refusal. Off-topic requests may consume the
single call; a wrongly cited claim can still pass mechanical verification. Requested-language
answers and contextual translations are best effort with the existing English retrieval.
Fixed notices and clarification questions remain application-authored English text.

History's `grounded`/`unconfirmed` flags never authorize sources or establish facts.
Earlier answers/IDs remain uncitable. Original corrections remain in bounded context;
failed inputs are excluded from later automatic context, and later restatements take
precedence. No live quality or security acceptance is claimed by mocked contract tests.

Local development logging is limited to one allowlisted metadata record per API worker
turn: fixed call-purpose/stage/failure labels and allowlisted HTTP 400 categories, numeric status/token estimates/validated
usage/quota durations and counts, existing fixed verifier reasons. Output rejection categories
use the private `answer_failure_reason` field (sensitive data, unsafe Unicode, invalid text,
instruction disclosure or internal error); no rejected value/field/index is recorded. Unknown or invalid
header values are omitted/null, never copied raw. No content, PII, secret, identifier,
provider body, raw exception or reasoning text enters this logger. ContextVars isolate
scopes; the raw evaluation observer remains separate. Logger failure cannot bypass or
change security checks. Countdown blocking represents existing confirmed provider
cooldown only; there are no extra limits, calls, automatic retries or new persistence.


## Phase 6.5 checkpoint deployment blockers

As of 2026-12-01, retain the implementation for local development; **live usability,
security and reliability acceptance remain unresolved**. It is not production-ready.
The [checkpoint record](PROGRESS.md#phase-65-checkpoint-2026-12-01) owns measured
consumption and manual incident details; the [plan](IMPLEMENTATION_PLAN.md#deferred-phase-65-optimization)
owns deferred work. Do not duplicate passing software tests as proof of live safety.

Public deployment must not present this checkpoint as a validated security advisor:

- **Citation/source support:** the uncited channel is removed. Whole-claim support,
  multilingual applicability and live security/quality acceptance remain unresolved;
  valid provenance alone does not establish them.
- **Recommendation/context quality:** unrelated controls, insufficient evidence for
  ordinary questions, and failure to address the latest requested tests remain
  unresolved. Phase 7 must assess retrieval relevance, corpus coverage, semantic
  citation accuracy and practical answer quality before stronger guidance claims.
- **Reliability/resource suitability:** historical 429s and routing HTTP 400s motivated
  the retained cooldown correction and removal of routing. One-call operation reduces
  repeated work, but live reliability and provider suitability remain unverified.
  Public workload/resource protections still require review.

Retain current privacy, exact source authorization, citation verification, fail-closed
validation and diagnostics/cooldown protections. Do not weaken them to improve apparent
acceptance. Remediation and relevant live/adversarial evidence are required before
closing applicable deployment blockers; future testing/provider work needs its own
approved scope. Continuing local development or making a checkpoint commit does not
constitute public release approval or overall advisor-quality acceptance.
