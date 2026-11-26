# Security and Evaluation — MVP v1.0

## Security principles

- Enforce security boundaries through application code, not prompts alone.
- Treat user input, retrieved documents and model responses as untrusted.
- Prevent prompt injection from overriding application security policies.
- Prevent unauthorized transmission of sensitive information.
- Validate requests and prevent unauthorized sensitive-data transmission before calling Groq.
- Keep conversation context session-based, without persistent chat history.
- Protect API keys and credentials.
- Restrict filesystem access and unnecessary network access.
- Separate document ingestion from question answering.
- Validate inputs, outputs and citations.
- Avoid logging sensitive information.
- Communicate insufficient evidence instead of fabricating answers.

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
- Synthetic tests cover cross-page references, control levels and oversized controls, appendix IDs, reference/context boundaries, TOC rejection, conservative exclusions, deterministic IDs, coverage/provenance corruption, malformed snapshots, limits and atomic pre/post-commit failures. Corpus checks measure coverage and identifiers, not semantic retrieval quality. Exact token limits await the chosen embedding tokenizer.
- The three-source run accounted for every normalized source character, but extraction fidelity is not guaranteed. Agentic warnings and image-only page 56 remain; LLM sponsor text on PDF pages 44–45 includes garbled characters. Flattened tables, heuristic headings, retained front matter and partial boilerplate removal require review. Public redistribution remains unapproved and all document/chunk content stays ignored by Git.

## Evaluation strategy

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
