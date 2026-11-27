# Project Progress

## Current status

Phase 1.3 and all Phase 2 implementation steps (2.1–2.5) are complete, independently reviewed and approved for local development. The approved pipeline validates and embeds all 388 original chunks locally, retains normalized 384-dimensional vectors in LangChain's built-in in-memory store, and provides scored semantic retrieval with original text and citation provenance. Phase 2.5 is approved as a reproducible frozen retrieval baseline: held-out Hit@5 is 93.33%, MRR@5 is 0.6333 and provenance integrity is 100%. The missed MRR target (0.75) is explicitly accepted as an MVP limitation, with incomplete equivalent-evidence annotations also documented. Dataset labels and original benchmark results remain frozen. Retrieval optimization is deferred until end-to-end RAG evaluation demonstrates a need. Persistent storage/caching, RAG and LLM generation remain unimplemented; public source redistribution remains unapproved. The complete Phase 2 learning session is finished. Prepare the authorized final Phase 2 commit; Phase 3 has not started.

## Completed

- Project initialization and Git setup.
- Agent instructions.
- MVP requirements.
- System design and technology stack.
- Security and evaluation strategy.
- Implementation roadmap.
- Phase 0 frontend and backend foundation, environment examples, Git exclusions and basic automated tests.
- Phase 1 local data directories, reviewed source metadata and default exclusion of document content from Git.
- Phase 1.2 bounded local PDF extraction, normalized page records, atomic snapshots and automated tests; independently re-reviewed and approved.
- Phase 1.3 hybrid chunking, exact page/text spans, control IDs, deterministic records and separate atomic snapshots; independently re-reviewed and approved, with the learning session complete.
- Phase 2.1 revision-pinned local model setup, exact token guards and verified TOC-only embedding preprocessing; independently reviewed and approved for local development.
- Phase 2.2 in-process corpus embedding generation and complete-batch validation; independently reviewed and approved for local development.
- Phase 2.3 built-in LangChain in-memory storage with complete chunk/vector association checks; independently reviewed and approved.
- Phase 2.4 built-in scored semantic retrieval and reusable question CLI; independently reviewed and approved.
- Phase 2.5 source-grounded retrieval dataset, evaluation runner and baseline measurements; independently reviewed and approved as a reproducible local baseline, with the missed MRR target accepted as an MVP limitation.

## Current milestone

Phase 2 implementation and learning complete — final commit preparation.

Status: all five implementation steps independently reviewed and approved for local development. Two of three held-out targets met; MRR shortfall and incomplete evidence annotations accepted as baseline limitations. Preserve frozen evaluation artifacts and defer retrieval optimization until end-to-end RAG evaluation demonstrates a need. The final Phase 2 commit is authorized; no further implementation, refactoring, push or Phase 3 work.

## Phase 0 results — 2026-11-26

### Completed changes

- Initialized React, Vite, TypeScript and Tailwind CSS in `frontend/` with a simple English landing page.
- Initialized FastAPI in `backend/` with a local Python virtual environment and typed `GET /health` endpoint.
- Added non-secret environment examples and ignored local environment files, dependencies, caches and generated files.
- Added Vitest component tests and pytest HTTP endpoint tests.
- Added reproducible dependency pins and frontend lockfile; documented local setup and commands in README.md.

### Technical decisions

- Tested with Node.js 24.22.2 and Python 3.12.3; `.nvmrc` selects Node 24.
- Used the official Tailwind Vite plugin and Python's built-in `venv` with pip.
- Pinned stable frontend dependencies exactly and pinned backend runtime/test dependencies, including transitive dependencies.
- Kept frontend and backend independent for Phase 0; both development servers bind to loopback.
- Environment configuration is limited to public frontend title and backend application name. No provider credentials or external service calls are needed.
- Existing open model, knowledge-source, API-contract and hosting decisions remain unchanged.

### Test results

- Vitest: 2 tests passed, covering page content, availability notice and safe text rendering of a configured title.
- pytest: 3 tests passed, covering the health response, unsupported HTTP method and unknown route.
- TypeScript check and Vite production build: passed.
- `pip check`: no broken requirements.
- npm installation audit: zero known vulnerabilities reported at verification time.
- Clean `npm ci` installation and `npm ls --depth=0`: passed; frontend tests and build also passed after the clean install.
- Local startup and HTTP checks: Vite served the page and transformed React module on port 5173; FastAPI returned HTTP 200 with `{"status":"ok"}` on port 8000.
- Git ignore checks confirmed local environment files, installed dependencies, virtual environment, build output and test cache are excluded.

### Limitations and unresolved issues

- Starlette TestClient emits an upstream deprecation warning for its httpx integration; all backend tests pass.
- npm reported an unapproved install script for optional `fsevents`; it was left unapproved. The clean install, frontend tests and build succeeded.
- Local startup required execution outside the tool sandbox because sandbox restrictions block local port binding.
- No frontend/backend integration, RAG, database, provider integration or deployment was implemented.
- Basic foundation tests do not demonstrate the later security and evaluation acceptance targets.

### Next task

Await human approval for Phase 1 — Document ingestion, beginning with selection of 3–5 approved sources and licensing verification.

## Blockers

No blocker to the completed local PDF extraction task. Public redistribution remains unapproved: clarify the Agentic attribution wording and public-use licensing treatment before content publication. The LLM 2026 Markdown snapshot remains outside the approved extraction corpus.

## Independent Phase 0 review — 2026-11-26

- No critical, high or medium-severity findings were identified within the Phase 0 scope.
- Low severity: the pinned httpx dependency uses Starlette TestClient's deprecated compatibility path. Update the test integration to a supported option and rerun tests in a future approved maintenance task. This remains unresolved; no dependency changes were made during review.
- Informational: optional macOS dependency `fsevents` has an unapproved install script. It remains unapproved; installation, tests and builds succeeded. The warning alone does not establish a vulnerability.
- Architecture, code, environment examples and Git exclusions matched the approved Phase 0 scope; no premature RAG or infrastructure was introduced.
- Review checks passed: 2 Vitest tests, 3 pytest tests, TypeScript checking, production build and `pip check`. npm audit reported zero known vulnerabilities at review time.
- Review limitations: backend environment-loading behavior and browser startup are not automated. Live-server checks were not repeated during review, and no Python vulnerability scan was performed. Earlier Phase 0 HTTP startup checks remain recorded above.
- No source or documentation changes were made during the independent review.

## Public repository preparation — 2026-11-26

- Recorded public repository, Conventional Commit, sensitive-information, redistribution-rights and milestone documentation standards in AGENTS.md.
- Revised README.md for external developers and potential contributors, distinguishing the implemented foundation from planned capabilities and documenting setup, roadmap, limitations and contribution expectations.
- Updated Phase 8 to prepare a release rather than defer publication of the repository until that phase.
- Inspected all 26 first-commit candidate files, including untracked files and the frontend lockfile. No secrets, personal information, absolute local machine paths, binary files, symlinks or third-party source documents were identified. Pattern scanning supplements review and is not a guarantee that all sensitive information would be detected.
- The lockfile resolves packages from the public npm registry without embedded URL credentials. It is retained for reproducible installation; generated dependency directories, build outputs, caches and local environment files are excluded by Git rules.
- Project license selection remains pending; no license was chosen or redistribution rights assumed for future source documents.
- Documentation checks completed without application changes; the prior application test results remain recorded above.
- No commit, GitHub push or Phase 1 work was performed. Next task: await instructions; resolve the project license before an open-source release.

## Initial commit preparation — 2026-11-26

- Added the MIT License for application code and original project documentation, using a project contributor copyright notice without personal information.
- Updated README.md to reference LICENSE and distinguish third-party knowledge-source and dependency licensing terms.
- License selection is resolved. Third-party source selection and redistribution-rights verification remain pending Phase 1 approval.
- The initial commit uses a generic project contributor identity with a non-deliverable `.invalid` email to avoid exposing personal metadata; existing Git identity configuration is unchanged.
- Prepared the initial foundation for the commit `chore: initialize project foundation`; no GitHub push or Phase 1 work is authorized by this milestone.

## GitHub publication — 2026-11-26

- Published the existing repository at [Prashant2204/ai-security-rag-lab](https://github.com/Prashant2204/ai-security-rag-lab) with public visibility, default branch `main`, and the approved project description.
- Verified all 27 initially tracked files before publication: README.md and the MIT License were present; no secrets, personal information, local machine paths, private source documents or unnecessary generated artifacts were identified. Dependency directories, build outputs, caches and local environment files remain excluded.
- Preserved initial commit `010d87c704788cdf52521649b3ebadbc5e470946` and pushed it without rewriting history or adding a GitHub-generated initialization commit.
- Verified public API access, GitHub's MIT license detection, and matching local and remote `main` commit IDs after the initial push.
- Recorded this milestone in a separate documentation commit. No application code changes, web deployment or Phase 1 work were performed.
- Next task: await approval before starting Phase 1.

## Phase 1 source inventory and data layout — 2026-11-26

- Created local `data/raw/<source-id>/<version>/` and `data/processed/<source-id>/<version>/` directories. They remain empty; original documents stay in the external knowledge directory.
- Added `data/sources.json` with three source records, public source references, relative input paths, PDF page counts, SHA-256 hashes, license evidence, approval status and unresolved questions. No personal absolute paths or document bodies are recorded.
- Verified the LLM PDF as Version 2025, dated November 18, 2024, with 45 pages. The same source folder also contains a separate 2026 Markdown snapshot; the edition choice and exact upstream revision remain unresolved.
- Verified AISVS as version 1.01, October 2026: an 80-page PDF plus Markdown/YAML source material. Both local PDFs have the same SHA-256 hash and must be treated as duplicate copies of one document.
- Verified Agentic Applications Top 10 as Version 2026, dated December 2025, with 57 PDF pages. Its filename suffix is not treated as a semantic version.
- Confirmed CC-BY-SA-4.0 notices on the licensing pages of all three primary PDFs and in the local AISVS license/frontispiece. Checked official project/license webpages without downloading replacement documents. The LLM 2026 Markdown snapshot has project-level license evidence but unpinned local provenance.
- Open licensing issue: the Agentic PDF attribution guidelines name a different asset, GenAI Red Teaming Guide. Clarify that wording before public content use. Attribution display and ShareAlike treatment of adapted content/excerpts also remain to be decided; third-party figures, mappings and references have not received blanket approval.
- Updated `.gitignore` to exclude all `data/` content except reviewed `data/sources.json`. Raw and derived documents stay untracked even when their licenses permit conditional redistribution.
- Verification: JSON structure, hashes/unchanged modification times for 40 selected original files, duplicate detection, data-directory layout, Git ignore rules, absence of tracked raw/processed content, public-safe metadata and whitespace checks passed. No application behavior changed, so application tests were not rerun.
- PDF inspection used bundled tools without installing dependencies. The initial parser reported PDF object/font warnings; cover and license pages were also visually checked. Parser quality for future extraction is not yet evaluated.
- No source documents were modified, copied into the repository, committed or pushed. No extraction pipeline was implemented.
- Next task: obtain approval for the chosen source editions and the next bounded ingestion step.

## Phase 1.2 document extraction — 2026-11-26

- Implemented `backend/app/ingestion/` with validated source/page records, a local CLI, a separate worker per PDF, conservative normalization and page references. Added `backend/tests/test_pdf_extraction.py` using temporary synthetic PDFs.
- Installed and pinned only `pypdf==7.1.1` (BSD-3-Clause) for page text/metadata extraction. Reused existing Pydantic and pytest, plus Python standard-library facilities. No OCR, native PDF toolchain, LangChain, chunking, embeddings or model integration was added. Bundled PDF rendering tools were used for manual inspection only, not added as application dependencies.
- Recorded explicit local-development approval for the LLM Top 10 2025, AISVS 1.01 and Agentic Top 10 2026 PDFs in `data/sources.json`. Markdown snapshots and public redistribution remain unapproved; the Agentic attribution ambiguity and public-use licensing questions remain documented. The LLM edition choice is now resolved to the 2025 PDF.
- Resource controls operate during extraction: bounded file reads/hash verification; parser-internal stream, traversal and work budgets; text-visitor limits; checked output writes; OS CPU/file-size limits with core dumps disabled; parent wall-time and live RSS enforcement. Workers do not inherit credentials and deny Python socket/child-process operations. macOS memory monitoring is sampled, not a hard allocation ceiling; Linux also applies an address-space limit.
- Published completed pairs in immutable run directories selected by one atomic `current.json` replacement. Files and directories are synchronized first. Old readers retain a consistent pair. The later review fixes below define the commit point and correct the handling of post-publication durability errors. Old/orphaned completed runs are retained, with no total-retention cap or automatic cleanup yet.

| PDF edition | Pages | Pages without text | Warnings | Final result |
| --- | --- | --- | --- | --- |
| LLM Top 10 2025 | 45 | None | None | Complete |
| AISVS 1.01 | 80 | None | None | Complete |
| Agentic Applications Top 10 2026 | 57 | PDF page 56 | 6 object-repair and 55 missing-font-support warnings | Complete; quality review flagged |

- Total: 182 page records, 181 nonempty, 379,469 normalized characters and no Unicode replacement characters detected. This is a basic quality check, not proof of complete text recovery.
- Spot-checks against rendered originals: LLM PDF page 7 retained the prompt-injection heading and direct/indirect distinctions; AISVS page 15 retained control IDs 1.3.1 through 1.3.5 and requirement text/levels; Agentic page 11 retained attack scenarios and mitigation headings. Tables are linearized, headers/footers remain, and some footer text merges. Agentic page 56 is an image-only sponsor page: content is visible, but both pypdf and an independent PDF parser found no text layer. No OCR was performed.
- Automated checks: 41 backend tests passed, including actual worker CPU/file-size enforcement, live timeout/memory-growth termination, decompression/text/output limits, path/symlink/hash rejection, malformed/encrypted/empty documents, warning sanitization, approval selection and atomic snapshot failure handling. Two frontend tests, TypeScript checking, production build and `pip check` passed. The existing Starlette TestClient/httpx deprecation warning remains; no unrelated dependency upgrade was made.
- During development, the first corpus attempt rejected all three PDFs because the parser's page-dictionary-entry budget was incorrectly treated as a page count. Corrected the units, retained a separate 200-page limit, and reran successfully. The final extraction had zero failed documents; failed attempts published no snapshots.
- Verified complete output pairs, page ordering, source/page hashes, representative text and unchanged original PDF contents/modification times. Raw and processed content stays ignored; public-safe metadata remains the only eligible data file.
- Remaining limitations: local-corpus use only, no complete OS filesystem/network sandbox, possible RSS overshoot, no OCR/table reconstruction/full-text fidelity guarantee, unresolved CFF font warnings and public redistribution restrictions. These tests do not demonstrate the later RAG/security acceptance targets.
- Updated README.md, system design and security/evaluation documentation with commands, output consistency rules, enforced limits and limitations. No commit or push was performed.
- Next task: wait for review and approval before any further ingestion work.

## Phase 1.2 independent review fixes — 2026-11-26

- Addressed the medium atomic-publication finding: successful `current.json` replacement is now the explicit commit point. Earlier failures preserve the prior pointer; a final directory-sync error returns a committed result with uncertain durability. There is no rollback after commit, so a concurrent publication is not overwritten.
- Added the small `PublicationResult` record and separated extraction status from publication outcome. The CLI reports `published_durability_uncertain` with `publication.committed: true`, the run ID and uncertain durability. Exit codes are 0 for confirmed completion, 1 for validation/extraction/pre-commit failure and 2 for committed-but-uncertain publication; failures take precedence in mixed batches.
- Addressed malformed-manifest handling with explicit object/list checks for root, sources, artifacts, approvals and file entries before nested access. Existing selected-source validation remains in place. Structure, missing-field, decoding and depth errors are surfaced as sanitized `invalid_manifest` errors.
- Added regression tests for synchronization failures before/after the commit point, CLI reporting and exit-code precedence, 24 malformed container cases through both loader and CLI, invalid JSON/encoding/depth, and preservation of old/new complete pairs. No original source content is used as a committed fixture.
- Validation: all 74 backend tests passed and `pip check` found no broken requirements. The existing Starlette TestClient/httpx deprecation warning remains. Architecture and both dependency requirement files are unchanged by these fixes.
- Existing extraction snapshots were verified in place rather than rerun: 15 output files and all current pointers remained byte-for-byte and modification-time unchanged. Current pairs have valid hashes and sequential page records for 45 LLM, 80 AISVS and 57 Agentic pages. All three original PDFs retained their hashes and modification times.
- Nonblocking findings remain: Agentic CFF font warnings concern only a declared space-character font; representative text matched an independent parser, while full fidelity is not guaranteed. Preserve the quality-review flag, image-only page 56 and existing warnings. Broader corrupt-pointer and forced parent-termination cleanup tests, plus retention cleanup, are future work.
- Security limitations remain unchanged: sampled macOS memory enforcement can overshoot; path checks do not fully defend against hostile local races; audit hooks do not provide a complete OS sandbox; there is no OCR/table reconstruction or blanket text-fidelity guarantee. Abrupt termination during publication can leave an unreported outcome that requires pointer inspection. Public redistribution stays unapproved and unresolved attribution/ShareAlike questions remain documented.
- Updated README.md, system design and security/evaluation documentation. No dependencies, extraction outputs, architecture, chunking, embeddings or LLM features were added or changed. No commit or push was performed.
- Next task: wait for independent re-review and approval.

## Phase 1.2 independent re-review and approval — 2026-11-26

- Independent re-review confirmed both medium findings can be closed: publication distinguishes pre-commit failures from post-commit durability uncertainty, and malformed manifest structures produce sanitized `invalid_manifest` errors. Regression coverage and CLI outcomes were verified.
- Independent checks passed: 74 backend tests and `pip check`. All 15 existing extraction output files and the three original PDFs remained unchanged; snapshot hashes, source hashes, page ordering and 45/80/57 page counts were consistent. No blocking regression or unintended architecture/dependency change was identified.
- Human approval received: Phase 1.2 is complete for the agreed local-development scope. This approval does not authorize Phase 1.3 or public redistribution.
- Existing nonblocking limitations remain documented: TestClient deprecation, Agentic font/quality warnings, sampled-memory overshoot, incomplete OS isolation, local filesystem races, retention growth and future pointer/termination cleanup tests. Licensing and attribution questions remain open for public content use.
- Prepared the Conventional Commit `feat(ingestion): implement secure local PDF extraction`. Reviewed the diff and staged content for secrets, personal paths, original documents and derived content; only code, tests, dependency pins, project documentation and reviewed source metadata are included. Raw/processed content and local environment files remain excluded.
- No GitHub push or Phase 1.3 work is authorized by this milestone. Next task: wait for instructions.

## Phase 1.3 implementation — 2026-11-26

Status: implemented and locally verified; awaiting independent review and human approval. No commit or push.

### Changes and technical decisions

- Added `backend/app/ingestion/chunking.py`, shared Pydantic chunk/span/configuration models in `models.py`, and synthetic tests in `backend/tests/test_chunking.py`. No dependencies installed or changed. Existing extraction code is unchanged; its path, manifest and publication helpers are reused.
- Implemented `python -m app.ingestion.chunking` with optional repeatable `--source`. It reads only approved local extraction snapshots, with no original PDF access or external calls. Metadata/source identity, extraction completion, page/file counts, strict page records, normalization, warnings, empty-page summaries and the page-file hash are checked before chunking. Failures use sanitized `invalid_extraction_snapshot` errors.
- Used conservative risk/chapter/subsection and control boundaries, packing whole adjacent controls when they fit. Oversized units prefer paragraph, line, sentence and word boundaries before character fallback. Heading/control context counts toward the 1,600-character maximum. Up to 200 target overlap applies within split units, not across different sections or intact control groups; smaller body budgets reduce overlap to ensure progress.
- Preserved numeric AISVS controls, Appendix C `AC.*` requirements and `AD.*` inventory headings. Recognized wrapped risk titles, appendix boundaries, reference headings and TOC distinctions. Reference/mapping sections reset control association. Unknown content, front matter, appendices and sponsor text remain rather than being silently removed. No general table-layout parser or automatic word repair was introduced.
- Added zero-based half-open spans into normalized `PageRecord.text`, with matching chunk-body offsets. Page numbers remain 1-based; PDF labels are preserved without guessing printed numbers. Heading context has independent page spans and is distinguished from body citations. Page-join newlines and repeated context do not invent source-character offsets.
- Added pre-publication body/heading reconstruction and union-coverage checks. Every normalized source character is covered by body spans or explicitly excluded with page, offsets and a narrow boilerplate rule. Repeated overlap is counted separately. This measures retention, not extraction fidelity or retrieval quality.
- Deterministic IDs hash canonical JSON content/provenance, source metadata, extraction-content hash and versioned configuration. JSON-mode serialization normalizes page-map keys before hashing, including multi-digit page numbers; IDs can be recomputed directly from stored JSON. Random run IDs, times and local machine paths are excluded.
- Published `chunks.jsonl` and `chunking.json` under separate ignored `chunking/runs/<run-id>/` directories. The existing atomic pointer replacement is the commit point; pre-commit failure preserves the old pair, while a final sync failure returns committed publication with uncertain durability. Readers resolve `chunking/current.json` once. Extraction pointers/files are unchanged. Old and orphaned runs remain retained.
- Documented CLI commands, provenance conventions, resource bounds and limitations in README, system design, security/evaluation and the implementation plan.

### Initial local corpus results (superseded by review-fix results below)

Sizes include repeated heading/control context. P95 uses nearest rank; all sizes count Python Unicode characters, not tokens.

| Source | Chunks | Min | Median | P95 | Max | Cross-page chunks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| LLM Top 10 2025 | 87 | 333 | 1,430 | 1,597 | 1,600 | 32 |
| AISVS 1.01 | 199 | 223 | 1,102 | 1,590 | 1,599 | 52 |
| Agentic Top 10 2026 | 101 | 164 | 1,268 | 1,591 | 1,598 | 60 |

| Source | ≤400 chars | 401–800 | 801–1,200 | 1,201–1,600 | Input chars | Covered chars | Explicit exclusions | Uncovered |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| LLM | 3 | 15 | 18 | 51 | 95,581 | 93,290 | 2,291 | 0 |
| AISVS | 31 | 40 | 36 | 92 | 183,834 | 178,288 | 5,546 | 0 |
| Agentic | 9 | 19 | 20 | 53 | 100,054 | 98,743 | 1,311 | 0 |

- Total: 387 chunks; all 379,469 normalized characters accounted for, with 370,321 covered and 9,148 explicitly excluded. Overlapping source characters beyond union coverage: 7,641 LLM, 11,151 AISVS and 8,205 Agentic. Repeated context and synthetic separators are outside these source-character counts.
- All 10 main risk IDs were recognized in each Top 10. AISVS has 283 recognized row controls: 214 numeric and 69 `AC.*`; no unique row IDs matching these grammars were left unassigned. `AD.*` inventory headings remain contextual headings, not invented requirement IDs. None of the three runs required character fallback splitting.
- All three sources published with confirmed durability. No chunking failures occurred. Quality review remains required because structural rules are heuristic and source extraction warnings/imperfections remain.

### Representative quality checks

- LLM chunk `5b48df4c53cd…`: 1,577 characters, `LLM01` / indirect-injection context. Its body crosses PDF page 7 `[1954:2164]` to page 8 `[56:1366]`, retaining the continuing explanation with one synthetic newline between page spans.
- AISVS chunk `363309018561…`: 1,073 characters, PDF page 15 `[0:936]`. Contains controls `1.3.1`–`1.3.5` with training-data subsection context, requirement text and extracted levels retained.
- AISVS chunk `4e0af1c0c650…`: 1,061 characters, PDF pages 16–17. Keeps the `C2.2` introduction with controls `2.2.1`–`2.2.4`. The introduction is on page 16 and the requirements on page 17; this is not a claim that a requirement sentence crosses pages.
- AISVS chunk `03e84c769bd0…`: 1,539 characters, PDF page 68, with Appendix C / `AC.1` context and requirements `AC.1.1`–`AC.1.4`. Appendix mappings/references remain separate from individual control attribution.
- Agentic chunk `7004fb139f7b…`: 1,160 characters, `ASI01` / prevention-and-mitigation context. Continues PDF page 11 `[2480:3065]` through retained page-12 ranges `[8:9]` and `[25:535]`; header exclusions create separate exact spans. Monitoring/goal-drift guidance continues across the page break.
- Additional evenly spaced samples checked front matter, main-body context, appendices, references and final sponsor/supporter content. These are representative checks, not exhaustive semantic evaluation. Sample bodies are kept local rather than copied into public documentation.

### Verification

- Final backend suite: **119 passed**, including **45 chunking tests** and all 74 existing tests. Existing Starlette/httpx TestClient deprecation warning remains. The sandbox blocks `/bin/ps` process monitoring, so the complete suite was run outside that restriction; no tests were skipped.
- `pip check`: no broken requirements. No dependency installation or lockfile changes.
- All three final corpus outputs passed independent stored-JSON ID recomputation, chunk-file hashing, size, provenance and coverage checks. Repeating the final algorithm produced byte-identical `chunks.jsonl` and `chunking.json` for every source despite new random publication run IDs.
- All 15 pre-existing extraction files/pointers retained their hashes and modification times. Original PDFs were not accessed or modified by chunking.
- Outputs remain excluded by the existing Git rules. Only application code, synthetic tests and project documentation are changed; nothing was staged, committed or pushed.

### Warnings, limitations and next task

- Agentic retains 6 object-reference repair warnings and 55 missing-font-support warnings. PDF page 56 remains image-only with no extracted text; no OCR is added. LLM and AISVS have no extraction warnings or empty pages.
- LLM sponsor/supporter content on PDF pages 44–45 contains visibly garbled extracted text. It is retained and disclosed; character coverage cannot repair or validate original PDF fidelity. Some running titles remain where they do not match narrow edge rules.
- Heading/control recognition is edition-specific and heuristic. Tables remain flattened; arbitrary cross-references and complex table relationships are not reconstructed. Front matter and sponsor content may add future retrieval noise. Small chunks are possible at meaningful boundaries; overlap is a target, not a guaranteed exact amount.
- No exact token counting or embedding compatibility claim is made. Phase 2 must choose a tokenizer/model, verify complete embedding inputs and rechunk if necessary without silent truncation. No retrieval-quality or later security-advisor acceptance targets were evaluated.
- Chunking caps input/output, structural lines and chunk counts but runs in the CLI process without the PDF worker's OS CPU/RSS/time isolation. The existing local filesystem-race, crash-outcome inspection, retained/orphaned-run disk-growth and incomplete OS-isolation limitations remain. Input hashes are not authenticity guarantees against a malicious local writer.
- All documents/chunks remain untrusted and local; unresolved licensing questions and public redistribution restrictions are unchanged. No embeddings, retrieval, LLM integration or additional features were implemented.
- Next task: independent Phase 1.3 code review and human approval. Do not commit, push or proceed to the next phase without further instructions.

## Phase 1.3 review fixes — 2026-11-26

Status: both medium findings fixed in code and regression-tested; independent re-review and human approval pending. Findings are not marked independently closed. No commit or push.

### Scope and changes

- Recognized the observed `Sample Attack Scenarios` heading. The LLM03 transition on PDF page 17 now starts a distinct scenario unit, carries scenario context across pages 18–19 and stops at `Reference Links`. Mitigation chunks no longer contain the scenario heading or inherit scenario content. Added a synthetic regression matching the actual LLM03 headings and page-15–19 layout, including oversized mitigation/scenario text, cross-page continuation, reference reset, size and coverage checks. No original source paragraphs were added to tests.
- Moved the existing secure `read_bounded()` logic from `chunking.py` into the already shared `pdf.py` utilities. It uses `O_RDONLY | O_NOFOLLOW | O_NONBLOCK`, checks descriptor type and size before reading, enforces the byte cap even if the file grows, and closes descriptors on all paths. Chunking reuses this helper for metadata/pages; `current_output()` now uses it for the 1,024-byte pointer cap.
- Malformed pointer JSON/root types/run IDs and missing/non-regular pointers produce sanitized `invalid_output_pointer`; chunking preserves its sanitized `invalid_extraction_snapshot` boundary. Added malformed/oversized/invalid-encoding cases, directories and symlinks, an exactly-at-cap valid pointer and a symlink swapped after path checking. A child-process FIFO CLI regression has a 5-second test timeout and verifies prompt failure without traceback or publication, so a blocking-read regression cannot hang the suite.
- No changes to publication commit points, PDF parsing, chunk budgets, overlap policy, provenance, licensing approval, architecture or dependencies. Updated current README statistics and reader/security documentation for these fixes. Earlier Phase 1.3 statistics remain above as historical pre-fix results.

### Regenerated corpus

All three sources published successfully with confirmed durability. Sizes include heading/control context; P95 uses nearest rank.

| Source | Chunks | Min | Median | P95 | Max | Cross-page chunks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| LLM Top 10 2025 | 88 | 333 | 1,426 | 1,597 | 1,600 | 32 |
| AISVS 1.01 | 199 | 223 | 1,102 | 1,590 | 1,599 | 52 |
| Agentic Top 10 2026 | 101 | 164 | 1,268 | 1,591 | 1,598 | 60 |

| Source | ≤400 chars | 401–800 | 801–1,200 | 1,201–1,600 | Covered chars | Explicit exclusions | Uncovered | Overlap chars |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| LLM | 3 | 17 | 17 | 51 | 93,290 | 2,291 | 0 | 7,639 |
| AISVS | 31 | 40 | 36 | 92 | 178,288 | 5,546 | 0 | 11,151 |
| Agentic | 9 | 19 | 20 | 53 | 98,743 | 1,311 | 0 | 8,205 |

- Total: 388 chunks. All 379,469 normalized source characters remain accounted for: 370,321 covered and 9,148 explicitly excluded, with zero unaccounted-for characters. Recognition remains 10 main risks per Top 10 and 283 AISVS row controls; no matching unique row IDs are unassigned. No character fallback splitting occurred.
- Corrected LLM03 scenario chunks: `7d48a1b3b7cf…` (pages 17–18, 1,553 chars), `a2e9d3a856c0…` (page 18, 1,532), `4d8820c1a55d…` (pages 18–19, 1,560) and `ede0312369ca…` (page 19, 632). All retain `LLM03` and `Sample Attack Scenarios` context, without mitigation context. The heading creates one additional LLM chunk; AISVS and Agentic counts/distributions are unchanged.

### Verification and remaining limitations

- Full backend suite: **140 passed**, including **47 chunking tests**, with the existing Starlette/httpx TestClient deprecation warning. All tests ran, including the FIFO and real worker-resource checks. The initial sandbox run could not access macOS process monitoring; the complete suite passed outside that restriction.
- Independently recomputed every stored chunk ID and chunk-file hash, reconstructed all body/heading spans, recalculated size distributions and character coverage, and checked the actual LLM03 scenario/mitigation boundary. Two in-memory regenerations for each source matched stored `chunks.jsonl` byte-for-byte and reproduced report statistics.
- All 15 existing extraction files/pointers retained their hashes and modification times. Original PDFs were not read or modified. Chunk snapshots remain ignored by Git, and no dependencies were installed or changed.
- Existing nonblocking limitations remain: heuristic/edition-specific structure, flattened tables, retained front matter and garbled LLM sponsor text, Agentic font/repair warnings and image-only page 56, token/model decisions deferred, local CLI isolation limits, parent-directory races and retained/orphaned-run growth. Fixes do not authorize public redistribution or claim retrieval/security-advisor acceptance targets.
- Next task: independent re-review of these two fixes. Do not commit, push or proceed without further instructions.

## Phase 1.3 final approval — 2026-11-26

- Independent re-review closed both medium findings: actual LLM03 scenarios on PDF pages 17–19 retain their own context, and bounded/nonblocking/no-follow pointer reads reject malformed and non-regular files. Independent FIFO probes succeeded with and without an open writer. Regression coverage was judged adequate; no new approval blockers or unnecessary complexity were identified.
- Re-review confirmed all 140 backend tests pass, with the existing TestClient deprecation warning. The 88 LLM, 199 AISVS and 101 Agentic chunks have verified statistics, exact provenance, complete character accounting, deterministic IDs and byte-reproducible output. Existing documented limitations remain nonblocking for the agreed local-development scope.
- Human approval received for Phase 1.3. The learning session covering execution flow, structural boundaries, splitting, source spans, IDs, coverage, security fixes and tests is complete.
- Approved milestone commit: `feat(ingestion): implement section-aware document chunking`. Reviewed the tracked diff and new files, including synthetic tests, for source documents, generated content, credentials and personal filesystem paths. Document/chunk content and local environments remain excluded from Git; only application code, tests and project documentation are included.
- Phase 2 has not started. Public redistribution remains unapproved. No push is authorized; wait for further instructions after committing this milestone.

## Phase 2.1 implementation — 2026-11-26

Status: implemented and tested, awaiting human review/approval. No commit or push. No rechunking, vector storage, semantic retrieval or corpus embedding generation was performed.

### Implementation and decisions

- Added `backend/app/embeddings/`: explicit acquisition CLI, model lock, local model wrapper and read-only corpus token preflight. The approved architecture is unchanged.
- Selected `BAAI/bge-small-en-v1.5` (MIT) at immutable revision `5c38ec7c405ec4b44b94cc5a9bb96e735b38267a`. Acquired only 11 allowlisted files, including Safetensors, model/tokenizer/pooling configuration and model documentation. SHA-256 and exact size verification precede exposing the local model directory; Git blob IDs for small files record their upstream provenance. No pickle weights, ONNX models or remote Python code were downloaded. Valid existing artifacts are reused after verification; corruption fails closed.
- Added pinned dependencies compatible with the existing Python 3.12 environment: `langchain-huggingface==1.0.1`, `langchain-core==1.8.5`, `sentence-transformers==5.1.2`, `transformers==4.57.1`, `torch==2.9.0`, `tokenizers==0.22.2`, `numpy==2.3.4` and all resolved transitive runtime dependencies. Installed binary wheels only. Former test-only packages now required by LangChain are pinned in runtime requirements. Existing dependency versions were preserved. Runtime dependency closure and installed-version checks found no unpinned requirements or mismatches on this platform.
- Model inference uses LangChain's `HuggingFaceEmbeddings`, CPU, FP32, 384 dimensions, normalized vectors and batch size 8. Runtime loads verified local files only, disables remote code and explicitly selects Safetensors. Acquisition uses a fixed HTTPS endpoint, repository and revision with `token=False`; offline/telemetry/tracing settings are enforced for the standalone runtime. Model artifacts stay under ignored `data/models/`.
- Exact counting uses the same tokenizer as inference, reproducing newline-to-space transformation, stripping, configured lowercasing, special tokens and the query instruction. Prechecks reject inputs above 512 tokens; an additional guard compares actual unpadded token IDs before the model forward pass. Overflow, unexpected configurations, mismatched token IDs and malformed vectors fail closed. No automatic limit expansion, truncation, skipping or splitting occurs.
- Preflight validates approved source metadata, the selected chunk/report hashes, deterministic chunk IDs, warning/page metadata, body/heading spans and exact coverage against existing extraction snapshots. Each current pointer is resolved once. Existing chunks are read, not regenerated. The output records every chunk's ID/pages/count, model/configuration hashes, runtime versions, dependency-file hash and resource measurements under ignored `data/embedding-preflight/report.json`.
- Preflight also executes one synthetic batch of eight 512-token inputs. These synthetic vectors exist only in memory. No corpus vectors, vector store, retrieval behavior, API integration or LLM generation was introduced.

### Token results

All counts include heading/control context and special tokens. Document inputs have no query instruction; query checks include `Represent this sentence for searching relevant passages: `. P95 uses nearest rank.

| Source | Chunks | Min | Median | P95 | Max | Over 512 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| LLM Top 10 2025 | 88 | 44 | 280 | 469 | 495 | 0 |
| AISVS 1.01 | 199 | 39 | 261 | 1,203 | 1,292 | 17 |
| Agentic Top 10 2026 | 101 | 58 | 271 | 381 | 415 | 0 |
| Total | 388 | 39 | 269 | 477 | 1,292 | 17 |

371 chunks fit; 17 do not. All overflow occurs in AISVS chunks covering PDF pages 1–6, predominantly table-of-contents material with long dot leaders. The complete-input tokenizer counts every punctuation token, illustrating why a 1,600-character cap does not guarantee token fit. No text was cleaned or excluded to alter these results.

| Overflowing AISVS chunk ID prefix | PDF pages | Tokens |
| --- | --- | ---: |
| `be9893b0bf33` | 1–2 | 1,292 |
| `31136ec0ee16` | 2 | 1,260 |
| `b52324537820` | 2 | 1,191 |
| `0f79928b9c7a` | 2 | 1,224 |
| `db783f10de12` | 2–3 | 1,198 |
| `896a31ac7cac` | 3 | 1,229 |
| `fe6ca36c531f` | 3 | 1,204 |
| `0214aed11702` | 3 | 1,183 |
| `a3a99c764d3f` | 3 | 1,203 |
| `66386c637018` | 3–4 | 1,245 |
| `dfda8b1aed15` | 4 | 1,153 |
| `7f32d7a935b4` | 4 | 1,285 |
| `9c3da746836d` | 4 | 1,168 |
| `42e3923c3127` | 4 | 1,210 |
| `fa2bf8445237` | 4–5 | 1,280 |
| `eea9dbe5016b` | 5 | 1,036 |
| `446b81f721fd` | 5–6 | 516 |

The ignored report contains full IDs and all 388 records. CLI exit `2` means preflight completed with overflow; it is not a partial corpus success. Exit `0` means all fit and exit `1` indicates a setup/validation/write error.

### Installation and resource measurements

- Before dependency installation: virtual environment logical file size 48,976,080 bytes (46.7 MiB). After installation/imports: 881,162,977 bytes (840.3 MiB). Measured increase: **832,186,897 bytes (793.6 MiB)**; allocated disk increase was 913,219,584 bytes (870.9 MiB). This measures environment files, including installed dependencies/bytecode; it excludes package-manager caches, model files and network overhead. There were 47 newly installed distributions. Measurements are recorded separately in ignored `data/embedding-preflight/installation.json`.
- Model download payload: **134,505,940 bytes (128.3 MiB)**, including **133,466,304 bytes** of Safetensors weights. Transport overhead and small Hub bookkeeping files are not included in payload size. No duplicate model formats were acquired.
- Latest standalone run: model-loaded peak RSS **351,240,192 bytes (335.0 MiB)**; preflight peak **354,549,760 bytes (338.1 MiB)**; after the eight-input 512-token synthetic inference batch **618,496,000 bytes (589.8 MiB)**. Total load/preflight/smoke elapsed time: **6.713 seconds**. An earlier run peaked at 773,193,728 bytes (737.4 MiB), so memory figures vary with allocator/system state. These are process high-water measurements, not hard memory guarantees or whole-machine usage.

### Tests and preservation checks

- **179 backend tests passed**, including **39 new embedding/preflight tests** and all 140 existing tests. The final full run included opt-in real-model tests and completed in 13.05 seconds. The initial sandbox full-suite attempt failed seven existing PDF worker tests because macOS process monitoring was unavailable; the complete suite passed outside that restriction. No test was skipped in the final run.
- New tests cover locked download arguments, hash/size/file-membership validation, missing/extra/corrupt/symlink artifacts, failed-acquisition cleanup, exact input preparation, invalid vectors, sanitized inference failures, corrupt snapshot pointers/hashes/identities/provenance, complete preflight/overflow reporting and unchanged input files.
- Real-model tests deny socket connections during both model loading and inference. They verify CPU/FP32/batch configuration, actual transformer-forward token IDs for Unicode/newlines/special tokens/padding, exact 512 acceptance and 513 rejection, query-prefix accounting, dot-leader overflow below 1,600 characters, inference-time protection even when bypassing the application precheck, configuration drift rejection and numerical repeatability.
- `pip check` passed. Dependency versions and active-platform runtime dependency closure matched the exact requirements pins. Git ignore checks cover the model artifacts and generated reports. All 60 pre-existing files under `data/processed/`, including old/current extraction and chunking snapshots and pointers, retained their contents and modification times. No original PDFs were read or modified.
- Updated README, system design, implementation plan and security/evaluation documentation. No frontend behavior or existing ingestion implementation changed. No files were staged, committed or pushed.

### Limitations and next task

- The full corpus is not ready for embedding: resolve the 17 observed overflows through a separately approved change. The existing chunks are preserved. Do not assume table-of-contents text can be discarded without reviewing coverage/provenance requirements.
- No semantic retrieval quality, citation-answer support, prompt-injection resistance or security-advisor acceptance target was evaluated. Existing extraction warnings, table flattening, garbled sponsor text, local filesystem races and source redistribution restrictions remain.
- Dependency installation was verified on Apple Silicon macOS with Python 3.12; cross-platform clean installations and vulnerability auditing were not performed. Model loading depends on a private LangChain client attribute for the token guard; pinned-version integration tests protect that boundary. No OS network sandbox, hard RSS ceiling, download wall-time limit or complete crash-durability guarantee is claimed for the model setup/report workflow.
- Await human review and approval. No rechunking, corpus embedding generation, vector storage, retrieval, commit or push is authorized by completion of Phase 2.1.

## Phase 2.1 TOC-only embedding preprocessing — 2026-11-26

Status: implemented following human approval of the proposed TOC-only approach; **independent review pending**. No commit or push. Historical Phase 2.1 overflow measurements above describe the original inputs; the current results are below.

### Changes and boundaries

- Added `preprocessing.py` and `toc-policy.json` with policy `aisvs-1.01-toc-leaders-v1`. Scope is restricted to source `owasp-aisvs`, edition `1.01`, the approved PDF hash and extraction-content hash, plus exact normalized-page hashes and half-open TOC ranges on PDF pages 2–5. The policy file contains only source identifiers, hashes and offsets, without source paragraphs.
- Match complete TOC-entry lines with a label, at least eight consecutive periods and a trailing target page number. A leader must map through the chunk's body/source spans to the same verified leader in a complete original source line inside the pinned TOC range. Replace only those periods with one space. Page numbers, identifiers, ordinary punctuation, headings, metadata, prose and license text are retained. In-scope provenance corruption fails closed. Unrelated sources/editions/extractions and queries are unchanged.
- Preserve canonical chunk text, body, IDs, metadata and spans. A frozen `ChunkInput` holds the separate embedding view and replacement records using original chunk-text and normalized-page coordinates. Preflight and `LocalEmbeddings.embed_chunks(chunks, pages)` share this preparation path. Raw `embed_documents(list[str])` does not rewrite TOC text without source provenance.
- Added a portable embedding configuration fingerprint covering the full versioned policy scope/rule/replacement, model/tokenizer artifact hashes, runtime versions, input preparation, query instruction, token limit and CPU/FP32/encoding settings. The current fingerprint is `a04a90f66a1c237caa109dcaf3b6896f8318b7573cd0703356a89ce7b8184271`. It excludes paths, timestamps and snapshot run IDs.
- Record `original_text_sha256`, `embedding_text_sha256` and `prepared_input_sha256` separately per chunk in the ignored preflight report. The second hashes TOC-transformed text; the third hashes the newline-normalized string supplied to LangChain before Sentence Transformers strips/lowercases it. These are not replacement chunk IDs. Citation offsets always refer to original content, never the transformed view.
- Exact token counting and the pre-forward token-ID comparison remain active. Over-limit or mismatched inputs are rejected. No automatic truncation, content exclusion, token-limit expansion, rechunking, vector store or retrieval was introduced. No dependency changes were required.

### Corpus verification

Re-ran preflight for all 388 existing chunks: **388 fit, zero overflow, CLI exit 0**. All counts include special tokens; P95 uses nearest rank.

| Source | Chunks | Min | Median | P95 | Max | Overflow |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| LLM Top 10 2025 | 88 | 44 | 280 | 469 | 495 | 0 |
| AISVS 1.01 | 199 | 39 | 227 | 360 | 477 | 0 |
| Agentic Top 10 2026 | 101 | 58 | 271 | 381 | 415 | 0 |
| Total | 388 | 39 | 251.5 | 380 | 495 | 0 |

- Exactly 17 embedding views changed. Their 151 verified leader spans contain 18,333 periods; replacement reduces their combined input size from 19,877 to 1,544 tokens. The other 371 embedding views are unchanged. Original snapshot text remains unchanged for all 388 chunks.
- Mixed TOC/prose chunk `446b81f721fd…` decreases from 516 to 272 tokens. All original page-6 introductory and licensing text is retained; only verified page-5 leaders change in the embedding view. No numbered security requirements were removed.
- The ignored report contains all original/transformed counts and hashes, replacement audit records, configuration/fingerprint, source snapshot hashes and runtime measurements. Latest standalone load/preflight/synthetic-smoke run took 6.027 seconds; process peak RSS after the synthetic eight-input 512-token batch was 809,943,040 bytes (772.4 MiB). This remains a variable high-water measurement, not a hard memory guarantee. No corpus vectors were generated or persisted.

### Tests, preservation and next step

- **195 backend tests passed**, including all 179 previous cases and **16 new preprocessing regressions**. Opt-in real-model tests were enabled; no tests were skipped. The final full run completed in 15.62 seconds. The initial restricted run failed seven existing PDF-worker checks because macOS process monitoring was unavailable; the full run outside that restriction passed.
- New tests cover production policy scope, ordinary punctuation/ellipses/dotted identifiers/URLs, range boundaries, mixed TOC/prose content, unrelated documents and editions, changed extraction identity, missing/tampered page data, chunk-ID/body/span corruption, unchanged canonical records, separate input hashes and fingerprint changes when the policy/version/scope changes.
- Real-model regressions observe the prepared strings passed to LangChain and unpadded token IDs reaching the transformer forward pass. They confirm that the transformed inputs actually used for inference match preflight, while unrelated documents and query overflow are still rejected. The existing 512/513, drift and offline-socket tests remain passing.
- Verified all 60 pre-existing extraction/chunk snapshot files and pointers retained contents and modification times. Original PDFs were not accessed. Generated reports and model artifacts remain Git-ignored. No source paragraphs, model weights, generated vectors, secrets or personal machine paths were added to application/test/documentation files.
- Updated README, system design, implementation plan and security/evaluation documentation. Dependencies and the existing ingestion implementation are unchanged. No staging, commit, push, vector storage or retrieval work occurred.
- Await independent review. Passing token preflight does not establish retrieval relevance or citation-answer support. Future source/extraction revisions require review of their scope; this version intentionally does not generalize punctuation cleanup to arbitrary text.

## Phase 2.1 independent review and local-development approval — 2026-11-26

- Independent review found no critical, high or medium-severity issues and no approval blockers for the agreed local scope. Human approval received for Phase 2.1, including the TOC-only preprocessing policy.
- Review independently reproduced all 388 token counts, source/heading provenance, input hashes and the embedding configuration fingerprint. All inputs fit; actual transformer-entry token IDs matched for every chunk. All 11 model artifacts passed integrity verification, and offline loading/inference attempted no network operations. The full backend suite passed: 195 tests, no skips, in 12.25 seconds.
- **Low priority, non-blocking — CLI regression coverage:** add direct tests for exit codes 0/1/2 and preflight report write/publication failures. Existing tests primarily exercise helpers. Retain this follow-up until those entry-point paths are covered; Phase 2.2 generation CLI coverage alone will not close the preflight publication portion.
- **Low priority, non-blocking — dependency-upgrade coupling:** the token guard accesses LangChain's private `_client` and overrides tokenization. Keep dependency upgrades gated by the actual-model-input, token-boundary, drift and offline integration tests. Current pins and tests protect the boundary; this remains an ongoing maintenance constraint.
- Phase 2.2 corpus embedding generation is authorized. Vector storage, semantic retrieval, persistent embedding caching, commits and pushes are not authorized.

## Phase 2.2 corpus embedding generation — 2026-11-26

Status: implemented and locally verified within the approved scope; awaiting review/approval. No vector store, semantic retrieval, persistent embedding cache, commit or push.

### Changes and guarantees

- Added `backend/app/embeddings/generation.py` and `python -m app.embeddings generate`. The existing pinned BGE model, LangChain integration, CPU/FP32 settings, preprocessing policy and batch size 8 are unchanged; no dependencies were installed or changed.
- Load and validate every selected chunk/extraction snapshot and complete embedding input before inference. Require exactly 388 chunks for the current approved corpus, unique IDs, valid source provenance and exact token fit. Snapshot pointers are resolved once by the existing loader. No original PDF access or chunk regeneration is required.
- Generate 49 batches (48 batches of eight, one batch of four), validate each batch cardinality and every vector, and verify the final ordered chunk/vector association. Each vector has exactly 384 finite numeric components, is nonzero and must satisfy `abs(L2 norm - 1) <= 1e-5`. Invalid vectors are rejected, not repaired into acceptance.
- Keep pending vectors local until the entire run succeeds. The function returns one complete `CorpusEmbeddings` result; no generator, callback, shared index, file or CLI output exposes intermediate batches. Missing/duplicate chunks, overflow, wrong vector counts, malformed output, configuration drift and backend failures abort without a completed result. Unexpected backend messages are sanitized to `corpus_generation_failed`.
- Frozen `ChunkEmbedding` records bind each vector to its original chunk ID, source/version, validated chunk-file hash, configuration fingerprint, original/transformed/prepared-input hashes and token count. Canonical chunk text/IDs/metadata/spans are untouched. Original citation provenance remains in the identified immutable source snapshot.
- Capture the full approved configuration at the start and check its fingerprint before/after every batch and at completion. The fingerprint remains `a04a90f66a1c237caa109dcaf3b6896f8318b7573cd0703356a89ce7b8184271`. An ordered association digest binds chunk IDs, configuration/input hashes and hashes of actual little-endian FP32 vector bytes: `c0bafef87e449745a4461fb067b0a70ef727824841b33ebe4b7781d180f8dd3a`.
- The CLI emits one completed metrics-only JSON summary (exit 0) or one sanitized failure object (exit 1). It does not serialize vectors or chunk bodies. Vectors exist only in process memory and are released when the command exits. Only aggregate metrics/verification summaries were retained under ignored `data/embedding-generation/`; they cannot reload the embeddings.

### Corpus run and performance

| Source | Chunks | Valid vectors |
| --- | ---: | ---: |
| LLM Top 10 2025 | 88 | 88 |
| AISVS 1.01 | 199 | 199 |
| Agentic Top 10 2026 | 101 | 101 |
| Total | 388 | 388 |

- Primary generation run: **27.4999 seconds** for inference, batch validation, configuration checks and association hashing; **14.1092 vectors/second**. Snapshot validation/token preparation took 0.2699 seconds. Total generation-function time was 27.7844 seconds; end-to-end time including model loading was **32.8575 seconds**.
- Primary process peak RSS: **839,565,312 bytes (800.7 MiB)**. The instrumented verification run peaked at 886,702,080 bytes (845.6 MiB), including its audit state. These are observed process high-water values, not hard memory bounds or whole-machine usage.
- Exactly 388 vectors, 384 dimensions each: **148,992 components**. All components are finite; zero zero-norm vectors and zero invalid vectors. Norm range: **0.99999987322395–1.0000001540943935**; mean norm 1.0000000225118975; maximum absolute norm error **1.5409439346747433e-7** (below the `1e-5` tolerance).
- Component range: **-0.3786003887653351–0.5182278752326965**; mean 0.0003336443128084802; population standard deviation 0.05102994675079202. These are numerical diagnostics, not semantic quality scores.
- Maximum actual input length remained 495 tokens. All 17 approved TOC input transformations were applied; no source text was silently truncated, discarded or rechunked. Existing source warnings and provenance are retained in the original snapshots.
- Both the primary and instrumented runs denied socket connections, DNS resolution and socket sends throughout model loading and generation: **zero network attempts**. The actual-token guard remained active for every batch.

### Verification and tests

- Instrumented a second complete corpus run to observe all 388 actual transformer-forward inputs and all returned vectors. Verified the 48 full batches plus final four-input batch, independently counted complete token IDs and checked the returned vector/input-hash/chunk-ID/configuration association for every record. The aggregate association digest reproduced exactly.
- Compared five corpus results with separate single-input inference: one per source, the mixed AISVS TOC/prose chunk and the final Agentic chunk. Every component matched exactly in this environment (maximum observed difference 0.0). This validates ordering/association for those checks; it does not establish semantic retrieval relevance or cross-platform bit identity.
- **216 backend tests passed**, including all 195 existing tests and **21 new generation tests**, with real-model tests enabled and no skips. Final full suite: 13.20 seconds. New tests cover correct association/order, batch bounds, count mismatch, duplicate IDs, late invalid snapshots, token overflow, wrong dimensions/counts, NaN/Inf/zero/non-normalized/non-numeric vectors, mid-generation failure, configuration drift, no persistence, immutable records, CLI success/failure and offline real-model batch-versus-single inference.
- The first full-suite run exposed a new test-isolation error: calling the CLI disabled process-wide logging for later PDF tests (215 passed, one failed). Fixed the CLI tests to restore logging in `finally`; the complete suite then passed. No existing extraction behavior was changed or test bypassed.
- `pip check` and whitespace checks passed. All 74 baseline files retained hashes and modification times: all 60 existing extraction/chunk files and pointers, all 11 model artifacts and three existing preflight/installation reports. New metrics summaries remain Git-ignored. No source paragraphs, weights or generated vectors were added to commit-eligible files.
- Updated README, system design, implementation plan, security/evaluation documentation and this progress log. Recorded the two low-priority Phase 2.1 findings above; generation CLI outcome coverage is now added, while the older preflight exit/publication failure coverage remains open. Private-client dependency coupling remains an ongoing maintenance consideration.

### Limitations and next step

- No vector storage, search, retrieval evaluation, persistent embedding cache, database or API endpoint is implemented. The complete result is available only inside the generating process. Future phases must explicitly decide how to retain/use vectors.
- Existing local filesystem-race, extraction-fidelity, resource-isolation and source-redistribution limitations remain. This task evaluated numerical validity and association, not recommendation accuracy, prompt-injection resistance or semantic relevance. Model/runtime/preprocessing changes require a separate compatible configuration identity and regeneration.
- Await review and approval before further Phase 2 work. No staging, commit or push occurred.

## Phase 2.2 independent review and local-development approval — 2026-11-26

- Focused independent review found no critical, high or medium-severity findings, no new low-priority findings and no approval blockers. Human approval received for Phase 2.2 for local development.
- All 216 backend tests passed with no skips in 14.09 seconds. Independent corpus regeneration verified all 388 vectors, each with 384 finite components, nonzero and L2-normalized within `1e-5`; the norm range reproduced as 0.9999998732–1.0000001541.
- Verified all 388 actual model-input/vector associations across 49 batches. The approved configuration fingerprint and aggregate association digest matched. Execution attempted no network operations and silently truncated no input.
- Five additional late-failure probes covered backend errors, invalid vector counts, dimensions and norms, and configuration drift. Every probe returned no partial result or output. Overlapping vector validation was judged appropriate at the wrapper and corpus boundaries; no refactoring is required for approval.
- Review regeneration took 27.55 seconds at 14.08 vectors/second, with peak process RSS of 810.7 MiB including audit overhead. All 123 monitored files retained their hashes and modification times. The review changed no project files, snapshots or reports, and performed no commit or push.
- The two previously recorded low-priority Phase 2.1 follow-ups remain unchanged. Approval does not establish semantic retrieval quality or authorize persistent embedding caching.

## Development principle and planned resumption — 2026-11-26

- Prioritize simplicity. Use built-in LangChain functionality wherever practical, and introduce custom abstractions only when necessary. Maintain essential security boundaries, citation provenance and meaningful automated tests without overengineering.
- Resume on 2026-11-27 with Phase 2.3 — in-memory vector storage. It has not started; do not implement anything further or refactor today. Do not commit or push.

## Phase 2.3 in-memory vector storage — 2026-11-27

Status: implemented within the approved scope and locally verified; awaiting review/approval. No semantic retrieval, persistent storage, commit or push.

### Minimal implementation

- Added `backend/app/embeddings/indexing.py` with one construction function returning LangChain's built-in `InMemoryVectorStore` plus metrics. Added `python -m app.embeddings index`, which generates the corpus once and passes the completed result into construction. No custom store, replay embedding adapter, extra dependency, new general-purpose abstraction or unrelated refactor was introduced.
- The installed LangChain version exposes a public `store` dictionary but no `add_embeddings` insertion method. Its `add_documents` implementation calls the encoder again. Populate the built-in dictionary from the already validated vectors, then verify it through the built-in `get_by_ids` method and stored-vector comparisons. The original model remains attached to the store; neither document nor query embeddings are generated during construction.
- Store all 388 vectors under original chunk IDs, with original assembled text as `Document.page_content`. Preserve every original chunk-record field in JSON-compatible metadata, including source/license information, body/headings, IDs, original page/body spans, page numbers/labels and warnings. Separate `embedding` metadata records the approved fingerprint and snapshot/input hashes. TOC-transformed text is never substituted for original citation text.
- Check exact cardinality and uniqueness, current immutable snapshot agreement with the completed corpus, every input/source/fingerprint association and numerical vector validity. Recompute the ordered vector association digest, read all documents back and compare their original text, metadata and vectors before returning a complete store. Errors are sanitized; no partial store is returned.
- Approved configuration fingerprint remains `a04a90f66a1c237caa109dcaf3b6896f8318b7573cd0703356a89ce7b8184271`; the association digest remains `c0bafef87e449745a4461fb067b0a70ef727824841b33ebe4b7781d180f8dd3a`. Both match the approved corpus generation output.

### Corpus and resource results

- Successfully indexed **388 documents and 388 vectors**: 88 LLM Top 10, 199 AISVS and 101 Agentic Top 10. Verified all original IDs, texts, complete metadata and vector associations. Original snapshot contents, IDs and provenance are unchanged.
- **Zero duplicate embedding attempts** during construction: after generation, both encoder methods were replaced with failure sentinels. The full build/readback succeeded. Networking was also denied throughout model loading, generation and indexing, with **zero network attempts**. No semantic similarity query was executed.
- Uninstrumented construction and validation took **0.292291 seconds**. Overall process peak RSS after indexing was **845,430,784 bytes (806.3 MiB)**, the same high-water mark as generation. This is not an index-only memory measurement and does not imply zero index allocation.
- A separate `tracemalloc` run measured index-only allocations with model/vectors already present: **4,537,895 bytes (4.33 MiB) retained Python allocations** and **39,058,172 bytes (37.25 MiB) temporary peak Python allocations** during snapshot loading, construction and validation. Tracing increased measured construction time to 0.597219 seconds. It excludes pre-existing model/vector memory and is not an OS RSS delta.
- The CLI prints metrics only and releases the store when the process exits. Calling the construction function retains it in the caller's process. Only metrics summaries were written under ignored `data/embedding-index/`; no index dump, vector file or persistent cache was created.

### Tests, preservation and limitations

- **234 backend tests passed**, including all 216 previous tests and **18 focused indexing tests**, with real-model tests enabled and no skips. Full suite completed in **17.06 seconds**. New tests verify the exact built-in type, zero additional embeddings, complete text/metadata/provenance, mixed TOC/prose documents, unique/complete IDs, incorrect association fields, swapped vectors, stale snapshots, configuration mismatch, backend/readback failure and CLI success/failure output.
- No dependency or approved embedding/preprocessing changes were made. Existing extraction/chunk/model artifacts and previous reports are preserved. Generated metrics remain ignored. Documentation now distinguishes built-in storage from the still-unimplemented semantic retrieval and persistence phases.
- Direct dictionary insertion is specific to the pinned built-in schema; focused tests must continue to protect that integration on dependency upgrades. The ordinary built-in store is mutable; arbitrary caller mutation is outside the construction guarantee. No custom mutation-control layer was introduced.
- Original extraction fidelity, source redistribution, local filesystem-race and resource-isolation limitations remain. ID lookup and numerical association checks do not establish semantic retrieval quality. Await review/approval before further work; no staging, commit or push occurred.

## Phase 2.3 independent review and approval — 2026-11-27

- Focused independent review found no approval blockers, no critical/high/medium-severity findings and no new low-priority findings. Human approval received for Phase 2.3.
- Verified all 388 documents/vectors and unique original IDs, exact associations and configuration fingerprints, complete original metadata, 609 body-span round trips and unchanged text for all 17 TOC-preprocessed documents.
- Confirmed the exact built-in LangChain `InMemoryVectorStore`, no custom store/adapter and zero embedding calls during construction with both wrapper and backend encoding blocked. Direct dictionary insertion was judged appropriate for the pinned version, which lacks `add_embeddings`.
- All 234 backend tests passed with no skips in 14.79 seconds. Review construction took 0.298 seconds. All 127 monitored files retained hashes and modification times; no files were changed, committed or pushed by the review.
- Phase 2.4 semantic retrieval is authorized using built-in similarity search and the approved embedding pipeline. No reranking, hybrid search, confidence thresholds, LLM generation, extra dependencies, commit or push is authorized.

## Phase 2.4 semantic retrieval — 2026-11-27

Status: implemented within the approved scope and locally verified; awaiting review/approval. No commit or push.

### Implementation

- Added `retrieval.py` with one retrieval function and a small question loop. Use LangChain's built-in `InMemoryVectorStore.similarity_search_with_score` for cosine scoring/ranking; no custom similarity algorithm, reranking, hybrid search, confidence threshold, LLM generation, extra dependency or storage abstraction was added.
- Accept a natural-language question and default to five results, with integer k restricted to 1–20. Existing query preparation includes the BGE instruction exactly once, existing input validation, exact special/prefix token counting and the actual-model-input guard. Queries above 512 tokens are rejected before search; invalid queries and k never generate a query vector.
- Check index/model configuration fingerprint compatibility before search and again before returning. Results retain built-in rank order, finite raw cosine scores, original chunk IDs/text and complete original citation metadata. Deep-copy returned metadata to prevent accidental index mutation. Invalid backend output and unexpected errors fail with sanitized codes, without partial results or query/source leakage.
- Added `python -m app.embeddings query [--k 1..20]`. Load the model, generate the corpus and build the index once per session; all subsequent questions reuse that same store. A ready message precedes responses. Invalid questions print an error and keep the session open; `/exit` or EOF ends it. Questions are not automatically saved or echoed in application output. Results are local evidence candidates, not generated answers.

### Representative questions and results

Seven realistic questions reused one 388-document index. Setup took **33.039 seconds**, including model load and corpus generation; index construction within setup took 0.305 seconds. Document embedding was disabled after setup to detect accidental re-embedding. All seven calls returned five results and attempted no network operations.

Query latency includes validation, query embedding, built-in cosine search and result preparation, excluding setup and terminal serialization. Observed **minimum 30.30 ms, median 31.80 ms, mean 33.34 ms, maximum 37.76 ms**; these are seven illustrative measurements, not a performance guarantee.

- Q1: How can I defend a RAG application against indirect prompt injection hidden in retrieved documents? (33.99 ms).
- Q2: How should I validate and sanitize LLM output before passing it to a shell or database? (37.38 ms).
- Q3: What controls prevent an AI agent from abusing tools with excessive privileges? (37.76 ms).
- Q4: How can I protect the integrity and provenance of training data and model artifacts? (30.49 ms).
- Q5: How should MCP servers authenticate clients and enforce tool authorization? (31.80 ms).
- Q6: How can I isolate tenants and enforce access controls in a shared vector database? (31.69 ms).
- Q7: How can I stop an agent that enters an uncontrolled loop or causes cascading failures? (30.30 ms).

All ranks below are the unmodified built-in order. Pages are original 1-based PDF page numbers; chunk IDs are abbreviated here, with full IDs, original text and metadata retained in the ignored local report.

| Question | Rank | Source | Chunk ID prefix | PDF pages | Cosine score |
| --- | ---: | --- | --- | --- | ---: |
| Q1 | 1 | owasp-aisvs | `a36af51fa404` | 63, 64 | 0.8003 |
| Q1 | 2 | owasp-llm-top10 | `9e5af2d0dd45` | 34, 35 | 0.7848 |
| Q1 | 3 | owasp-llm-top10 | `fb43434a05a6` | 33 | 0.7777 |
| Q1 | 4 | owasp-aisvs | `a3df3167c023` | 49 | 0.7665 |
| Q1 | 5 | owasp-llm-top10 | `a4d399a0c57a` | 9 | 0.7625 |
| Q2 | 1 | owasp-llm-top10 | `092f7b228975` | 23 | 0.7959 |
| Q2 | 2 | owasp-llm-top10 | `107df3293150` | 24 | 0.7927 |
| Q2 | 3 | owasp-llm-top10 | `6deacef04f73` | 23, 24 | 0.7848 |
| Q2 | 4 | owasp-llm-top10 | `9816dc37cf70` | 24, 25 | 0.7802 |
| Q2 | 5 | owasp-llm-top10 | `1bf48c974a73` | 24, 25 | 0.7535 |
| Q3 | 1 | owasp-agentic-top10 | `3d55827bcf09` | 13 | 0.7496 |
| Q3 | 2 | owasp-agentic-top10 | `9f86ef393cf2` | 15, 16 | 0.7351 |
| Q3 | 3 | owasp-aisvs | `b42715976d1e` | 55 | 0.7339 |
| Q3 | 4 | owasp-agentic-top10 | `64ef73083ecb` | 16 | 0.7324 |
| Q3 | 5 | owasp-agentic-top10 | `6c4a17b3ac37` | 18 | 0.7284 |
| Q4 | 1 | owasp-aisvs | `c6456a971f44` | 14 | 0.7974 |
| Q4 | 2 | owasp-llm-top10 | `b1e5e9e2626f` | 34 | 0.7688 |
| Q4 | 3 | owasp-llm-top10 | `411378df2f78` | 21 | 0.7678 |
| Q4 | 4 | owasp-aisvs | `b4dd3b127d5f` | 40 | 0.7668 |
| Q4 | 5 | owasp-aisvs | `98331c735071` | 57 | 0.7647 |
| Q5 | 1 | owasp-aisvs | `5a1445a3bb37` | 33 | 0.8328 |
| Q5 | 2 | owasp-aisvs | `f8315e187051` | 33, 34 | 0.8055 |
| Q5 | 3 | owasp-aisvs | `33e37bce45fb` | 54 | 0.7756 |
| Q5 | 4 | owasp-aisvs | `7a5e1bf427b9` | 55 | 0.7743 |
| Q5 | 5 | owasp-aisvs | `50e88d4fcccd` | 34, 35 | 0.7547 |
| Q6 | 1 | owasp-aisvs | `ffdb0da39aa7` | 23 | 0.7737 |
| Q6 | 2 | owasp-llm-top10 | `b1e5e9e2626f` | 34 | 0.7568 |
| Q6 | 3 | owasp-aisvs | `0f53242cb5ab` | 55, 56 | 0.7550 |
| Q6 | 4 | owasp-aisvs | `86645f8de5c2` | 27 | 0.7433 |
| Q6 | 5 | owasp-aisvs | `a36af51fa404` | 63, 64 | 0.7139 |
| Q7 | 1 | owasp-agentic-top10 | `376285a2be23` | 31, 32 | 0.7628 |
| Q7 | 2 | owasp-agentic-top10 | `bd42cd17b40d` | 31 | 0.7470 |
| Q7 | 3 | owasp-agentic-top10 | `b87f21f3213d` | 32 | 0.7390 |
| Q7 | 4 | owasp-agentic-top10 | `f1310b327f7f` | 33 | 0.7203 |
| Q7 | 5 | owasp-agentic-top10 | `6b3ea07924c1` | 32, 33 | 0.7161 |

- Observed on-topic top results: RAG memory/embedding security for Q1; LLM05 improper output handling for Q2; ASI02 tool misuse for Q3; AISVS training-data origin/security controls 1.1.1–1.1.5 for Q4; MCP authentication/authorization controls 10.2.1–10.2.8 for Q5; tenant-isolation controls 5.3.1–5.3.2 for Q6; ASI08 cascading failures for Q7.
- Limitations are visible rather than hidden by ranking rules: Q1 includes glossary/attack-scenario material, Q3 includes references and related privilege-abuse text, and the multi-topic Q7 is dominated by cascading-failure sections rather than separate loop-budget controls. These examples are not a labeled held-out relevance evaluation, do not establish all requested controls are covered and do not demonstrate security-advisor accuracy. Cosine values are not confidence scores.
- Full five-result responses, original texts, complete provenance and measured latencies are retained only in ignored `data/retrieval/examples.json`. These explicit local test questions contain no private user data. No query-history feature or persistent vector cache was added.

### Tests and preservation

- **262 backend tests passed**, including all 234 previous cases and **28 focused retrieval tests**, with real-model tests enabled and no skips. Full run: **15.90 seconds**.
- New tests exercise built-in cosine ordering and scores (including zero/negative scores without threshold filtering), default/bounded k, invalid types/empty/oversized queries, exact token overflow, empty/incompatible indices, configuration drift, malformed results, sanitized backend failures, original provenance and independent returned metadata.
- CLI tests verify one model load/generation/index build across multiple questions and an invalid question; invalid `--k` is rejected before loading the model, and EOF is clean. The actual-model integration regression observes the prepared query sent to LangChain, confirms the instruction is applied once, retrieves original evidence and rejects an oversized prefixed query before inference.
- Existing chunk/model/index artifacts and all source snapshots are unchanged. No dependencies or approved embedding/index-construction logic were changed. Updated README, system design, implementation plan and security/evaluation documentation. No staging, commit or push.
- Await review/approval before further work. Retrieval relevance remains exploratory; persistent storage, formal retrieval evaluation and LLM answer generation require their separately authorized scope.

### Phase 2.4 independent review and approval — 2026-11-27

- Independent review found no approval blockers or unnecessary complexity requiring changes. Verified built-in cosine search, query preparation/token validation/k bounds, ordering/scores, original text/provenance, fingerprint checks, offline operation, reusable index and sanitized failures without partial results.
- Review suite: **262 tests passed in 15.22 seconds**, no skips. Instrumented CLI verification built the 388-chunk index once, made no further document embedding calls or network attempts, and checked 31 results across four successful queries plus two rejected queries. Review observed 31.36–37.11 ms query latency.
- User approved Phase 2.4 and authorized Phase 2.5. The existing simplicity principle remains: prefer built-in LangChain functionality and introduce custom abstractions only when necessary, retaining essential security, provenance and testing.

### Phase 2.5 — Retrieval evaluation implementation and initial baseline

**Implementation and frozen judgments**

- Added `backend/evaluation/retrieval-v1.json`: 40 original natural-language questions, ten per approved document and ten unsupported/out-of-scope cases. LLM and Agentic questions cover all ten risks; AISVS questions cover chapters 1–10. Expected facts were paraphrased from inspected source content before evaluation queries ran, with no copied source paragraphs in public labels.
- Fixed the split before evaluation: odd numbered cases within each category are development, even numbered cases held out. Each split has 15 supported and five unsupported questions. Related topics were explored in Phase 2.4, so this is a new-formulation held-out split, not a claim of historically unseen topics or an externally authored benchmark.
- Dataset SHA-256, frozen before model loading/search: `588bda13f480d1cdb25366be2f093bf6b7130191c873d5604e6cadd16db9fb68`. The same identity appears in the report and regression test. No labels, questions, split, model settings or retrieval behavior were amended after results were observed.
- Labels contain 42 expected evidence groups, pinned source/version/document/extraction identities, exact normalized-page half-open character spans and span hashes. All chunks containing the complete cited anchor belong to its group; two groups have two equivalent overlapping chunks (`llm-06-g2`, `agentic-07-g1`). Such duplicates earn recall credit once. Some questions require multiple distinct facts even when a single chunk supplies them.
- Added `app.embeddings.evaluation`, a small Python module using the unchanged retrieval pipeline and existing dependencies. It validates all labels and complete overlap memberships against separately loaded validated snapshots before model loading, builds one approved corpus/index, and evaluates k=5 once per question. It emits a complete JSON report or a sanitized failure object, without partial question output, vectors or source paragraphs. The output includes dataset/configuration/snapshot identities and per-question IDs, ranks, scores and citation spans. No framework, custom similarity, reranking, filtering, threshold, abstention, persistent embedding cache or LLM generation was introduced.
- Supported metrics are macro averages over supported questions only. Hit@k credits any expected group in the first k positions; Recall@5 measures the fraction of expected groups covered; MRR@5 uses the first relevant rank, with zero for a miss. All returned results, including unsupported ones, count toward provenance integrity. Invalid provenance receives no relevance credit and retains its original rank position. P95 latency uses nearest rank.

**Initial results**

| Split | Supported n | Hit@1 | Hit@3 | Hit@5 | Recall@5 | MRR@5 | Provenance, including unsupported |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | 15 | 46.67% | 73.33% | 80.00% | 80.00% | 0.5944 | 100/100 (100%) |
| Held out | 15 | 40.00% | 93.33% | 93.33% | 93.33% | 0.6333 | 100/100 (100%) |
| All | 30 | 43.33% | 83.33% | 86.67% | 86.67% | 0.6139 | 200/200 (100%) |

- Held-out **Hit@5 ≥90% passed**: 14/15. **MRR@5 ≥0.75 failed**: 0.6333. **100% provenance integrity passed**. These are the frozen passage-label results, with the annotation caveat below; no adjusted held-out result is claimed.
- Held-out first relevant ranks: six at rank 1, five at rank 2, three at rank 3 and one miss. The aggregate MRR shortfall reflects delayed ranking as well as the miss. AISVS held-out MRR is 0.3667, compared with LLM 0.6667 and Agentic 0.8667. All three values use five supported questions per source, so differences are descriptive, not a reliable model comparison.

| Source | Development first relevant rank (question → rank) | Held-out first relevant rank (question → rank) |
| --- | --- | --- |
| LLM | 01 → miss; 03 → 1; 05 → 1; 07 → 2; 09 → 1 | 02 → 2; 04 → 1; 06 → 3; 08 → 1; 10 → 2 |
| AISVS | 01 → 3; 03 → miss; 05 → miss; 07 → 1; 09 → 4 | 02 → 3; 04 → 2; 06 → miss; 08 → 2; 10 → 2 |
| Agentic | 01 → 2; 03 → 3; 05 → 1; 07 → 1; 09 → 1 | 02 → 1; 04 → 3; 06 → 1; 08 → 1; 10 → 1 |

**Missed questions and likely causes (inspection only, no new retrieval runs)**

| ID / split | Question | Expected source citation | Observed issue / likely cause |
| --- | --- | --- | --- |
| `llm-01` / development | How does the OWASP LLM Top 10 recommend separating external material and approving privileged operations to reduce prompt injection? | LLM 2025 PDF p9, characters [359,631), chunk `4a41de37de3a` | Top result `8a718e2ed8d0` (p28) concerns related excessive-agency authorization; other results include Agentic context, TOC and front matter. Combined topics and document-name wording appear to compete with the specific mitigation passage. |
| `aisvs-03` / development | When must AISVS model artifact signatures be checked? | AISVS PDF p18, [627,727), chunk `e5e40585835a`, requirement 3.1.3 | Top result `446b81f721fd` is mixed TOC/front matter; other hits concern AI-generated artifact provenance or general integrity rather than both model admission and load-time checking. Short, standard-named question and related integrity vocabulary likely dilute the specific timing requirement. |
| `aisvs-05` / development | Whose authorization must AISVS retrieval and assembly stages enforce rather than relying only on a service account? | AISVS PDF p22, [1144,1370), chunk `09a848cd571c`, requirement 5.2.2 | Front matter outranks the canonical requirement, but rank 4 `b42715976d1e` (p55, AD.2) restates the expected end-user authorization fact. This is a possible annotation false negative: useful equivalent evidence outside the frozen passage group. |
| `aisvs-06` / held out | What should happen if an AISVS AI bill of materials is missing component metadata? | AISVS PDF p24, [1272,1371), chunk `50c6b994d58b`, requirement 6.2.3 | Generic Agentic BOM explanation ranks first. Rank 3 `6f76a353d72a` (pp61–62, AD.12) restates the expected build-failing completeness control. This is also a possible annotation false negative, rather than evidence that no useful answer was retrieved. |

- Labels intentionally target selected supporting passages and complete overlapping copies, not every non-overlapping equivalent statement across the corpus. The two appendix restatements expose incomplete judgment coverage. Preserve this baseline and obtain independent annotation review before any future dataset revision; do not relabel held-out outputs to improve scores or claim the resulting score as untouched held-out evidence. No retrieval optimization is justified or implemented from these held-out results.
- Likely causes above are hypotheses from the returned documents, not controlled experiments. The small source-first benchmark and known prior topic exposure limit broad claims about reliability. Provenance correctness does not establish semantic relevance or full extraction fidelity.

**Unsupported behavior, latency and resources**

- All **10/10 unsupported questions returned five neighbors** (50 results; no empty responses), including unrelated topics and unavailable organization-specific facts/configuration. There is no current abstention/answerability mechanism. Unsupported cases are excluded from Hit/Recall/MRR, not assigned an arbitrary relevance success or confidence threshold.
- Unsupported top-1 cosine range: **0.4563–0.7824**. The highest belongs to `unsupported-08`, asking whether the running application meets every AISVS requirement; standards-related content cannot establish actual application compliance. High cosine similarity is not evidence sufficiency and no answer/refusal accuracy is measured because no LLM answer is generated.
- All 40 queries: **30.17–40.45 ms**, median **33.79 ms**, mean **34.45 ms**, P95 **39.77 ms**. Held-out queries: median **33.71 ms**, P95 **39.16 ms**. Each query was measured once; timings include query validation, embedding, built-in search and response preparation, excluding evaluation bookkeeping and serialization. These are observational local timings, not a controlled load benchmark; the backend suite also ran during part of setup.
- Setup (model/corpus/index): **37.79 seconds**. Process peak RSS: **817.64 MiB** (857,358,336 bytes), observational rather than an enforced bound. Configuration fingerprint remains `a04a90f66a1c237caa109dcaf3b6896f8318b7573cd0703356a89ce7b8184271`.
- Instrumented from before model loading: **zero socket/DNS attempts**, exactly **one corpus generation and one index build**, **zero document embedding calls after generation**. All 388 vectors remain memory-only. Full per-question metrics and citation coordinates are in ignored `data/retrieval/evaluation-v1.json`; the report includes instrumented counters and pinned snapshot/configuration identities.

**Tests and scope**

- **286 backend tests passed in 14.72 seconds**, with real-model tests enabled and no skips. This includes all 262 prior tests and **24 focused evaluator cases**: hand-calculated grouped metrics and rank positions, unsupported/split separation, provenance corruption, exact label hashes/spans/identities, stale/incomplete equivalent sets, dataset freeze identity, validation before inference and sanitized all-or-nothing CLI output.
- Hash verification confirmed all **60 existing processed snapshot files** and **29 existing pipeline/model files** unchanged. An independent calculation from the saved rankings matched both splits' aggregate metrics, and the frozen dataset hash was unchanged. Generated reports remain Git-ignored; original questions, paraphrased expected facts and citation hashes/coordinates contain no copied source paragraphs or personal paths. No dependency, retrieval optimization, architecture change, staging, commit or push.
- Updated README, implementation plan, system design, security/evaluation documentation and benchmark documentation. Await independent review. The MRR target and incomplete alternative-evidence labels remain explicit unresolved evaluation issues; later phases are not automatically authorized.

### Phase 2.5 independent review, approval and accepted limitations — 2026-11-27

- Focused independent review found no critical/high findings or implementation blockers. It verified the 40-question composition, balanced development/held-out split, frozen dataset hash, exact source spans/hashes and complete overlapping-chunk memberships. No labeled chunk IDs are shared across splits. The existing caveat remains: related topics were previously explored and this is an internally authored benchmark, not an external blind test.
- Independent recalculation matched the per-question relevance metrics, aggregate metrics and latency summaries. All 200 saved citation mappings matched validated source records. A fresh offline run reproduced all **200 ranked chunk associations and every cosine score exactly**, with identical dataset, embedding configuration, snapshots, association digest and metrics; zero network attempts occurred. Original benchmark output was not overwritten.
- **286 backend tests passed in 15.50 seconds**, with real-model tests enabled and no skips. All 135 monitored files retained their hashes and modification times during review. No unnecessary complexity requiring refactoring was found.
- **Medium, nonblocking evaluation limitation — incomplete equivalent-evidence annotations.** Review confirmed the two disputed passages provide genuinely equivalent evidence, not merely related wording. `aisvs-05` rank 4, chunk `b42715976d1e`, AISVS PDF p55 [342,456), restates end-user authorization at each retrieval/assembly stage rather than the service account alone and cites C5.2.2. `aisvs-06` rank 3, chunk `6f76a353d72a`, p62 [457,539), states that BOM completeness checks fail the build when component metadata is missing and cites C6.2.3. Both are annotation false negatives under the selected-passage labels.
- The same limitation affects ranking metrics beyond the two misses: `aisvs-08` rank 1, AD.15 on PDF p64, gives both expired-vector exclusion and retained-but-unretrievable quarantined content; `aisvs-10` rank 1, AD.1 on p54, gives the required token claims and prohibition on token passthrough. These equivalent passages are not credited at rank 1 by the frozen labels. MRR is calculated correctly for the selected passages but is narrower than semantic evidence retrieval; no corrected score or target pass is inferred.
- **Genuine retrieval misses remain:** `llm-01` does not retrieve evidence supplying both external-content separation and privileged-operation approval. `aisvs-03` returns related artifact-integrity material without establishing both deployment-admission and model-load signature verification. Front matter and related controls compete with the required evidence. These are documented observations, not results of an optimization experiment.
- **Unsupported-query limitation confirmed:** all 10 unsupported queries return five neighbors (50 results), with top-1 cosine scores 0.4563–0.7824. The retriever has no answerability/abstention mechanism. In particular, standards-related content cannot establish whether the running application complies with AISVS. These cases do not demonstrate answer or refusal accuracy; insufficient-evidence handling remains planned Phase 3 work.
- User approved Phase 2.5 as a **reproducible retrieval baseline for local development** and explicitly accepted **MRR@5 0.6333 versus the 0.75 target as an MVP limitation**. The target remains unmet, not waived into a passing measurement. Hit@5 93.33% and provenance integrity 100% meet their held-out targets. This acceptance permits the completed Phase 2 baseline to stand without retrieval changes; further implementation still requires its own instruction.
- Preserve dataset SHA-256 `588bda13f480d1cdb25366be2f093bf6b7130191c873d5604e6cadd16db9fb68`, the original split, labels and `data/retrieval/evaluation-v1.json`. No post-review relabeling, rescoring or adjusted held-out result is authorized. **Defer retrieval optimization until end-to-end RAG evaluation demonstrates a need**, and do not represent already-inspected held-out cases as fresh blind evidence for later tuning.

### Final Phase 2 implementation status

| Step | Approved local implementation | Recorded measurements |
| --- | --- | --- |
| 2.1 — Local embeddings | Pinned BGE-small-en-v1.5, CPU/FP32, batch 8, exact token guard and source-bound TOC-only embedding views | 388/388 inputs fit; maximum 495 tokens; zero overflows. Dependency installation increase 793.6 MiB logical size; model payload 128.3 MiB. Original chunks unchanged. |
| 2.2 — Corpus generation | Complete, validated in-memory generation; finite/nonzero normalized vectors and fingerprint/input associations | 388 vectors × 384 dimensions; 27.5 s generation, 14.11 vectors/s; primary peak RSS 800.7 MiB. |
| 2.3 — In-memory storage | Built-in LangChain store, original IDs/text/metadata/provenance, no duplicate embedding generation | 388 documents/vectors; 0.292 s index construction/validation; 4.33 MiB retained and 37.25 MiB peak traced Python allocations; process peak RSS 806.3 MiB. |
| 2.4 — Semantic retrieval | Built-in cosine search; default k=5, bounded 1–20; query guards and one reusable index per CLI session | Seven exploratory questions: 30.30–37.76 ms query latency, median 31.80 ms. Independent review found no approval blockers. |
| 2.5 — Retrieval evaluation | Frozen JSON dataset and lightweight runner; independently reproduced offline; accepted baseline limitations | Held-out Hit@1 40%, Hit@3/5 and Recall@5 93.33%, MRR@5 0.6333, provenance 100%. Forty-query median 33.79 ms, P95 39.77 ms; setup 37.79 s; peak RSS 817.64 MiB. |

- All five steps passed independent review and are approved for local development. Measurements come from their recorded runs, not a newly combined performance test; RSS values are observational process high-water marks rather than hard memory guarantees. The latest independent review suite has 286 passing tests. No provider/API inference cost is introduced by Phase 2.
- Essential boundaries remain: exact token validation and overflow rejection, offline pinned local inference, all-or-nothing failures, original text/IDs/citation spans, configuration/input hashes, unique associations and focused regression tests. Prefer built-in LangChain functionality; add custom abstractions only when necessary.
- Remaining limitations include incomplete semantic evidence judgments, real retrieval misses, the accepted MRR shortfall, lack of answerability/abstention, extraction fidelity and public source-redistribution restrictions. Existing local filesystem-race/resource-isolation caveats remain. The earlier low-priority preflight CLI exit/publication-failure coverage follow-up remains open; private-client/tokenization coupling and direct built-in store dictionary insertion remain dependency-upgrade test obligations.
- Vectors/index remain memory-only; persistent storage, embedding caching, RAG, LLM answer generation and a question-answering API remain unimplemented. Retrieval measurements do not establish security-advisor accuracy, compliance, prompt-injection resistance or safe generated answers.
- This closeout changes documentation only. Dataset, original benchmark results, source/model artifacts, code and dependencies are preserved. No implementation, refactoring, staging, commit or push.
- **Learning session complete:** the user confirmed completion after the practical code walkthrough of LangChain, BGE, tokenization/TOC views, generation, storage, retrieval, evaluation and security. The final Phase 2 commit is now authorized; no Phase 3 implementation or push is authorized.

### Final Phase 2 commit preparation — 2026-11-27

- User confirmed the complete Phase 2 learning session is finished and authorized the final commit `feat(retrieval): implement local embeddings and semantic search`. Phase 3 work and pushing remain unauthorized.
- Reviewed the intended 27-file Phase 2 change set: embedding/acquisition/preprocessing/generation/index/retrieval/evaluation modules, model/policy hash metadata, pinned dependency files, six test modules, the authored frozen benchmark and documentation. Public-content checks found no secrets, personal machine paths, binary artifacts or long verbatim source passages. Downloaded model files, source documents, extraction/chunk snapshots and generated reports remain excluded from the commit.
- Final complete backend suite: **286 passed in 16.07 seconds**, with real-model tests enabled and no skips. Existing approvals, original measurements, annotation limitations, genuine misses, unsupported-query behavior and acceptance of the unmet MRR target remain recorded above. Dataset and original benchmark results are preserved; optimization remains deferred until end-to-end RAG evaluation demonstrates a need.

## Progress tracking

After each implementation task, record:

- Completed changes.
- Technical decisions.
- Test results.
- Limitations and unresolved issues.
- Next task.
