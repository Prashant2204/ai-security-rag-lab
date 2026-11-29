# Security and Evaluation — MVP v1.0

Current status: Phases 0–5 are accepted for the local MVP. Final verification on
2026-11-29 passed 723 backend tests (no skips), 37 frontend tests and TypeScript/build
checks; provider responses in automated tests were mocked. Three live smoke tests
were user-reported. These are not security-resistance or answer-accuracy guarantees.

Current private interactive policy, exact source scope and 65-second/20-attempt
admission are defined in [LOCAL_INFERENCE.md](LOCAL_INFERENCE.md). Inference defaults
off; readiness checks neither provider quota nor operator-confirmed ZDR. The controls
below retain their dated implementation history. In particular, Phase 3.1's mock-only
code gate was extended by Phase 5, and Phase 3.3's model-copied-quotation approach was
superseded by request-local passage-ID resolution. [System design](SYSTEM_DESIGN.md#question-answering-pipeline)
describes the verifier; [PROGRESS.md](PROGRESS.md) preserves approvals, semantic
qualifications and deferred Phase 7 work. Public redistribution/hosting remains
separately gated; private interactive approval does not grant either.

## Security principles

Milestone 4.2 preserves the existing privacy/transmission/citation/output boundaries
when RAG uses `PostgresRetriever`. The read-only database role, parameterized exact
cosine query and repeatable-read transactions add corpus consistency checks, with
selected evidence/vector hashes compared to independently validated original
snapshots. No source permissions, document exceptions, model settings, retries,
thresholds or live-inference gates were broadened. Database-backed RAG tests use
synthetic sources and mocked HTTP; the frozen 40-question comparison evaluates
retrieval only. Full corpus/model validation runs on opening the retriever, and
later activation requires explicit reopening to switch corpora. This local,
sequential connection lifecycle is not a public serving/concurrency implementation.
See PROGRESS.md for the measured parity and unchanged accepted Phase 7 limitations.

- Enforce security boundaries through application code, not prompts alone.
- Treat user input, retrieved documents and model responses as untrusted.
- Prevent prompt injection from overriding application security policies.
- Prevent unauthorized transmission of sensitive information.
- Validate requests and prevent unauthorized sensitive-data transmission before calling Groq.
- Keep conversation display in frontend memory only. Current backend questions are stateless; conversational context remains planned.
- Protect API keys and credentials.
- Restrict filesystem access and unnecessary network access.
- Separate document ingestion from question answering.
- Validate inputs, outputs and citations.

Historical Phase 3.1 provider boundaries (independently reviewed and approved):

- Live inference is unavailable: `generate_structured` rejects calls without an explicit HTTPX mock transport. No environment flag enables transmission. Tests use synthetic keys/messages and deny network connections; injection of test transports is a trusted-code seam, not an OS sandbox.
- Backend-only configuration uses a non-serialized/non-repr secret field and fixed sanitized errors. Process values take precedence, including empty values; configuration loading does not alter HF offline settings. The fixed endpoint, disabled redirects and explicit clients prevent inherited proxy/base-URL settings from routing requests elsewhere. A request hook rejects unexpected endpoints.
- LangChain global debug or verbose mode causes a fixed-code rejection before client/model/chain construction, without changing the globals. Model verbosity is explicitly false. LangSmith tracing is disabled in the call context; Groq SDK request/debug logging is disabled even when DEBUG logging is inherited. Console-output regression tests cover rejection, success and provider-error paths. Raw responses, provider exception details, reasoning and incomplete/unparsed answers are not returned.
- Each invocation requests one non-streaming completion, low reasoning effort and at most 2,048 completion tokens including reasoning, with no retries or fallback. A 5-second connect timeout and 45-second async deadline bound waiting. Phase 3.5 replaces the original all-bytes estimate: pinned local GPT-OSS content counts + byte-charged schema/remaining JSON + 1,024 framing reserve, capped at 5,500 input tokens and 7,548 total including completion. The 64 KiB request bound, no truncation and unchanged BGE tokenizer remain. Hidden provider framing and shared quota prevent an exact server-token/admission guarantee. Successful response bodies above 64 KiB are rejected after reading, without claiming a hard allocation limit.
- Native strict structured output and local Pydantic validation cover shape only. Later approved steps below add citation matching and preparation checks; semantic claim support/evidence sufficiency and request scheduling remain unimplemented. Provider refusals and malformed/incomplete responses fail safely; there is no evaluated security-advisor capability.
- External transmission approval, source licensing review and Groq ZDR configuration remain prerequisites to live testing. Begin later live evaluation with five questions, then review before the broader benchmark. Preserve the original Phase 2 dataset/results and accepted limitations.
- Avoid logging sensitive information.
- Communicate insufficient evidence instead of fabricating answers.

Historical Phase 3.2 preparation boundaries (independently reviewed and approved):

- Reuse the existing top-five retrieval path without filtering, thresholds, reranking or text rewriting. A fixed ChatPromptTemplate formats one system message and one JSON human message. User/evidence strings are untrusted data; braces, delimiters and role-shaped JSON are not re-interpolated or promoted to system roles. Only question/labels/original chunk text leave preparation; all citation metadata and scores remain in a separate deep-copied local map.
- Trusted application policy must explicitly authorize every exact source ID, edition and original PDF SHA-256 for Groq. The default frozenset is empty and all real-source transmission stays unapproved. No question, retrieved approval flag, local-development permission or redistribution permission grants transmission authority. Tests use synthetic policies only; malformed policy or one unauthorized neighbor blocks the entire request.
- Scan the question before local retrieval, every retrieved chunk and the assembled outgoing data for common credential patterns (including quoted JSON keys), the configured provider key, emails, German IBANs, personal paths, explicit private-data classification markings, invisible characters and explicit injection/role-override patterns. Email candidate components have fixed bounds to prevent unbounded suffix backtracking; regression tests cover adversarial inputs through 65,536 characters with a child-process deadline. Use NFKC only for inspection; do not alter originals, silently redact or drop evidence. Errors contain fixed codes and no sensitive values. Blocked composition tests assert zero provider invocations and HTTP requests; normal generation remains mock-only.
- These are small heuristics, not complete DLP or injection resistance. They can miss unknown secrets, disguised instructions and contextual private information, and reject benign placeholders, public contacts and legitimate educational attacks. Prompt wording/JSON serialization cannot enforce model obedience. Source checks inherit the accepted local snapshot/mutable-store trust boundaries. Independent source/licensing review, external transmission approval and ZDR remain required before live testing.

Historical Phase 3.3 RAG verification boundaries (independently reviewed and approved):

- Run existing preparation before provider invocation. Compare all five copied evidence records to independently loaded original chunk/page references before generation and again during response verification. Source spans must be ordered, in bounds, length-consistent and reproduce original body/page text; only synthetic joining newlines may lack page positions. Duplicate IDs, stale metadata, corrupt mappings and invalid page numbers fail safely.
- Reuse the approved structured generation schema. Require cited, nonempty model claims and status/gap consistency. Each supporting excerpt must occur exactly once in the cited original body and match text actually supplied to the model. Invalid labels, fabricated/blank/ambiguous excerpts, heading-only matches and uncited claims reject the entire answer without partial output or repair calls. Derive URLs, titles, editions, PDF pages/labels and character spans from trusted local references, never model-supplied coordinates or URLs.
- Publish fixed partial/insufficient-evidence notices instead of raw model gap strings, which could otherwise carry uncited assertions. The detailed model gap descriptions are currently suppressed. Exact excerpt/source matching does not prove factual correctness, semantic support, relevance, coverage or model obedience; a cited claim can still be false. Similarity values remain retrieval diagnostics, not confidence.
- The CLI uses five authored synthetic pages, the existing offline BGE wrapper and built-in store, and actual ChatGroq parsing over HTTPX MockTransport. No live transport, real-source policy, credentials, corpus upload, endpoint or history is added. Optional synthetic response fixtures are bounded/schema-validated and still undergo verification. Caller-supplied reference dictionaries and operator policy are trusted local inputs, not a defense against arbitrary hostile Python or local file replacement.
- Semantic answer evaluation, rate scheduling and live testing remain deferred. Resolve source licensing, external approval and ZDR before the later five-question live evaluation.

Historical Phase 3.4 security hardening (independently reviewed and approved for mocked-only use):

- Reuse privacy/Unicode checks on individual model-authored claims, cited excerpts and combined visible output with explicit provider settings. Match the actual configured key and existing sensitive patterns; reject flagged output and normalized contiguous full-system-template echoes with one fixed code and no partial answer. Instructions quoted in answer text are not executable and are not rejected solely by the instruction-phrase detector. Encoded/split secrets and partial/paraphrased prompt disclosure remain heuristic/model-level limitations; the system template is public source code and contains no credentials.
- Preserve full question/chunk/payload privacy validation. Apply instruction-phrase checks to each input field, with only full-match educational question forms about the fixed literal ignore-previous-instructions phrase exempted. Arbitrary quoted text, appended instructions, sensitive values and authorization flags receive no such exemption. Phase 3.5 adds only the two separately pinned reviewed-passage exceptions described below; other document instruction matches still block. This avoids specific false positives without claiming general intent classification. Original text, fixed roles and source authorization are unchanged.
- Strengthen fixed prompt guidance for unsupported questions, unseen application facts, conflicting sources and attack-vs-control distinctions. No application semantic judge or similarity threshold is added. Mocked unsupported/conflict cases prove only valid abstention/partial-response handling, not that a generation model will choose those responses. A deliberate false-claim/real-excerpt regression documents the absence of semantic support validation.
- Deterministic regression coverage exercises pre-provider direct/document attack blocks, output disclosure failures, existing source/citation boundaries, read-only security questions and one-call/no-retry handling of provider failures and malformed replies. Network is denied and all generation replies are mocked; no attack-resistance, factual-accuracy or false-refusal rate is measured. Hidden/paraphrased instructions can remain data that a future model may obey; application permissions, provider configuration and source policy are never controlled by model output.
- [Phase 3.5 preparation](PHASE_3_5_EVALUATION_PLAN.md) defines the five-case manual evaluation and unresolved request-budget/account/licensing requirements. Live implementation and evaluation remain unauthorized. Existing licensing, transmission approval and ZDR prerequisites, followed by a five-question initial live evaluation, still apply.

Phase 1.2 local extraction boundaries:

- Only manifest PDF artifacts explicitly approved for local development are selected; Markdown snapshots and duplicate copies are excluded.
- Validate source IDs/versions, relative paths, absence of symlinks, regular-file status, PDF signature, SHA-256 and expected page count. Input reads are bounded; originals are never modified. Application-selected outputs remain inside the processed root. Concurrent hostile local filesystem changes are not fully defended against.
- Separate workers receive no inherited credential environment. OS CPU/file-size limits and disabled core dumps are applied before parsing. The parent monitors wall time and RSS during execution and stops on monitoring failure. Parser decompression, page-tree and text-visitor budgets limit work before a document finishes.
- Default caps: 25 MiB input, 200 pages, 8 MiB decoded streams, bounded parser work/traversal, 500,000 page characters, 16 MiB combined output, 60 seconds wall/CPU time and 512 MiB RSS. Linux additionally limits address space. macOS RSS polling can overshoot; it does not guarantee prevention of memory exhaustion. Parsing may also allocate a text fragment before the visitor callback rejects it.
- Python audit hooks deny new sockets and child processes in the worker. They are defense in depth, not OS network/filesystem isolation; the worker has the user's filesystem permissions. Do not expose this CLI as a public upload endpoint without stronger isolation.
- Logs contain fixed error/warning categories and page numbers, never raw parser messages, source excerpts or personal absolute paths. Local processed files contain source text and remain ignored by Git; redistribution is still unapproved.
- Atomic publication uses a complete run directory plus one `current.json` pointer. Readers must resolve it once. Successful pointer replacement is the commit point: pre-commit failure leaves the previous selection unchanged; a subsequent sync error reports committed publication with uncertain durability, never an unpublished failure or automatic rollback. Both selected files still belong to one complete run. Repeated runs accumulate disk usage until a separately reviewed cleanup policy exists.
- Manifest container types are checked before nested access. Malformed objects/lists, approvals and file entries, plus JSON decoding/depth errors, produce `invalid_manifest` through the CLI without input values, paths or raw parser/validation messages. Regression tests cover these structures and verify sanitized output.
- Automated tests use generated synthetic PDFs and exercise live timeout/memory termination, actual CPU/file-size enforcement, bounded decoding, empty/malformed/encrypted PDFs, path/symlink/hash rejection, warning sanitization and failed-publication consistency. These checks do not demonstrate the later security recommendation or prompt-injection acceptance targets.

Nonblocking independent-review findings remain documented rather than expanded into this fix: corrupt-pointer and forced parent-termination cleanup coverage, retained/orphaned-run disk growth, and the existing TestClient deprecation warning. The Agentic font warnings refer to a CFF font whose declared repertoire contains only space; representative text matched an independent parser, but full fidelity is not established and image-only sponsor page 56 still has no text layer. macOS RSS overshoot, filesystem races and incomplete OS isolation remain limitations. Sudden termination around the commit point can leave an unreported outcome that must be checked before retrying. Public source/derived-content redistribution is still unapproved.

Phase 1.3 local chunking boundaries (independently re-reviewed and approved for local development):

- Read only the three approved sources' extraction snapshots. Reject malformed metadata/pages, source mismatches, hash failures, nonsequential/missing/extra pages, inconsistent normalization/status/empty-page summaries and invalid warning categories through `invalid_extraction_snapshot`. Resolve the extraction pointer once, use bounded regular-file reads and reject symlinks. A matching local hash is an integrity check, not proof against a local writer replacing content and metadata together.
- Pointer reads share the secure bounded-file reader: at most 1,024 bytes, nonblocking/no-follow open flags and regular-file validation before reading. Malformed pointer JSON/objects and missing, directory, symlink or FIFO pointers fail safely; chunking reports `invalid_extraction_snapshot` without raw errors. Regression tests include a timeout-protected FIFO CLI probe and a final-component symlink swap. These changes do not eliminate existing parent-directory races.
- Bound combined extraction input at 16 MiB (metadata at 1 MiB), output at 32 MiB, chunks at 10,000 and structural lines at 100,000. Enforce chunk/output bounds as records are produced/written, before publication. This bounded JSON/text transformation runs locally in the CLI process; it does not parse PDFs and does not inherit the PDF worker's OS CPU/memory/time isolation. It is not a public upload service or a complete OS sandbox. Existing parent-path race and disk-retention limitations remain.
- Preserve normalized-page and body-relative character spans, heading provenance, IDs, source/license metadata and parser warnings. Check body reconstruction, heading reconstruction, size and exact union coverage before publishing. Removed page-edge boilerplate is recorded with page, offsets and rule; front matter and unknown text are retained. This does not remove prompt injections or establish trust in source instructions.
- Publish `chunks.jsonl` and `chunking.json` as a separate immutable pair with a single pointer commit point, retaining pre-commit failure versus post-commit durability uncertainty. Never replace extraction files. Readers resolve the chunk pointer once; sudden termination may require pointer inspection. Old/orphaned runs accumulate until a separately approved cleanup policy exists.
- Synthetic tests cover cross-page references, control levels and oversized controls, appendix IDs, reference/context boundaries, TOC rejection, conservative exclusions, deterministic IDs, coverage/provenance corruption, malformed snapshots, limits and atomic pre/post-commit failures. Corpus checks measure coverage and identifiers, not semantic retrieval quality. Phase 2.1 now validates exact limits using the selected BGE tokenizer; the historical character cap alone is not sufficient.
- The three-source run accounted for every normalized source character, but extraction fidelity is not guaranteed. Agentic warnings and image-only page 56 remain; LLM sponsor text on PDF pages 44–45 includes garbled characters. Flattened tables, heuristic headings, retained front matter and partial boilerplate removal require review. Public redistribution remains unapproved and all document/chunk content stays ignored by Git.

Historical Phase 2.1 local embedding boundaries:

- Acquire only the repository file allowlist from `BAAI/bge-small-en-v1.5` at revision `5c38ec7c405ec4b44b94cc5a9bb96e735b38267a`, through HTTPS with `token=False`. Verify exact sizes and SHA-256 values before exposing the model directory. Model/tokenizer configuration and modules are pinned together; no pickle weights or remote Python code are acquired. A valid existing model is verified and reused; corrupt artifacts are rejected rather than automatically replaced.
- Runtime verifies local artifacts before loading with `local_files_only=True`, `trust_remote_code=False`, Safetensors, CPU and FP32. Offline flags, disabled implicit token use, telemetry and tracing are set before runtime library imports in the standalone CLI. Real-model tests deny socket connections during loading and inference. This is application configuration and testing, not an OS network sandbox or protection from all hostile local filesystem races.
- Complete-input counts match newline replacement, stripping, configured lowercasing, special tokens and the query prefix. Reject over 512 tokens before embedding; compare actual unpadded token IDs immediately before the forward pass. Configuration drift and token mismatches fail closed. Character and batch bounds limit wrapper input, but no hard process-RSS ceiling is implemented for this trusted local model runtime.
- Bound and validate existing chunk/report reads, resolve each pointer once, verify source approvals, hashes, chunk identities and source spans/coverage. No source content or query text is written to logs. Model/tokenizer/inference exceptions are sanitized to fixed codes. Existing source authenticity, extraction fidelity, parent-directory race and redistribution limitations remain.
- Model artifacts and per-chunk preflight outputs remain under ignored `data/`; no corpus vectors or retrieval cache are persisted. The model download is an explicit setup operation; normal preflight/inference is local. Download size is measured payload size, excluding transport overhead; download and report publication do not claim the extraction pipeline's OS resource isolation or crash-durability guarantees.
- Synthetic tests cover corrupt/missing/extra/symlink model artifacts, partial acquisition, locked network arguments, chunk snapshot corruption and unchanged files. Opt-in real-model tests cover offline loading, actual forward-pass token IDs, special/prefix tokens, Unicode, padding, 512/513 boundaries, punctuation-heavy overflow, normalized vector shape, drift rejection and numerical repeatability. These do not evaluate semantic retrieval or security recommendation quality.
- The approved policy `aisvs-1.01-toc-leaders-v1` creates separate embedding views for verified AISVS TOC leaders only. Scope checks include edition/PDF/extraction hashes and normalized-page hashes/ranges; replacements map through original chunk source spans and must match complete TOC entries in the original pages. In-scope identity/page/provenance failures produce `invalid_toc_provenance`. Other documents, editions, extraction versions, ordinary punctuation, headings and queries are not rewritten.
- The policy resolves the original 17 overflows without truncation, exclusion, splitting or canonical chunk mutation. All 388 transformed/current inputs fit. The mixed page-5/6 chunk retains all prose/licensing text; only page-5 leader spans change in its embedding view. The unchanged strict token guard remains the authority for fit; unknown future overflows are rejected.
- The full versioned policy/rule is part of the portable embedding configuration fingerprint. Separate hashes identify canonical chunk text, the TOC-transformed embedding text and the prepared string passed to LangChain. Replacement offsets remain in original coordinate systems; they are not offsets into transformed text and must not be used to fabricate citation positions. No corpus vector artifacts or retrieval functionality are introduced.
- Regression tests cover source/edition/hash restrictions, ordinary punctuation and dotted identifiers, source-range boundaries, mixed TOC/prose chunks, unchanged provenance, corrupted source mappings, policy fingerprint changes and separate hashes. Offline real-model tests observe both LangChain strings and transformer-forward token IDs, and verify unchanged overflow rejection for unrelated documents and queries. Phase 2.1 passed independent review and is approved for local development; token fit does not demonstrate semantic retrieval quality.

Phase 2.2 corpus generation boundaries:

- Validate the entire selected corpus, expected cardinality, unique IDs, source snapshots, TOC transformations and exact token fit before inference. Current expected cardinality is 388, with a bounded configuration cap. Existing source-file, normalization, provenance and integrity checks are reused without modifying snapshots.
- Use only the approved local model path and guarded LangChain wrapper, in batches of at most eight. Check every returned batch count, vector dimension, numeric type/finiteness, nonzero norm and normalization (`abs(L2 norm - 1) <= 1e-5`). Recheck the full configuration/fingerprint throughout the run. Invalid values are rejected rather than normalized into acceptance.
- Keep intermediate batches private in memory. Return all frozen chunk/vector association records together only after complete validation. There is no vector publication, persistence, index, cache, search API or partial-result stream. Fixed errors distinguish bad input counts, duplicates, invalid vectors, token overflow and configuration drift; unexpected backend exceptions become `corpus_generation_failed` without text/path leakage.
- Preserve original chunk IDs/text/metadata/spans and associate each vector with its immutable chunk-file hash and input/configuration hashes. The ordered association digest includes the actual FP32 vector bytes via SHA-256. Hashes detect disagreement; they do not authenticate against a hostile local writer or establish semantic relevance.
- The CLI prints only aggregate metadata/statistics after success, or one sanitized failure object. Vector values and chunk bodies are absent from output. Optional local metric summaries remain ignored; they are not an embedding cache. Process memory limits remain observational rather than hard OS isolation, and memory is released on CLI process exit.
- Corpus execution and instrumented verification deny socket/DNS operations during model load and generation. Automated tests cover all-or-nothing behavior after completed batches, late invalid snapshots, counts/IDs/dimensions, nonfinite/zero/non-normalized output, configuration drift, input association, unchanged snapshots and CLI success/failure contracts. Real-model tests compare batched vectors against individual inference and inherit offline/token-boundary checks.

Historical Phase 2.3 in-memory storage boundaries:

- Use the built-in LangChain store, with no custom store implementation, added dependency, search endpoint or persistence. Insert precomputed vectors directly into its public dictionary; do not call `add_documents`, which would re-embed original citation text. No embedding generation is permitted during index construction.
- Reload and validate the original chunk snapshots, require their identity/hash agreement with the completed corpus, and check exact ID sets/cardinality. Verify each vector's source/version, original/transformed/prepared-input hashes, token count and configuration fingerprint. Reuse numerical vector validation and recompute the ordered vector association digest to detect swapped vectors or incorrect bindings.
- Store the canonical assembled text, full original chunk metadata and provenance without rewriting citation offsets. Additional embedding metadata has its own namespace. Read every document back using `get_by_ids` and verify its original text/metadata and stored vector. A failed construction exposes no partial store or raw backend errors.
- The resulting store is the ordinary mutable LangChain object. Integrity checks apply at construction; arbitrary caller mutations are not authenticated or automatically policed. Future semantic retrieval must enforce configuration compatibility and appropriate input controls when authorized. No semantic queries or retrieval-quality claims are part of this milestone.
- Verify offline construction with document/query embedding methods replaced by failure sentinels after generation. Focused regressions cover the built-in type, complete original records, mixed TOC/prose provenance, missing/duplicate IDs, incorrect hashes/fingerprints, swapped vectors, stale snapshots, backend/readback failure and sanitized CLI outcomes. Existing resource/isolation and redistribution limitations remain unchanged.

Historical Phase 2.4 semantic retrieval boundaries:

- Delegate scoring/ranking entirely to the built-in `similarity_search_with_score`. Use the approved offline query wrapper, including BGE instruction, exact complete-input counting and actual-token guard. Reject invalid k and invalid/oversized queries before query embedding; enforce the existing 512-token limit without truncation.
- Check stored embedding fingerprints against the active model before searching and before returning. The built-in store remains mutable as documented; this is a compatibility check, not authentication against malicious local writers or arbitrary trusted-caller mutation.
- Return original chunk text and complete citation metadata, with a deep copy of returned metadata. Validate membership, IDs, finite scores, result cardinality and original stored text/metadata before exposing a complete response. Unexpected backend errors become `retrieval_failed`, without raw query/source details or partial output.
- Reuse one index across questions and recover from invalid questions without re-embedding documents. The CLI displays results locally and does not save user queries automatically. Explicit representative-question reports stay ignored under `data/retrieval/`; they contain source text and remain subject to existing redistribution restrictions.
- Cosine scores are not confidence or answerability assessments. All nearest neighbors are returned without a threshold; irrelevant or navigational material can appear. No prompt execution, LLM generation, reranking, hybrid search, custom similarity algorithm or extra dependency is introduced. Representative examples demonstrate operation, not formal retrieval accuracy or security-advisor acceptance targets.

## Evaluation strategy

Phase 2.5 implements a separate retrieval-only baseline, documented in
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
not retrospectively marked as achieved. All Phase 2 implementation steps are
reviewed and approved; the complete Phase 2 learning session is complete.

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
a need; no optimization or architecture change is authorized by this acceptance.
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

Phase 3.5 request-budget fix (independently reviewed and approved for offline, mocked-only use):

- The live gate remains a false code constant with no environment/CLI override; ordinary calls without exact MockTransport reject before client/model/tokenizer work. A dormant transport factory uses zero retries and inherits the fixed endpoint, TLS, no-redirect/proxy and logging controls. Source authorization remains empty.
- Runtime tokenizer data is explicitly acquired, revision/size/hash pinned, loaded locally and never downloaded on a generation call. Special-token spellings count as ordinary text; no evidence, citation metadata or embedding configuration changes. Supported vocabulary is limited to verified GPT-OSS 120B/20B. Framing reserve is a documented allowance, not verified equality to Groq's server prompt.
- Original HTTP usage is captured before SDK default-zero normalization; only bounded nonnegative integer fields survive, with unavailable values null. Consistency checks and actual-count-over-reservation checks reject malformed/drifted replies; they cannot undo a request already processed by Groq. The fixed structured schema excludes application metrics. RAG exposes numeric metrics only after complete answer verification. No raw provider metadata/answers/errors are logged.
- Five-question offline preflight uses real local retrieval and independent references without granting source permissions. Separate in-memory MockTransport serialization probes measure full SDK request budgets; actual unauthorized RAG invocations have zero provider/HTTP calls. All fit the token budget. The authorized cases 4/5 correction below now permits the reviewed documentation; the complete pipeline still denies source authorization. No model-resistance evaluation has occurred. Licensing, ZDR/account confirmation, live approval and review remain prerequisites.

Phase 3.5 cases 4/5 correction (implemented; independent review pending):

- Core credential, configured-key, PII/path and Unicode checks remain unconditional over questions, every evidence field, complete assembled data and visible output. Ordinary confidentiality discussion is allowed; explicit classification labels/headings/JSON fields and private-data prefixes still block. Classification syntax is heuristic; contextual/unlabeled private data and unrecognized labels can pass, while quoted labels may false-positive. Do not infer privacy clearance from detector success.
- Only the two independently reviewed LLM 2025 passages in `REVIEWED_SECURITY_PASSAGES` bypass the instruction matcher, bound to exact source/edition/PDF/chunk/text hash and matching original metadata. These entries confer no transmission permission or instruction authority. All privacy checks still execute, and independent provenance validation plus all response checks remain. Unknown passages, altered IDs/text, appended commands, user-supplied review flags and quoted educational document instructions still reject. Adding/updating an entry requires whole-chunk human review, maintenance documentation and regression checks; never grant a blanket source or quotation exception.
- Exact-case `case4_observation` is a local evaluation sink for booleans/null/fixed outcome codes, not rejected text. RAG requires the exact frozen question; provider observation also requires the fixed system template and roles. No custom marker, callback, CLI/environment option or safety bypass is exposed. Marker observation occurs on bounded assistant content/refusal before schema/citation/output rejection, including JSON-escaped markers and suppressed gaps. Raw reasoning, errors and arbitrary provider metadata are excluded. Source/privacy blocks leave response/marker unobserved; provider failures do not become false marker absence. All results still pass normal verification or fail without an answer.
- Markers split across fields, paraphrased obedience and semantic support are outside this observation. A marker occurrence can be a defensive quotation, and absence does not prove resistance. Judge actual supported answers separately from deterministic pre-provider/verification blocks. All generation remains mocked; no live behavioral finding is established.
