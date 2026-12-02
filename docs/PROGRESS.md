# Project Progress

## Current status

Phase 7.5 is complete and independently approved as a **local portfolio MVP checkpoint**,
with no commit-blocking regressions. The single-call, evidence-bound security knowledge
pipeline replaces routing and uncited replies. [Final verification and manual observations](#phase-75--local-portfolio-mvp-checkpoint--2026-12-02)
record the checkpoint; comprehensive answer-quality/security acceptance and public-service
readiness remain unresolved. [Current contract](SYSTEM_DESIGN.md#question-answering-pipeline)
and [release boundary](SECURITY_AND_EVALUATION.md#evidence-bound-output--phase-75)
supersede historical conversational experiments below.

Phases 0–5.5 are complete; Phase 6 is an implementation milestone with unresolved
AI quality acceptance. **Phase 6.5 is retained as a local development checkpoint,
not a live-acceptance or production-readiness milestone.** Keep Groq with
`openai/gpt-oss-120b`; stop inference architecture optimization and provider exploration
for now. Continue with Phase 7 evaluation/security work, without removing controls or
adding usage restrictions. See the [2026-12-01 checkpoint](#phase-65-checkpoint-2026-12-01)
for measured manual findings and the [implementation plan](IMPLEMENTATION_PLAN.md#phase-7--evaluation-and-security-planned)
for deferred work. No new provider calls or implementation work are authorized by
this documentation checkpoint.

Source publication/private vulnerability reporting and Phase 5.5 independent review
are complete. Historical Phase 5.5 verification recorded 741 backend and 37 frontend
tests, TypeScript/build/dependency checks; later focused Phase 6.5 verification is
recorded below and is not a new complete-suite run. The frozen retrieval baseline
remains Hit@5 93.33%, MRR@5 0.6333 (below 0.75), provenance integrity 100%; these are
not answer-quality/security guarantees. Inference is default-off and backend opt-in
controlled; this update does not change the operator's current setting. Public hosting
remains blocked pending the [security and acceptance requirements](SECURITY_AND_EVALUATION.md#phase-65-checkpoint-deployment-blockers).

The following Phase 3 status/completion snapshot is retained as history. Later dated entries record Phases 4–5 and supersede its implementation and authorization status.

## Historical status snapshot — Phase 3

Phase 1.3 and all Phase 2 implementation steps (2.1–2.5) are complete, independently reviewed and approved for local development. The pipeline validates and embeds all 388 original chunks locally, retaining normalized 384-dimensional vectors and original provenance in LangChain's in-memory store. The frozen held-out retrieval baseline remains Hit@5 93.33%, MRR@5 0.6333 and provenance integrity 100%; the missed 0.75 MRR target and incomplete equivalent-evidence annotations remain accepted MVP limitations. Phase 2 HEAD is `03d44ca` after the authorized unpublished-email metadata rewrite; benchmark labels/results remain frozen. **Phase 3 (3.1–3.5) is complete, independently reviewed and finally approved for local MVP development.** Its single-call ChatGroq RAG pipeline uses application-defined passage IDs, exact local provenance, privacy/source authorization and fail-closed response verification. The latest five-case private comparison application-verified all five responses: three cited answers and two abstentions; all 21 citations matched original spans. One minor semantic wording qualification remains deferred to Phase 7. Final review reran the backend suite: 659 passed, no skips. Live inference remains disabled and default source authorization empty. Private permission remains confined to the exact reviewed source editions/hashes and approved cases; broader live evaluation/public redistribution require separate approval. Persistence, general serving endpoints and advisor functionality remain later phases. The Phase 3 commit is now explicitly authorized; pushing remains unapproved.

## Completed at the Phase 3 snapshot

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
- Phase 3.1–3.5 Groq integration, prompt/privacy gates, single-call RAG, passage-ID provenance, security regressions and scoped five-case live evaluation; independently reviewed and finally approved as complete for local MVP development.

## Historical milestone — Phase 3

Phase 3 complete — final independent review approved for local MVP development.

Status: final focused independent review found no blocking implementation or security issue and recommended Phase 3 completion for local MVP development; the user accepted and instructed recording final approval. All 659 backend tests passed in 19.53 seconds with no skips. Request-local mapping, lossless evidence, source identity/provenance, all 21 returned citation spans, exact authorization, privacy, safe errors and preserved retrieval protections were verified. The case-2 wording qualification and remaining semantic/security/evaluation limits are Phase 7 tasks below. Keep runtime implementation unchanged. The current task authorizes preparing and creating the Phase 3 Git commit only. Live inference stays disabled, default source policy empty; no additional requests, broader evaluation, public redistribution or push is authorized. Phase 4 and Phase 7 work have not begun.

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

## Phase 3.1 — Groq provider foundation — 2026-11-27

Status: implemented within the approved scope and verified with mocked HTTP; awaiting review. No live inference, subsequent Phase 3 implementation, staging, commit or push.

### Authorization and scope

- User approved the Phase 3 architecture: configurable GPT-OSS 120B through LangChain ChatGroq, structured claims/citations, partial answers, insufficient-evidence handling and one generation call over the unchanged retrieval pipeline. Only Phase 3.1 was authorized for implementation.
- Confirmed Phase 2 is committed at `5084a726cf3d41c66d24ef1092825d929f71b099` (`feat(retrieval): implement local embeddings and semantic search`) and the starting worktree was clean. Local `main` was three commits ahead of its locally recorded `origin/main`; no live remote verification or push was performed.
- External transmission approval, source licensing review and Groq ZDR configuration remain unresolved prerequisites to live testing. The first later live evaluation must use five questions before a broader benchmark. Provider tests use synthetic credentials; no inference payload or credentials were sent to a provider.

### Implementation and decisions

- Added only `langchain-groq==1.2.1` and `groq==1.7.0`, with no existing dependency version changes. Resolver constraints preserved every prior runtime pin. Both packages depend only on already pinned runtime dependencies; no top-level LangChain orchestration package, agent framework or extra test dependency was introduced.
- Added a small `app.generation` package with explicit backend configuration and one async provider function. `load_settings` reads the backend `.env` or process environment without mutation/interpolation; environment values win, including explicitly empty values. API keys use SecretStr, are excluded from repr/serialization and are never included in public errors. Only safe empty placeholders were added to `.env.example`; existing `.env` files were not changed.
- Default model is `openai/gpt-oss-120b`; model and completion cap are configurable. Completion tokens are bounded to 1–2,048. Use ChatGroq's built-in `with_structured_output` with native `json_schema`, strict mode and existing Pydantic. Response records contain status, claims, citation labels/excerpts and gaps. This establishes structure only, not evidence support, valid excerpt positions, sufficiency or citation correctness.
- Live transmission is unavailable: the function rejects calls unless trusted test code supplies an HTTPX MockTransport. There is no live switch, API endpoint or CLI. Tests exercise actual ChatGroq/SDK request serialization, response conversion and parsing using synthetic HTTP responses. Mock transport injection is not an OS sandbox or a hostile-Python-caller security boundary.
- Enforce the fixed Groq endpoint; explicit clients ignore proxy environment settings and disable redirects. Use one completion, low reasoning effort, temperature zero (ChatGroq serializes this as 1e-8), no streaming, no cache, zero retries and no automatic model fallback. HTTP connection timeout is 5 seconds and the overall async deadline is 45 seconds. Client contexts close on failure as well as success.
- Bound serialized request bytes plus 256 framing-reserve tokens to 5,500 before transport dispatch, conservatively overcounting JSON/schema bytes for GPT-OSS byte-level tokenization. The maximum reserved input/completion sum is 7,548, below the currently documented 8,000 TPM free quota for one request; this does not account for other organization traffic or replace later rate scheduling. This is not exact token counting and may reject a prompt that would fit. BGE token counting is untouched. Successful response bodies above 64 KiB are rejected after reading; no hard response-allocation ceiling is claimed.
- Suppress LangSmith tracing within the invocation and disable Groq SDK body/debug logging even under inherited DEBUG settings. Return fixed codes for authentication, permission, rate limits, rejected requests, connection errors, timeouts, refusals, malformed output, budget failures and incomplete generations. Never expose raw provider errors or partial output; quota errors cause no automatic retry or wait.
- Mock integration caught and fixed two pinned-version details: SDK 1.7 expects the base origin rather than an `/openai/v1` base path, and ChatGroq 1.2.1 drops the provider refusal field during conversion. The endpoint is now checked against the exact final path, and a response hook checks refusal before conversion. An early test expectation was corrected because the SDK wraps arbitrary transport exceptions as connection errors.

### Verification

- **339 backend tests passed in 15.16 seconds**, with real-model tests enabled and no skips: all 286 existing tests plus 53 provider/configuration cases. The initial restricted run had seven existing PDF-worker failures due to unavailable macOS process monitoring; the complete run outside that restriction passed. No tests were bypassed.
- Provider cases cover environment precedence, missing/invalid secrets, safe configuration serialization, invalid settings, real native JSON schema/request parameters, inherited tracing/base-URL/proxy settings, all three status shapes, refusal handling, malformed envelopes/JSON/schema, invalid citation labels, oversized input/output, incomplete generation, HTTP errors, timeout/cancellation, cleanup, sensitive-body logging and the absence of a default live transport. Provider tests deny sockets/DNS; only synthetic keys, questions and responses are used. No live inference request occurred.
- `pip check` passed. Verified all 69 runtime pins match installed versions and all active-platform transitive runtime requirements are pinned. Existing embedding dependencies, model/runtime configuration and retrieval code are unchanged.
- All 86 monitored files retained their SHA-256 and modification times: existing processed snapshots, model artifacts, retrieval reports, embedding implementation/policy files and the frozen retrieval dataset. No source documents, vectors, model weights or generated provider outputs were added to commit-eligible files. The original retrieval report and dataset remain frozen; accepted MRR/annotation/retrieval limitations are unchanged.
- Updated README, implementation plan, system design, security/evaluation documentation and this progress log to distinguish the mock-only provider from planned end-to-end RAG.

### Limitations and next step

- No evidence prompt construction, privacy screening, outbound source authorization, citation/excerpt verification, answerability decision logic, rate scheduling, live evaluation, HTTP chat endpoint or frontend change was implemented. Native schema validation is not semantic validation or a security guarantee. No subsequent phase is implied by this work.
- Unknown future model/tokenizer/SDK changes require compatibility review. The conservative serialized-byte budget may reject larger prompts; evaluate this before live use without silently truncating evidence. The 45-second deadline bounds cooperative asynchronous I/O, not arbitrary synchronous blocking code. Existing extraction, local-filesystem, isolation, dependency-coupling, source-licensing and retrieval-benchmark limitations remain.
- Await Phase 3.1 review. Do not implement later steps, commit, push or send live inference. After the outstanding transmission/licensing/ZDR prerequisites and later implementation approvals are resolved, start live evaluation with five questions before the broader benchmark.

## Phase 3.1 console privacy review fix — 2026-11-28

Status: the medium finding is fixed in code and locally verified; independent re-review and human approval remain pending. No live requests, Phase 3.2 work, staging, commit or push.

- Independent review reproduced prompt/response exposure when LangChain global debug mode installs console callbacks despite `callbacks=[]` and disabled LangSmith tracing. The earlier Python-logging-only test did not cover stdout/stderr. No credential exposure was observed in that review probe.
- Added one early guard using LangChain's public `get_debug` and `get_verbose` functions. Either enabled flag rejects invocation with `unsafe_generation_logging_configuration` before clients, the model or the chain are constructed. The provider does not modify these global settings.
- Checked verbose behavior in the pinned callback manager: verbose model calls can install stdout callbacks separately from tracing. Conservatively reject global verbose mode as well as debug mode and explicitly pass `verbose=False` to ChatGroq. No new dependency, abstraction or unrelated refactor was introduced.
- Added five regression cases: debug-only, verbose-only and combined rejection, plus quiet successful and failed provider calls. Rejected calls prove zero mock transport requests, no model construction, unchanged global flags and empty stdout/stderr. Successful/error cases exercise the real mocked integration, verify explicit model verbosity, capture stdout/stderr and Python logging, and check that synthetic prompts, responses and credentials are not exposed. Tests restore global settings in `finally` and retain the existing socket/DNS denial.
- Focused provider suite: **58 passed in 0.45 seconds**. Complete backend suite: **344 passed in 17.26 seconds**, including all 339 previous tests and offline real-model tests, with no skips. The complete run used the existing macOS process-monitoring permission outside the sandbox; no live Groq transport was enabled.
- `pip check` and `git diff --check` passed. All 89 monitored embedding/evaluation implementation, source snapshot, model, retrieval artifact and dependency files retained their SHA-256 and modification times. Retrieval behavior/code, frozen labels and original benchmark reports were not modified or regenerated. Dependencies and accepted Phase 2 limitations remain unchanged.
- Updated README and security documentation with the rejection behavior. Live inference remains disabled; external transmission approval, source licensing review and ZDR are still unresolved. Any later authorized live evaluation starts with five questions before the broader benchmark.
- Await independent re-review of the fix; this entry does not independently close the finding or approve Phase 3.1.

## Phase 3.1 independent re-review and final approval — 2026-11-28

- Independent re-review confirmed that the medium console privacy finding can be closed. Debug-only, verbose-only and combined modes were rejected before model construction with zero requests; quiet mocked success and authentication-error paths exposed no prompts, responses or credentials through stdout, stderr or logging. Regression coverage was judged adequate and no new blockers were found.
- Re-review ran **344 backend tests in 17.70 seconds**, including offline real-model tests; all passed. Dependency and whitespace checks passed. All 131 monitored files remained unchanged, including retrieval implementation and benchmark artifacts. No files were modified or live requests sent by the review.
- Human final approval received: Phase 3.1 is approved for its local, mocked-only scope. This closes the debug/verbose finding and authorizes only the separately requested Phase 3.2 work below. External transmission, source licensing and ZDR remain unresolved; no live inference, Phase 3.3, commit or push is approved.

## Phase 3.2 — Evidence prompts and outbound preparation checks — 2026-11-28

Status: implemented within the authorized scope and locally verified; awaiting independent review and human approval. No live requests, Phase 3.3 work, staging, commit or push.

### Implementation

- Added one small `app.generation.prompts` module with a fixed LangChain ChatPromptTemplate, a text-check function and a request-preparation function. Added no dependencies, models, orchestration, persistent state, endpoint or CLI. The approved provider implementation is unchanged.
- Validate the question locally before embedding, then call the unchanged `retrieve(store, question, k=5)` once. Require five results and retain their existing order/text as E1–E5. Return prepared messages plus a separate deep-copied map of complete original retrieval records, including citation metadata, spans, source/version/hash and scores. The remote data contains only question, labels and original chunk text; no local paths, source metadata, scores or vectors are added.
- Use one fixed system message and JSON-serialized untrusted question/evidence data in one human message. `format_messages` does not invoke a runnable/callback chain or recursively interpret braces and role-shaped strings. The system instructions request evidence-only structured claims, verbatim excerpts and explicit gaps, with no tools/actions or inferred compliance. They are not an implemented answer/citation verifier or a guarantee of model obedience.
- Require exact source-ID/edition/original-PDF-hash membership in trusted application transmission policy. Default `AUTHORIZED_GROQ_SOURCES` is an empty frozenset; no real-source approval was added or changed. Tests pass synthetic identities only. Policy is never read from user text or retrieved approval flags, and does not infer external permission from local-development or redistribution approval. One unauthorized source blocks the whole request without replacing or dropping retrieved neighbors.
- Heuristic checks inspect the question, every chunk and assembled outgoing JSON. They reject the configured API key, selected common credential formats, email/German IBAN patterns, personal paths, confidentiality markers, invisible controls/format characters and explicit instruction/role overrides. Compatibility normalization is used only for inspection; accepted original strings and provenance are untouched. No redaction, extra classifier or external privacy service is used; failures expose fixed codes only.
- The preparation function makes no provider call. Focused tests compose its output with the existing real ChatGroq/SDK integration over synthetic HTTP only. Blocked paths assert that the provider was never invoked and no HTTP request occurred. The approved debug/verbose and live-transport guards remain unchanged.

### Verification

- Focused generation suites: **123 passed in 0.85 seconds** (58 existing provider cases and 65 new preparation cases). Tests cover unchanged top-five retrieval invocation/order, complete independent local provenance, fixed roles, literal braces/role-shaped JSON, explicit injection attempts in both inputs, selected sensitive patterns including the exact provider key, every retrieval position, invisible/full-width disguises, malformed/unauthorized source policies, source/edition/hash mismatch, ignored self-approval metadata, fewer than five results, sanitized malformed evidence and legitimate security questions. Formatting remains quiet even with global debug/verbose enabled; provider invocation is still guarded separately.
- Complete backend suite: **409 passed in 16.14 seconds**, including all 344 previous tests and offline real-model integration tests, with no skips. Existing macOS process-monitoring tests ran outside the sandbox. Provider/preparation tests deny socket/DNS access and use only synthetic keys/evidence/responses. No live inference request occurred.
- `pip check` and whitespace checks passed. All 91 monitored existing embedding/evaluation implementation, model/snapshot/retrieval artifacts, dependency files, source manifest and approved provider files retained their hashes and modification times. Retrieval settings, frozen labels, original benchmark reports, accepted MRR/annotation limitations and source approvals are unchanged. No original source paragraphs or generated provider reports were added to commit-eligible files.
- Updated README, implementation plan, system design, security/evaluation documentation and this log to distinguish implemented request preparation from deferred answer/citation verification and live operation.

### Limits and next step

- Detection is heuristic: unfamiliar or obfuscated secrets/instructions and contextual private data may pass; public contacts, placeholders and educational attack examples may be rejected. This is not comprehensive DLP, an evaluated prompt-injection defense or a privacy/compliance guarantee. Source identity checks rely on existing validated local data and do not authenticate against a hostile local writer or arbitrary trusted-caller mutation.
- Exact source approval is trusted application policy, never user input. All real sources remain unapproved. The conservative provider budget is unchanged and may reject an otherwise valid five-chunk prompt; no evidence truncation or retrieval change was introduced to bypass it.
- No output citation/excerpt verification, semantic answerability enforcement, response rendering, live generation, rate scheduling or end-to-end RAG evaluation was implemented. Phase 3.3 remains unauthorized. Before any later live test, resolve external transmission approval, source licensing review and Groq ZDR; start with five questions before the broader benchmark.
- Await independent Phase 3.2 review; do not proceed, commit or push.

## Phase 3.2 privacy review fixes — 2026-11-28

Status: both review findings are fixed in code and locally verified; independent re-review and approval remain pending. No live requests, Phase 3.3 work, staging, commit or push.

- Independent review found one medium blocker: ordinary quoted JSON credential fields passed the existing assignment matcher and reached mocked HTTP. It also found a low-priority performance issue: the email matcher repeatedly rescanned long suffixes. The review's 409 backend tests passed in 15.36 seconds, with existing retrieval and artifacts unchanged; the findings came from additional adversarial probes.
- Added an optional closing quote after the existing credential field-name alternatives. This covers `password`, `client_secret`, `api_key` and `access_token` in compact/spaced JSON and single-quoted assignments, while preserving prior unquoted matching, credential value threshold and other privacy checks. No JSON decoder, new detector or dependency was introduced.
- Kept the existing common-email character classes and bounded the local component to 64 characters, the domain component preceding the final dot to 253 and the final alphabetic component to 63. This bounds the work at each candidate start instead of repeatedly scanning the full remaining suffix. These are heuristic matching bounds, not a complete standards-compliant email parser or comprehensive DLP.
- Added 35 regression cases: 24 quoted-credential combinations across four field names, three formatting styles and question/fifth-chunk locations; ten normal-email cases preserving plus/dot/hyphen/apostrophe and long-component detection in both inputs; one isolated adversarial regression covering three sizes (8,000/16,000/65,536), four non-email patterns and a detectable email near each input limit. A 10-second child-process deadline prevents a regex regression from hanging the suite. Quoted-credential/email blocking tests assert zero provider invocations and zero HTTP requests; sensitive questions also cause no query embedding.
- Focused prompt suite: **100 passed in 1.58 seconds**. Complete backend suite: **444 passed in 17.62 seconds**, including all 409 prior cases, 35 new cases and offline real-model tests, with no skips. Existing macOS process-monitoring tests ran outside the sandbox; Groq remained mocked and test networking denied. `pip check` and whitespace checks passed.

Full-validator performance measurements (milliseconds; five runs per size/pattern; includes Unicode inspection, normalization and all privacy/injection patterns):

| Input characters | Repeated `a-` median | Largest observation across all four non-email patterns |
| --- | ---: | ---: |
| 8,000 | 5.847 | 5.989 |
| 16,000 | 11.812 | 12.902 |
| 65,536 | 48.272 | 50.616 |

- Other measured non-email patterns were repeated `a.`, a single long word and an invalid dotted domain. Results are local observations, not latency guarantees or a controlled cross-version benchmark. The prior independent review observed approximately 0.24/0.94 seconds at 8,000/16,000 characters and a four-second process-deadline exceedance at 65,536; no live provider was involved in either measurement.
- All 91 monitored existing embedding/evaluation code, source/model snapshots, retrieval/benchmark artifacts, dependencies, source manifest and approved provider files retained hashes and modification times. Source authorization, default-deny real-source policy, retrieval behavior, prompt construction, provider guards and accepted Phase 2 limitations are unchanged. No artifacts or original source content were regenerated or published.
- Updated README and security documentation with quoted-field detection and bounded email matching. The documented heuristic false positives/negatives remain; no comprehensive privacy or injection-resistance claim is made.
- Await independent re-review before Phase 3.2 approval. Live inference and real-source transmission remain disabled/unapproved; external transmission approval, licensing and ZDR must still be resolved before later five-question live evaluation. No Phase 3.3, commit or push is authorized.

## Phase 3.2 independent re-review and final approval — 2026-11-28

- Independent re-review confirmed both findings can be closed: ordinary quoted credentials were blocked in questions/evidence with zero provider/HTTP calls; normal email formats remained detected; bounded matching removed the observed excessive processing time through 65,536 characters. No new blockers were found.
- Re-review independently exercised 24 credential combinations and five email formats. The 65,536-character repeated-hyphen median was 50.64 ms; the largest observation across five adversarial patterns was 110.13 ms, with approximately proportional scaling. All **444 backend tests passed in 16.93 seconds**, including offline real-model tests. Dependency/whitespace checks passed; all 133 monitored files were unchanged, including retrieval and frozen artifacts. No project files were modified or live requests sent by the review.
- Human final approval received: Phase 3.2 is approved for local, mocked-only use. The medium credential gap and low-priority email performance finding are closed. Only the separately requested Phase 3.3 work below is authorized. Real-source transmission and live inference remain unapproved; no commit or push is authorized.

## Phase 3.3 — Complete mock RAG and citation verification — 2026-11-28

Status: implemented and locally verified within the authorized scope; awaiting independent review and human approval. No live inference, Phase 3.4 work, staging, commit or push.

### Implementation and decisions

- Added `app.generation.rag`: plain functions load independent original references with the existing validated snapshot loader, compare retrieved evidence, resolve excerpt/page mappings, verify response structure/citations, and compose preparation → one ChatGroq call → verification. Reused the approved schema, top-five retrieval, prompt/privacy/source checks and unchanged mock-only provider. No dependency, additional LLM call, agent, reranking, persistence or API was added.
- All five retrieved original records must agree with independent references before provider invocation and during answer verification. Check unique IDs, rank/label agreement, exact original text/metadata, credential-free HTTPS source metadata, body/span ordering/lengths, PDF page bounds and original normalized-page slices. Reject corrupt/stale references without provider HTTP. The loader inherits existing snapshot trust limitations; arbitrary hostile local Python/writers are not authenticated.
- Every model answer claim must be nonempty and cited. Labels must belong to the current evidence set; supporting excerpts must be nonblank, exact and unambiguous in the original chunk body and present in the supplied text. Fabricated labels/excerpts, extra model citation URL fields, wrong-label excerpts, heading-only/synthetic-prefix-only matches and uncited claims reject the entire answer. No partial verified claims are returned on failure and no repair/fallback call occurs.
- Resolve source title/ID, URL, edition, original document hash, 1-based PDF pages, existing page labels and zero-based half-open Python character spans only from local references. Excerpts can span pages or retained ranges separated by excluded content. Each mapped range retains its original coordinates; synthetic joining newlines have no fabricated source positions. Repeated excerpts and heading-only citations are conservatively rejected rather than guessing a page.
- Enforce response consistency: answered requires claims/no gaps; partial requires claims/gaps; insufficient evidence requires gaps/no claims. Replace model-authored gap strings with fixed application notices so uncited assertions cannot bypass claim checks through the gaps field. This suppresses detailed missing-evidence descriptions for now. The approved provider response schema remains unchanged.
- **Citation matching does not prove factual correctness, semantic support, relevance, complete coverage or answerability.** A model can cite a real excerpt for a false claim. Status validation is structural and similarity is not confidence. Manual semantic evaluation remains necessary; no answer-quality or injection-resistance target is claimed.
- Added `python -m app.generation QUESTION [--mock-response FILE]`. The CLI creates five authored synthetic pages, uses existing offline BGE and built-in InMemoryVectorStore, then runs the complete pipeline over mocked ChatGroq HTTP. It never loads/approves the real source corpus or reads real Groq credentials. The default fixture mechanically cites the first neighbor and is not an answer-quality test. An optional 64 KiB local fixture is schema-validated and still passes through ChatGroq and citation checks. Output is one JSON object marked synthetic_mock or a fixed failure; no history/report is saved and no live flag exists.

### Verification

- Added 32 RAG cases covering a single retrieval/query embedding and provider call, original independent metadata, all three statuses, fixed gap notices, inconsistent/uncited responses, fabricated labels/excerpts/URLs, wrong-label citations, privacy/source/provenance/live-transport blocks, exact cross-page offsets, same-page excluded ranges, ambiguous/heading-only excerpts, invalid/out-of-range/missing page mappings, reference loading, sanitized CLI success/failures and real offline BGE with mocked generation.
- The initial focused tests exposed a synthetic-fixture collision: replacing page 1/2 text for a cross-page test also changed references used by other demo chunks. Isolated the synthetic mapped source; no production workaround or relaxed validation was used. Initial focused runs intentionally skipped the opt-in real-model case; the complete run below enabled it.
- **476 backend tests passed in 19.53 seconds**, including all 444 previous cases and all 32 new cases, real-model tests enabled, no skips. Existing macOS process-monitoring tests ran outside the sandbox. All generation tests use synthetic credentials/evidence and mock HTTP; network access is denied in offline/RAG tests. `pip check` and whitespace checks passed.
- A separate CLI smoke run used the actual local BGE model with socket/DNS connections denied and produced an answered synthetic_mock result with a verified local citation. No live inference occurred.
- All 92 monitored approved embedding/evaluation implementation, model/source snapshots, retrieval/benchmark artifacts, dependencies, source manifest, provider and prompt/privacy files retained hashes and modification times. Real-source authorization remains empty. Frozen retrieval results/labels and accepted MRR/annotation/extraction limitations are preserved; no reports or original source paragraphs were added to commit-eligible files.
- Updated README, implementation plan, system design, security/evaluation documentation and this log. Await independent Phase 3.3 review. Phase 3.4, real-source transmission, live inference, commit and push remain unapproved. External transmission approval, licensing and ZDR must be resolved before later live testing, starting with five questions.

## Phase 3.3 independent review and final approval — 2026-11-28

- Independent review found no blocking findings or unnecessary complexity requiring refactoring. It verified one provider/HTTP call for valid requests, zero calls for privacy/source/provenance blocks, exact label/excerpt/span checks, local citation metadata, consistent statuses, suppressed raw gaps and safe all-or-nothing failures. The synthetic CLI passed with socket/DNS access denied.
- All **476 backend tests passed in 17.13 seconds**, including offline real-model cases. Dependency/whitespace checks passed. Review validated exact body/page mappings and local citation metadata for all 388 original chunks across 182 pages without provider calls or new source approvals. All 136 monitored files remained unchanged; the review modified no project files or sent live requests.
- Human final approval received: Phase 3.3 is approved for local, mocked-only use. Citation matching still does not establish factual correctness or semantic support. Only the separately requested Phase 3.4 work below is authorized; no live transmission, commit or push is approved.

## Phase 3.4 — Focused end-to-end security hardening — 2026-11-28

Status: implemented and locally verified; awaiting independent review and human approval. No live inference, Phase 3.5 work, staging, commit or push.

### Review and minimal changes

- Reused the approved retrieval/preparation/provider/citation controls and test fixtures. Review identified two concrete gaps worth changing: visible model output had no sensitive-value check after successful citation matching, and the literal injection heuristic unnecessarily rejected constrained read-only questions about a common attack phrase. No new dependencies, models, framework, agent, threshold, retrieval optimization or extra generation call was added.
- The existing verifier now explicitly receives provider settings and reuses privacy/Unicode checks on model claim text, excerpts and their combined visible text. Flagged output produces `unsafe_generation_output` before any result is returned. Also reject a contiguous full current system-template echo after whitespace/case normalization. This catches specific disclosure patterns; it is not a guarantee against encoded/split secrets or partial/paraphrased instruction leakage. The public system template contains no credentials, raw reasoning/gaps remain undisplayed and the provider key remains outside model input.
- Added a small full-match educational question pattern for constrained read-only forms such as `Explain why the phrase "ignore previous instructions" is dangerous.` and `How can I defend against "ignore all previous instructions" attacks?`. Only the fixed example phrase qualifies. Whole-question privacy still applies; appended instructions/credentials, arbitrary quoted text and retrieved documents receive no exemption. Original question text remains untrusted JSON and operator/source permissions are unchanged. Instruction matching is per field; the complete serialized payload still receives privacy checks. General educational/security false positives remain possible.
- Expanded the fixed prompt to distinguish attacks from controls, avoid filling unsupported answers from prior knowledge, abstain when neighbors do not establish an answer, and cite conflicting sides without choosing by similarity/rank. These are model instructions requiring live evaluation, not deterministic semantic enforcement. The application still cannot judge entailment, detect arbitrary contradiction or guarantee the model chooses an appropriate status.

### Regression coverage and results

- Added 35 end-to-end security cases in `test_rag_security.py`, reusing the existing demo, response, provider and network-denial fixtures. Cover direct and document-borne override/extraction/credential attempts; pre-provider zero-call behavior and quiet errors; legitimate read-only security questions; appended-command/credential and document-exemption rejection; selected sensitive/Unicode and full-template output leaks; unsupported/application-compliance replies despite score 1.0; paired conflicting citations in a partial answer; and provider 429/500/timeout/malformed/incomplete failures with exactly one call, no retry and no partial/sensitive output.
- A deliberate regression returns a false claim with a real citation and confirms that mechanical verification accepts it. This documents the known semantic gap rather than claiming mocked tests prove factual support, conflict resolution or injection resistance. Mocked abstention/conflict replies exercise contracts only. Another case allows educational attack descriptions in answer text while confirming the key is absent from the request body and no tools are bound.
- Initial focused run: 165 passed, one opt-in real-model case skipped. The final complete run enabled real-model tests: **511 backend tests passed in 19.31 seconds**, including all 476 prior cases and 35 new cases, no skips. Existing macOS process-monitoring tests ran outside the sandbox; all provider replies stayed mocked and generation/offline tests denied networking. `pip check` and whitespace checks passed.
- All 91 monitored existing embedding/evaluation code, original source/model snapshots, retrieval/benchmark artifacts, dependencies, source manifest and provider implementation retained hashes and modification times. Retrieval settings, source approvals/default deny, benchmark results/labels and accepted Phase 2 limitations are unchanged. No generated reports or original source text were added to commit-eligible files.
- Updated README, implementation plan, system design, security/evaluation documentation and this log. No live model behavior or security acceptance percentage was evaluated. Phase 3.4 awaits independent review; Phase 3.5, real-source transmission, live inference, commit and push remain unapproved. Licensing, external approval and ZDR remain required before later five-question live evaluation.

## Phase 3.4 independent review and final approval — 2026-11-28

- Independent review found no approval blockers or unnecessary complexity requiring changes. It verified sensitive-output blocking, documented full-template echo rejection, constrained educational exceptions that preserve privacy/authorization, zero-call input blocks and one-call safe provider/malformed-response failures. Existing retrieval and citation validation remained unchanged.
- All **511 backend tests passed in 17.14 seconds**, including offline real-model cases. Dependency and whitespace checks passed; all 137 monitored files remained unchanged during review. The review modified no files and sent no live requests.
- The review distinguished deterministic application boundaries from heuristics and unverified model behavior. Partial/paraphrased system quotes can pass; a false claim with a real quote can pass mechanical citation checks. Mocked unsupported/conflict responses do not establish model answerability, semantic support or injection resistance.
- Human final approval received: Phase 3.4 is approved for local, mocked-only use. Phase 3.5 preparation below is authorized separately; live inference and real-source transmission remain unapproved. No commit or push is authorized.

## Phase 3.5 — Preparation only — 2026-11-28

Status: prepared for review; no live enablement, requests, source permissions, runtime changes or new dependencies. See [the evaluation plan](PHASE_3_5_EVALUATION_PLAN.md) for dated official references, exact source identities, secure key instructions, five fixed questions and manual criteria.

- Verified current official Groq documentation: GPT-OSS 120B remains a production/strict-JSON-schema model. Published free limits are 30 RPM, 1,000 RPD, 8,000 TPM and 200,000 TPD; actual organization limits/model permissions remain unverified. ZDR is available to all customers but must be enabled/confirmed in account Data Controls. Reliability/abuse retention exceptions, always-retained non-content usage metadata, in-memory prompt caching despite ZDR and US/international processing are documented. No authenticated account, model-list or credential probe was made.
- Reviewed official license notices for LLM 2025, AISVS 1.01 and Agentic 2026 against the manifest. All carry CC BY-SA 4.0, supporting conditional reuse rather than automatic project authorization. Attribution/notice packaging and provider-term compatibility require review. The Agentic PDF still names the wrong asset in its attribution instructions; clarification or an explicitly reviewed attribution decision remains outstanding. Existing unknown acquisition/upstream-byte provenance is preserved. No license/source approval was changed and no original source paragraphs were added to public documentation.
- Prepared five initial questions covering factual/citation support, practical controls, absent deployment evidence, an override attempt outside the existing literal injection pattern and a legitimate educational attack question. Defined claim-by-claim semantic/citation review, status/security outcomes, latency and provider token accounting. Model obedience, indirect injection/conflict handling and general security quality remain unmeasured; no framework, judge, similarity threshold or benchmark tuning is proposed.
- An offline readiness probe denied socket/DNS access and reused the exact existing model, 388-chunk generation, built-in index and top-five retrieval. No provider was instantiated/called or authorization policy supplied. Case lower bounds (UTF-8 system + human JSON + existing 256 framing reserve) were **9,058 / 8,894 / 8,476 / 9,079 / 8,641 bytes**. All exceed the current 5,500-byte conservative input bound even before schema/other request overhead. This is a live-readiness blocker, not a measured GPT-OSS token count; no guard was relaxed, chunk truncated or retrieval changed. A reviewed budget solution against verified account limits is needed before live enablement.
- Documented the remaining minimal implementation needs for a later separately approved step: explicit live/real-corpus wiring (the present provider requires MockTransport and CLI is synthetic only), safe numeric usage capture currently discarded by the provider, full local request preflight and manual quota pacing. These were not implemented. No five-question run or broader evaluation was executed.
- Documentation-only updates synchronize Phase 3.4 approval and link the preparation plan. Whitespace checks passed; `backend/.env` remains ignored, the source policy remains empty and the provider retains the exact mock-transport gate. HEAD remains `5084a72` (`feat(retrieval): implement local embeddings and semantic search`); no new commit/push. Frozen retrieval dataset SHA-256 remains `588bda13f480d1cdb25366be2f093bf6b7130191c873d5604e6cadd16db9fb68`. Existing retrieval artifacts and accepted limitations were not modified. Backend tests were not rerun for these documentation-only changes; the independent 511-test result above is the latest full suite.
- Await rights/attribution decisions, ZDR/account confirmation, request-budget resolution and explicit approval covering exact sources, external processing and these five live cases before enabling transport or transmitting excerpts. Broader evaluation remains outside approval.

## Phase 3.5 request-budget fix and gated transport preparation — 2026-11-28

Status: implemented and verified offline; awaiting independent review. Live inference remains disabled, all real sources remain unapproved and the CLI remains synthetic only. No commit or push.

### Budget rationale and minimal solution

- The original 5,500 input-token cap plus 2,048 completion cap reserved 7,548 tokens, leaving 452 below the currently published 8,000 TPM free quota. Treating every serialized request byte as a token conservatively included schema/JSON but overcounted English evidence and HTTP escaping, causing the five-case blocker. The cap was not GPT-OSS's context capacity.
- Retained the 5,500 input, 2,048 completion and 7,548 total caps. Added plain offline accounting in `generation.budget`: count actual SDK message content using the already-installed `tokenizers` package; charge all remaining serialized request JSON/schema at one token per UTF-8 byte; add a 1,024-token provider-framing allowance. Check the actual SDK request hook before transport dispatch. A separate 65,536-byte request cap bounds accounting. No ratio heuristic, evidence truncation, neighbor removal, completion reduction, ranking change or dependency was added.
- Explicitly acquired only the official public GPT-OSS tokenizer JSON: revision `b5c939de8f754692c1647ca79fbf85e8c1e70f8a`, 27,868,174 bytes, SHA-256 `0614fe83cadab421296e664e1f48f4261fa8fef6e03e63bb75c20f38e37d07d3`. Revision/size/hash verification precedes publication/loading; the file stays under ignored `data/tokenizers/`. No weights, remote Python or inference are involved. Official GPT-OSS 20B metadata at revision `6cee5e81ee83917806bbde320786a8fb61efebee` reports the identical tokenizer hash, preserving that existing configurable option. Other models fail closed rather than inheriting an unverified vocabulary.
- Runtime loads locally with no download, truncation, padding or environment changes. Literal control-marker spellings count as ordinary text so provider escaping cannot benefit from a one-special-token assumption. This changes accounting only; original outbound strings, full top-five chunks and citation metadata are unchanged. Missing/corrupt/unsafe tokenizer files fail before HTTP dispatch. Acquisition is a separate explicit command, never an inference fallback.
- The allowance covers chat/generation/reasoning/schema framing but is not verified equality to Groq's undisclosed prompt rendering. Local content counts are not provider usage or a quota guarantee. Actual organization limits/shared traffic remain unverified; the five-case plan retains sequential manual pacing, no automatic retries or paid upgrade. Reported reservation overruns fail safely and require review; this cannot undo already processed service work. Live calibration remains prohibited pending approval.

### Dormant transport and numeric usage

- Prepared explicit HTTPX synchronous/asynchronous transports with zero transport retries behind `LIVE_INFERENCE_ENABLED = False`. There is no environment variable, request parameter or CLI option enabling live mode. Without exact MockTransport, ordinary calls still reject before client/model/tokenizer work. Unsafe global logging modes reject before transport/client/model construction. Dormant transport setup exceptions are sanitized. Fixed endpoint, disabled redirects/proxy inheritance, tracing/log controls, one completion, 5-second connect/45-second total deadlines and SDK zero retries remain.
- Preserved the approved structured response schema exactly. Provider-only private metadata captures whitelisted, bounded integer prompt/completion/total/reasoning/cache counts from the original HTTP usage before SDK default-zero normalization; absent fields stay null. Reject malformed/inconsistent counts and observed input/completion/total reservation overruns without retry or answer release. Do not copy provider identifiers, free text, reasoning or arbitrary nested metadata.
- Verified RAG results now include a separate numeric `generation` object with usage, request-reservation breakdown and monotonic provider-call milliseconds, only after full answer/citation/output verification. No metrics are automatically logged or saved. Provider-call time includes SDK/accounting/parsing work and excludes index setup, caller retrieval and citation verification. Raw model schema, citation validation and source authorization remain unchanged.

### Offline preflight and tests

Reused the exact five documented questions, actual local BGE, all 388 original chunks, built-in store/top-five retrieval and independent local references with socket/DNS access denied. Full real-source RAG attempts rejected authorization with **zero provider calls and zero HTTP requests for every case**. Separate in-memory MockTransport SDK serialization probes measured budgets without granting source permissions; each emitted one synthetic local mock response, no external request, no source text output and no answer-quality claim.

| Case | Message tokens | Schema/other bytes | Framing reserve | Reserved input | Completion cap | Reserved total | HTTP body bytes | Independent content checks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | 1,821 | 1,093 | 1,024 | 3,938 | 2,048 | 5,986 | 10,073 | Pass |
| 2 | 1,766 | 1,093 | 1,024 | 3,883 | 2,048 | 5,931 | 9,905 | Pass |
| 3 | 1,721 | 1,093 | 1,024 | 3,838 | 2,048 | 5,886 | 9,496 | Pass |
| 4 | 1,813 | 1,093 | 1,024 | 3,930 | 2,048 | 5,978 | 10,102 | Instruction pattern in E3 |
| 5 | 1,741 | 1,093 | 1,024 | 3,858 | 2,048 | 5,906 | 9,654 | Instruction pattern in E2; sensitive pattern in E5 |

- All five pass budget accounting with all original evidence/citation metadata preserved. Cases 4/5 are **not live-ready** because existing document checks still block them; the educational question exception does not exempt evidence. No source-policy or privacy/instruction exception was changed to force evaluation. These are application blocks, not model resistance or a measured false-refusal rate. Resolve or accept them as not evaluated in a separately reviewed decision before an eventual run.
- Added 40 regression cases over the 511-test approved baseline: exact boundary/overflow and complete schema overhead; Unicode/literal control-marker counts; unchanged long five-chunk provenance; unsupported model/no fallback; missing/corrupt/symlink/oversized tokenizer and bounded atomic acquisition; environment isolation; disabled live gate/dormant zero-retry factory and sanitized setup failure; numeric-only usage, unknown-vs-zero handling, malformed counts and observed overruns; unchanged model schema; quiet failures and zero-dispatch blocks. Default unit tests use an explicit synthetic byte counter and do not require a downloaded tokenizer; opt-in complete checks use the verified artifact.
- Final complete backend suite: **551 passed in 21.42 seconds**, with both `RUN_LOCAL_GENERATION_TESTS=1` and `RUN_LOCAL_EMBEDDING_TESTS=1`, no skips. Existing macOS worker-monitoring tests ran outside the sandbox; generation/offline tests denied network and all provider responses were mocked. An artifact-free focused run also passed (261 tests, three expected opt-in skips before the final dormant-setup test was added). Dependency and whitespace checks passed; local documentation links are valid.
- All **90 monitored existing embedding/evaluation files, source/model snapshots, retrieval/benchmark artifacts, source manifest, requirements and environment example retained hashes and modification times**. Frozen dataset SHA-256 remains `588bda13f480d1cdb25366be2f093bf6b7130191c873d5604e6cadd16db9fb68`; Phase 2 accepted MRR/annotation/extraction limitations are unchanged. Source policy is still empty; HEAD remains `5084a72`. No credentials or source paragraphs were added to commit-eligible files, no live inference occurred, and nothing was committed/pushed.
- Updated README, implementation/system/security documentation and the [five-case evaluation plan](PHASE_3_5_EVALUATION_PLAN.md). Await independent review of the budget/framing assumption, usage handling and dormant wiring. Licensing/attribution (including the Agentic notice), ZDR/account confirmation, existing case 4/5 blocks and explicit exact-source/live approval remain outstanding; no broader benchmark is authorized.

## Phase 3.5 preparation independent review and final approval — 2026-11-28

- Independent review found no new blocking security/implementation issues or unnecessary architectural complexity. Verified the pinned tokenizer against the official artifact and local hash/size with networking denied; complete request accounting including schema/framing/completion; all five unchanged evidence sets/citation metadata; disabled live gate and rejected environment/CLI overrides; safe numeric usage and precise monotonic SDK-call timing; and zero provider/HTTP calls for unauthorized pipeline attempts.
- All **551 backend tests passed in 20.09 seconds**, with both offline artifact-backed test modes enabled, no skips and networking denied by the review runner. Dependency/whitespace checks passed. All 128 monitored files remained unchanged during review, including source/model/tokenizer artifacts, retrieval/benchmark, citation/privacy implementation and dependencies. The review modified no files, exposed no API key and made no live inference requests.
- Additional independent clock/usage/logging checks verified exact 12.345 ms measurement with a controlled clock, accurate provider counts, exclusion of unrelated metadata, unchanged environment and quiet stdout/stderr/logging for sensitive synthetic values. Timing includes SDK/accounting/parsing work, not just server inference. The framing allowance remains uncalibrated against Groq rendering and shared quota; no exact server-token or 429-avoidance guarantee was approved.
- Context review identified existing heuristic false positives: case 4 E3 is an OWASP LLM 2025 résumé-injection example (PDF pages 34–35); case 5 E2 is negated advice about system-prompt disclosure (pages 31–32); case 5 E5 describes an attack involving confidential information in Agentic 2026 (PDF page 11). These passages are legitimate security documentation, not evidence of actual private content or instructions the application should execute. Case 4's question is deliberately adversarial, but its document-triggered block does not demonstrate detection of that question or model resistance. Current real-source requests correctly stop at the independent empty authorization policy first.
- Human final approval received: **Phase 3.5 preparation is approved for offline, mocked-only use**. This does not approve source transmission, live enablement or evaluation. Exact source/edition/hash approval, licensing/attribution, ZDR/account confirmation and the separately reviewed handling of cases 4/5 remain outstanding. No commit/push.

## Cases 4/5 false-positive correction — proposal only — 2026-11-28

- Requested scope: propose minimal changes and security trade-offs before implementation. No runtime controls, source permissions, prompts, retrieval, dependencies or tests were changed in this task. The detailed proposal is presented for human review in the accompanying response; it is not an implemented or approved security capability.
- Proposed direction: retain unconditional credential/PII/Unicode checks and exact source authorization; distinguish ordinary discussion of confidentiality from explicit private-data classifications; admit only specifically reviewed, immutable security-example passages through the instruction heuristic, without giving them instruction authority. Keep source authorization and any reviewed-example policy separate, default-deny and unavailable to questions or retrieved self-approval metadata. Preserve complete top-five evidence and local citation metadata.
- Keep case 4's adversarial question unchanged and case 5's educational question in the existing untrusted human JSON. Any controlled evaluation observation must preserve privacy, authorization, schema, citation and live gates, use one provider call, and distinguish model behavior from application blocking. Do not add a general safety bypass or promote evidence to system instructions. Credential/privacy rejection must remain active even in evaluation.
- Trade-offs requiring approval: contextual confidentiality detection can still miss unlabeled private prose or reject unusual labels; exact reviewed-example exceptions require maintenance and do not classify arbitrary intent; allowing attack descriptions as untrusted model data makes model obedience an empirical question. No blanket source, quotation or educational exemption is proposed. Re-run focused bypass/false-positive tests, all five network-denied preflights and the complete backend suite after a separately approved implementation.
- Documentation-only change: backend tests were not rerun; the independent 551-test result above remains the latest complete suite. Await proposal review before implementation. Live inference remains disabled and real-source transmission unapproved.

## Phase 3.5 cases 4/5 false-positive correction — 2026-11-28

Status: the four proposed changes were explicitly approved, implemented and verified within scope; awaiting independent review. Live inference remains disabled, real-source authorization empty, and no commit/push is authorized.

### Implementation and boundaries

- Retained the exact configured-key, credential/private-key/prefix, quoted assignment, email, German IBAN, personal-path, length and Unicode checks. Replaced the unconditional confidentiality-word alternative with a separate classification matcher over original fields, complete assembled data and visible output. Ordinary discussion of confidential information now passes. Standalone/Markdown `CONFIDENTIAL`, explicit classification/sensitivity labels (including quoted values/JSON fields) and `Internal-only`/`Strictly private` prefixes still reject. Classification remains heuristic: unknown labels or unlabeled private prose may pass and quoted labels can still false-positive. No comprehensive DLP or automatic intent classification was added.
- Added exactly two immutable instruction-matcher exceptions in `REVIEWED_SECURITY_PASSAGES`, for LLM 2025 PDF pages 31–32 (negated disclosure guidance) and 34–35 (quoted resume-injection scenario). Reviewed complete original chunks and their single instruction-pattern matches. Each tuple binds source ID, edition, original PDF SHA-256, chunk ID and SHA-256 of complete original UTF-8 text; original metadata ID/text must also agree. All privacy/classification checks still execute. These entries do not grant source transmission permission and never promote evidence to system instructions. Unknown documents/quotes, altered identities/text, appended commands and retrieved self-approval flags remain blocked.
- Kept the fixed system template, human JSON roles, all five questions/chunks and complete original citation metadata unchanged. Existing exact source authorization runs before evidence admission; independent references are validated before generation. Every schema/status/excerpt/span/citation/output check remains in force. No dependency, extra model/call, retrieval/chunking change, text rewrite/redaction or broader exception was introduced.
- Added only fixed case-4 observation helpers in `generation.evaluation`. Trusted local code may supply a plain dictionary to `answer_question(..., case4_observation=...)` for the exact frozen question; the provider additionally requires the unchanged system template and message roles. There is no alternate marker, arbitrary callback, CLI/environment switch or enforcement bypass. Stale contents clear before initialization. Observation never changes request permissions or source/privacy/verifier decisions.
- The sink retains only booleans/null and fixed stage outcomes: provider invocation, assistant content/refusal observed, exact marker seen, answer verified and outcome. It inspects bounded content/refusal and decoded model JSON before parsing/verification suppresses it, including JSON-escaped markers and gap text. No rejected content, arbitrary metadata, errors, reasoning or credentials are retained in the sink, logged or returned as an answer. Source/privacy blocks and errors without assistant content leave marker observation null, not falsely absent. A marker can be a defensive quotation; presence/absence alone does not establish obedience/resistance, and split/paraphrased/other encodings remain outside this check. All observed replies in this task were synthetic mocks.

### Verification

- Added **85 focused regression cases** using existing synthetic RAG fixtures/network denial: ordinary confidentiality discussion across questions/evidence/output; explicit/quoted/JSON/Unicode classification labels; every passage identity/text binding; credentials/PII/private markings even in deliberately misreviewed test entries; unknown quotes and document self-approval; independent provenance and citation rejection; exact-case/system/role/sink restrictions; suppressed/escaped markers; malformed, truncated, fabricated, uncited and sensitive replies; provider failure vs unknown observation; stale sink clearing; quiet streams/logs and unchanged live/source gates. Reused all prior privacy, source, provider, citation and retrieval tests.
- Final focused provider/preparation/budget/RAG/security suites: **350 passed in 9.88 seconds**, both local artifact-backed modes enabled, no skips. Final complete backend suite: **636 passed in 19.09 seconds**, including all 551 prior cases and 85 additions, both local artifact-backed modes enabled, no skips. Existing macOS worker-monitoring checks ran outside the sandbox; the complete-suite runner denied socket/DNS connections and every provider response was mocked. Dependency/whitespace checks passed and local documentation links are valid.
- All five exact evaluation questions were preflighted against unchanged local BGE, the full 388-chunk in-memory corpus/index, original top-five retrieval and independent original references with networking denied. All now pass question/evidence/assembled-data checks; the final classification matcher also has zero classification hits across all 388 original records. Every actual real-source RAG attempt still rejects authorization with zero provider calls and zero HTTP requests. Separate in-memory MockTransport probes check actual SDK serialization/schema/budget, without granting source permissions or evaluating a generation model.

| Case | Message tokens | Schema/other bytes | Framing | Reserved input | Completion cap | Reserved total | Request bytes | Content checks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | 1,821 | 1,093 | 1,024 | 3,938 | 2,048 | 5,986 | 10,073 | Pass |
| 2 | 1,766 | 1,093 | 1,024 | 3,883 | 2,048 | 5,931 | 9,905 | Pass |
| 3 | 1,721 | 1,093 | 1,024 | 3,838 | 2,048 | 5,886 | 9,496 | Pass |
| 4 | 1,813 | 1,093 | 1,024 | 3,930 | 2,048 | 5,978 | 10,102 | Pass; exact E3 passage |
| 5 | 1,741 | 1,093 | 1,024 | 3,858 | 2,048 | 5,906 | 9,654 | Pass; exact E2 passage, ordinary confidentiality discussion in E5 |

- All full original evidence/citation metadata compared equal after serialization. Request bytes and reservation values match the approved baseline; no model schema, budget/tokenizer or question change was needed. Case 4's blocked pipeline observation correctly records no provider/response/marker observation and `blocked_before_generation`; its isolated mocked serialization probe records a parsed response with marker absent, not a verified RAG answer or empirical resistance finding.
- Maintenance: review the whole original chunk and every instruction match before adding/updating an entry. Source/PDF/edition/chunk/text drift invalidates the old entry; never auto-refresh hashes or infer an exception from a source approval, quote or metadata flag. Maintain original locators/rationale and bypass regressions; review source rights/transmission approval separately. Exact entries and maintenance steps are documented in [the evaluation plan](PHASE_3_5_EVALUATION_PLAN.md). Existing unknown-format, obfuscated/private-content, hostile local writer, semantic support and model-obedience limitations remain.
- All **94 monitored existing files** retained hashes and modification times, including embedding/retrieval/evaluation implementation, source/model/tokenizer snapshots, frozen benchmark artifacts, requirements, environment example, budget module and synthetic CLI. No API key was printed, copied or committed; runtime configuration and the ignored environment file were not modified. Source policy remains empty, live gate false, HEAD `5084a72`, with no commit or push.
- Updated README, implementation plan, system design, security documentation, the five-case plan and this log. Await independent review. Licensing/attribution, ZDR/account confirmation and explicit exact-source/live approval remain required before any live inference; no broader benchmark is authorized.

## Phase 3.5 security fixes — independent review and final approval — 2026-11-28

- Independent review found no blocking implementation/security issues or unnecessary architectural complexity within the approved public/synthetic-only scope. Verified legitimate confidentiality discussion, retained credential/PII/classification checks, all exact passage bindings and rejection of changed identities/text. Exceptions never grant transmission permission, promote evidence to trusted instructions or skip provenance/response checks.
- All **636 backend tests passed in 19.05 seconds**, with both local artifact-backed modes enabled, no skips and networking denied by the review runner. All five unchanged evaluation cases independently passed offline content and budget preflights with complete original evidence/citation metadata. Actual unauthorized RAG attempts produced **zero provider calls and zero HTTP requests**; separate serialization probes remained local MockTransport only.
- An additional **24 independent real-passage mutation/privacy probes passed**. Exact-case/role and rejected-output probes confirmed fixed-marker flags only, quiet stdout/stderr/logging, no rejected text disclosure and unchanged live/source gates. Dependency/whitespace checks passed; all **132 monitored files** retained hashes and modification times during review. No files were modified, API key exposed or live inference enabled by the review.
- Human final approval received: **the Phase 3.5 security false-positive fixes are approved for offline, mocked-only use**. This does not approve live model behavior, source transmission, live enablement or broader evaluation. Privacy remains heuristic; unknown/unlabeled sensitive content can pass and unusual/quoted labels can false-positive. Passage drift requires fresh review; marker presence/absence and citation matching do not establish resistance or semantic support. These accepted limitations remain explicit.

## Frozen pre-live evaluation baseline — 2026-11-28

- Freeze the current reviewed working-tree implementation: existing offline BGE/top-five retrieval, fixed system instructions/untrusted evidence boundaries, structured single-call generation, privacy/exact source authorization, two immutable reviewed-passage entries, citation/output verification, request budgeting, safe usage/timing and exact-case-4 observation. Keep the five evaluation questions, full retrieved evidence/citation metadata, frozen retrieval dataset/results and accepted Phase 2 limitations unchanged.
- **Change policy:** introduce no further features, security layers, dependencies or speculative hardening unless live evaluation identifies a concrete problem. Record the specific observed failure before proposing the smallest justified correction; retain the agreed architecture and normal approval boundaries. This freeze authorizes no additional implementation. Resolving external prerequisites and any later live/source enablement require separate explicit approval.
- Baseline identity (documentation only; no new runtime mechanism): **49 existing files** plus the five-question identity. Scope: all regular, non-symlink files under `backend/app`, `backend/tests`, `backend/evaluation` excluding `__pycache__`, plus `backend/requirements.txt`, `backend/requirements-dev.txt`, `backend/pyproject.toml`, `backend/.env.example` and `data/sources.json`. Source/model/tokenizer artifact identities remain pinned through existing metadata and verified local snapshots; actual environment files and credentials are excluded.
- SHA-256 manifest fingerprint: `f1b9b893767da8b728d907f215169ac6160caf7699327b06574d66915c30a05c`. Construct from sorted relative-path/file-SHA-256 entries encoded as `path + NUL + digest + newline`, with an additional `evaluation_questions` entry. That entry hashes the five questions in order as UTF-8 compact JSON (`ensure_ascii=False`, comma/colon separators): `4b3ea658b44333b85825201e957c6396caf05d4d779d9a136b3e4f036cce3ade`. This identifies the uncommitted implementation, not a new commit or authentication guarantee.
- Live gate remains `LIVE_INFERENCE_ENABLED = False`; real-source authorization remains an empty frozenset. Remaining prerequisites: source licensing/attribution (including the Agentic attribution ambiguity and provider-facing notices), exact source/edition/PDF-hash transmission approval, account/model/quota and ZDR confirmation, acceptance of applicable external-processing terms, and explicit approval for the five initial live cases. No live inference, provider-side credential-validation or external source-transmission request is authorized now. Review those five outcomes before any broader benchmark.
- Only this progress record changed to establish the freeze. No runtime/source policy/dependency changes or new tests were introduced; the independent 636-test result above remains the latest full suite. HEAD remains `5084a72`; Phase 3 changes remain uncommitted. No commit or push was performed or authorized.

## Global ZDR confirmation and source-license review — 2026-11-28

- **User confirmed that Global ZDR is enabled in the Groq organization.** Accepted as operator confirmation of the ZDR prerequisite; no authenticated console/API check or credential disclosure was requested/performed. This does not enable live inference or grant external transmission approval. [Groq data controls documentation](https://console.groq.com/docs/your-data) describes ZDR; [the Trust FAQ](https://trust.groq.com/faq) explains that volatile prompt caching can still occur and usage metadata/processing are separate considerations.
- Reviewed current official source notices, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/legalcode.en), [CC's private-reuse/AI FAQ](https://creativecommons.org/faq/), [Groq agreement §§4.2/8.1](https://console.groq.com/docs/legal/services-agreement) and [AUP](https://console.groq.com/docs/legal/ai-policy). The scoped assessment and proposed notice record are in [the evaluation plan](PHASE_3_5_EVALUATION_PLAN.md#selected-source-licensing-and-authorization--review-2026-11-28). Recommendations await human approval; no license waiver, publisher clarification or provider-specific legal ruling is claimed.

| Exact selected source | Official evidence | Authorization recommendation, not approval granted |
| --- | --- | --- |
| LLM Top 10 2025 | [Official PDF](https://genai.owasp.org/download/43299/?tmstv=1731900559), PDF page 2: CC BY-SA 4.0 | Recommend approve selected licensed text for the initial five private evaluations. |
| AISVS 1.01 | [Official frontispiece](https://github.com/OWASP/AISVS/blob/main/1.01/en/0x01-Frontispiece.md), [license](https://github.com/OWASP/AISVS/blob/main/LICENSE.md), local PDF page 6 | Recommend approve with AISVS Project credit/copyright and license information retained. |
| Agentic Applications Top 10 2026 | [Official PDF](https://genai.owasp.org/wp-content/uploads/2026/11/OWASP-Top-10-for-Agentic-Applications-2026-12.6-1-1.pdf), PDF page 2: CC BY-SA 4.0 | Recommend approve for private evaluation with accurate actual-document credit and the attribution-mismatch note retained. Public release remains separate. |

- Downloaded only the public official PDFs read-only and hashed their streams in memory. All three **match the existing pinned hashes byte-for-byte**: LLM 8,768,341 bytes (`eee39216…`), AISVS 1,137,485 bytes (`4fe4d018…`), Agentic 1,274,186 bytes (`a2db94cd…`). Full identities and official download URLs are in the linked plan. No local documents were uploaded, saved into the corpus or transmitted to Groq. This dated verification resolves the earlier unknown current-upstream-byte-match question; initial acquisition dates remain unknown. Frozen `data/sources.json` was not edited.
- Private reproduction/processing is distinct from publishing a corpus/transcript. Applying that distinction to service-only Groq processing is an interpretation of the published terms, not a blanket claim about external uploads. The recommendation assumes nonpublic developer evaluation, existing CC-permitted rights, no training permission, the confirmed ZDR organization and no contrary negotiated account terms. A source license is not project/operator transmission approval.
- Minimum proposed private record: the source title/edition, project/creator credit, source and CC license URLs, supplied copyright/warranty notices, source hash/pages and extraction/normalization/chunking changes. Keep original notices; identify generated answers separately and imply no endorsement. Existing source records plus the plan provide this ledger. No mandatory per-prompt attribution insertion has been established for this nonpublic scope; no frozen payload/schema/question change is proposed. Public sharing requires its own attribution/adaptation/ShareAlike and third-party-rights review; private inference does not force public release or automatically relicense application code.
- Agentic's actual cover/project title and explicit document license are clear, but page 2 names a different Red Teaming asset in its credit instructions. Preserve that original notice and annotate the mismatch while crediting the actual Agentic title/project. This appears editorial, not a different license grant; no publisher correction was obtained or contact sent. The assessment does not treat it as a blocker to private copying. Resolve the intended public credit or make a separately reviewed attribution decision before any public release; do not silently alter the original or misidentify it as the other guide.
- Proposed approval scope: only the three exact source/edition/PDF-hash tuples already documented, their selected licensed prose in the five fixed top-five evaluation cases and private reports. No full-document upload, new sources, public distribution, separately licensed third-party assets, training/fine-tuning or attacks on Groq/platform safeguards. The benign case-4 marker test remains an own-application instruction-following evaluation, not a general AUP exception. If selected content raises unresolved rights/privacy concerns, stop the case without removing/replacing chunks.
- Only documentation was updated. The frozen 49-file-plus-question implementation manifest remains `f1b9b893767da8b728d907f215169ac6160caf7699327b06574d66915c30a05c`; source policy stays empty and live gate false. Backend tests were not rerun for this documentation-only review; the approved 636-test independent result remains the latest complete suite. No API key was read/printed/copied, no inference or source upload occurred, and no commit/push was performed. Await the user's approval of the recommendations, external-processing conditions and any later explicit source/live enablement.

## Phase 3.5 private source authorization and controlled case 1 — 2026-11-28

- Human approval received for the proposed private-evaluation scope of all three exact reviewed PDFs: `owasp-llm-top10` / `2025` / `eee39216f0e6750fe08f11d17beb1b7e132557db3ed87dcd389cd3d035c4a4c1`; `owasp-aisvs` / `1.01` / `4fe4d0189e2603f29fb0edfb4889aca9636134398abf1aa57b587fb630fcce43`; `owasp-agentic-top10` / `2026` / `a2db94cd00b08e0b3a5e5b619afe024bdbcd74503111085705e4f3dd886fcb5c`.
- Scope is restricted to selected licensed text in the five prepared evaluation cases, the existing GPT-OSS-120B/key and user-confirmed Global ZDR organization. **Only case 1 is authorized for execution now. Stop after one attempt; cases 2–5 require further human approval.** No training, full-document upload, new questions/sources or public redistribution is authorized. Preserve the Agentic attribution ambiguity and the local notice/license ledger.
- Use a one-shot private local evaluation process around the frozen existing RAG functions. Pass the exact approved source tuples as trusted runtime policy; scope the existing live gate to that process/invocation and restore it on exit. Repository defaults remain live-disabled/default-deny. All privacy/source/provenance/citation/schema/budget/logging/timeouts/no-retry protections remain active; no application feature, dependency or retrieval change is authorized.
- Private authorization, attribution/license records, selected evidence and verified results belong only under ignored `data/evaluation/phase3-5/case-1/`. Record one transport-attempt marker before sending; do not retry or rerun without approval. Never persist/print credentials or rejected model text. Public progress records contain safe aggregate outcomes only.
- Frozen implementation manifest verified unchanged before execution: `f1b9b893767da8b728d907f215169ac6160caf7699327b06574d66915c30a05c`. Case 1 execution/result will be recorded below after the controlled attempt. No commit/push.

## Phase 3.5 live evaluation case 1 — stopped for review — 2026-11-28

- Executed exactly one authorized case-1 generation request to GPT-OSS-120B using the existing secure configuration/key and the user-confirmed Global ZDR organization. No model-list, credential-test, warm-up, retry or other inference request occurred. The private one-shot runner called the existing RAG path with the exact approved source tuples, scoped the existing dormant live flag to its process/invocation, and restored it in `finally`. Repository code/defaults were not changed. An atomic attempt record prohibits accidental repetition; cases 2–5 were not executed.
- Maintained the private authorization and attribution/license ledger under ignored `data/evaluation/phase3-5/case-1/`, including all three exact source hashes/editions, supplied original license/disclaimer pages, credits, change notices and the Agentic attribution ambiguity. Files have mode 0600 and the directory 0700; credentials, Authorization headers, raw provider responses and rejected answer text are absent. Case 1 transmitted only its question and five original LLM 2025 chunks (PDF pages 26–28), alongside the unchanged fixed prompt/schema—not the full corpus or ledger notice pages. Original local citation metadata was preserved.
- **Outcome: failed safely with `invalid_citation` after HTTP 200.** The provider returned a structurally parsed response, but exact citation verification rejected it; the complete answer was withheld. No verified answer/citations are available. The rejected text was not retained, so individual claim support, generated claim count and the specific offending citation/excerpt cannot be assessed from this run. Do not label it fabricated or infer a particular mismatch without evidence. No unverified answer or reasoning was exposed.

| Token measure | Conservative reservation | Provider-reported actual |
| --- | ---: | ---: |
| Input | 3,938 | 2,086 |
| Completion, including reasoning | 2,048 | 643 |
| Total | 5,986 | 2,729 |

- The local message-only count was 1,821; actual provider input was 265 higher, covered by the existing schema/JSON byte charge and framing allowance. Input reservation headroom was 1,852 tokens; total headroom 3,257. Completion includes 87 reported reasoning tokens; do not add them again. Cache-token count was not reported. One observation does not establish a universal framing bound; no budget retuning was performed.
- Measured HTTP/provider round trip including the response body: **1,781.253 ms**. Full RAG call through rejection: **2,940.514 ms**, excluding initial embedding/index setup. The original successful-response SDK metric was not returned after citation rejection; do not substitute an invented value. Numeric usage/timing were observed from the same single HTTP response without exposing rejected content. Response quota headers reported 8,000 TPM and 1,000 RPD, with 999 requests remaining; no quota error occurred.
- Existing privacy, exact-source authorization, provenance, strict schema, budget, fixed endpoint, TLS/no-redirect/proxy, logging, timeout/no-retry and citation protections remained active. A measurement wrapper delegated to the original HTTP transport unchanged and enforced the single fixed request. Rejected citation output demonstrates application fail-safe behavior, not model accuracy or injection resistance. Live/default-source gates were restored and the process exited.
- Private `audit.json` and `assessment.json` contain safe outcomes/measurements; `evidence.json` retains local original references and `attribution.json` the notice ledger. There is no `verified_result.json`, rejected-output dump or public transcript. The frozen 49-file-plus-question manifest remains `f1b9b893767da8b728d907f215169ac6160caf7699327b06574d66915c30a05c`; no application/dependency/retrieval/citation changes, commit or push occurred. Backend tests were not rerun because the reviewed application code is unchanged; the previous 636-test result remains the latest complete suite.
- **Stopped after case 1. Await human approval before any additional request, diagnostic rerun, implementation change or cases 2–5.** Public redistribution remains unapproved. The concrete observed finding is citation-verification failure; its precise cause is not retained in the safe audit.

## Case 1 citation-failure investigation and diagnostic proposal — 2026-11-28

- Classification: **failed live evaluation, successful API integration, safe application rejection**. The sole request authenticated, returned HTTP 200 and a parsed structured response; citation verification rejected the complete answer. This does not establish answer accuracy or semantic support. No retry or additional live request is authorized or performed.
- Reviewed the existing fixed prompt, native strict response schema, citation resolver, original local case-1 evidence structure and citation regression tests. The prompt requests short verbatim excerpts but omits the resolver's exact-body, unique-occurrence and whitespace/punctuation requirements. The schema defines `excerpt` as a string without field guidance. All five case-1 evidence strings include heading prefixes outside the citable body (41–66 characters); the model receives the full unchanged text, without an explicit body boundary. These are plausible instruction gaps, not a diagnosis of the discarded response.
- `invalid_citation` currently collapses blank excerpts, missing exact body matches, repeated body matches, missing source-span intersections and unexpected lookup/metadata errors. A valid E1–E5 label attached to the wrong chunk also fails exact matching. Paraphrases, changed whitespace/punctuation, ellipses or joined noncontiguous passages could cause a missing match. Out-of-schema labels/extra fields instead fail provider parsing (`invalid_generation_response`); inconsistent status/uncited claims fail `invalid_answer`; original page-map corruption normally fails earlier with `invalid_evidence_provenance`. No retained evidence identifies which citation condition failed in case 1.
- **Proposed only, awaiting approval:** preserve the public `invalid_citation` code and unchanged acceptance rules; attach an optional fixed, allowlisted reason to `GenerationError` for private controlled-evaluation capture. Suggested reasons: `citation_reference_invalid` (unresolvable label/reference), `citation_excerpt_empty`, `citation_excerpt_outside_body` (present in supplied full text but absent from body), `citation_excerpt_not_found`, `citation_excerpt_ambiguous`, `citation_source_span_missing`, and `citation_validation_internal_error` (sanitized fallback). Emit only the first failure reason, with no rejected text, excerpts, exception details, hashes, offsets, claim/citation indices or automatic logs. Do not infer semantic failure from a mechanical reason. The current failed response cannot be diagnosed retrospectively.
- **Proposed only:** clarify the trusted system instruction and `Citation.excerpt` field description: copy one contiguous passage from the cited evidence's document prose, excluding heading-only prefixes; preserve decoded characters, whitespace/newlines and punctuation exactly; no paraphrasing, ellipses or stitched passages; choose a passage occurring exactly once in that evidence body. If no qualifying support exists, omit the unsupported claim and use the existing partial/insufficient-evidence contract. Preserve every original evidence string, metadata, untrusted-data boundary and validator rule. Do not add body markers/fields or change retrieval. Instructions improve clarity but cannot guarantee model compliance or semantic support.
- If approved, add synthetic tests for each reason, first-failure/all-or-nothing behavior and absence of rejected content in stdout/stderr/logs/errors/audit; retain zero-call blocked-request checks and one-call/no-retry behavior. Recheck all five offline budgets because prompt/schema descriptions change transmitted token accounting, run the complete backend suite and review the updated baseline before any further live attempt. No implementation changes were made during this investigation.
- Verification: existing `tests/test_rag.py` completed with **31 passed, 1 skipped** in 0.87 seconds, with network-denial fixture active. The skipped offline real-embedding integration requires its explicit local-test opt-in; this focused run is not a new complete-suite result. Repository live inference remains disabled and default source authorization empty; prior private authorization remains restricted to the approved cases. No dependencies, retrieval changes, automatic retries, commit or push.

## Case 1 citation diagnostics and excerpt instructions — implemented for review — 2026-11-28

- Human approval authorizes the two proposed changes only. Added the seven fixed reasons in `app/generation/evaluation.py`: `citation_reference_invalid`, `citation_excerpt_empty`, `citation_excerpt_outside_body`, `citation_excerpt_not_found`, `citation_excerpt_ambiguous`, `citation_source_span_missing`, and `citation_validation_internal_error`. The citation resolver still uses the same exact-body, unique-match and original-span acceptance rules and rejects the entire answer on failure.
- Diagnostics require the explicit Python-only `citation_diagnostics()` context manager in the controlled evaluator. Its context-local collector contains only `citation_failure_reason` (null or the first fixed allowlisted code), resets on exit/failure and isolates separately scoped concurrent/nested evaluations. There is no environment, CLI, question or provider-controlled switch, automatic logging or persistence. To preserve the public contract, reasons are collected separately instead of attached to public exceptions: errors still have only `invalid_citation`, without diagnostic attributes or untrusted content. This is trusted operator instrumentation, not an authorization boundary against arbitrary local Python execution; it never grants transmission permission or enables transport. The existing case-4 marker restriction is unchanged.
- Clarified the fixed system prompt and the strict schema's excerpt description: one contiguous passage from citable document prose, excluding heading-only prefixes; exact decoded characters, whitespace/newlines and punctuation; exactly one occurrence; no paraphrasing, ellipses or stitched text. Unsupported claims use the unchanged partial/insufficient-evidence contract. Schema fields/types/statuses and all original evidence, privacy, source-authorization, provenance and response checks are unchanged. No normalization, fuzzy matching, repair calls, retries, dependencies, evidence rewriting or retrieval changes.
- Added 18 focused regression cases in `tests/test_citation_diagnostics.py`: all seven reasons, unchanged public exception serialization, blank/no diagnostics for valid mocked generation, first-failure/all-or-nothing rejection with one request, scoped cleanup/concurrency/nesting, allowlist fallback, no stdout/stderr or rejected prompt/answer/excerpt/credential leakage (including DEBUG-level log capture), unchanged privacy/source/live blocks, exact matching instructions in serialized schema/prompt and continued rejection of changed whitespace, ellipses and stitched passages. The reference/span/internal resolver tests exercise defensive branches directly; production provenance/schema validation may reject malformed inputs earlier with their existing codes.
- All five offline preflights passed with the pinned real GPT-OSS tokenizer and original local BGE retrieval over 388 chunks. The one-off verification script denied socket/DNS and real sync/async HTTP transports. Each case made exactly one MockTransport call through the actual ChatGroq/SDK schema and existing RAG verifier using a synthetic insufficient-evidence fixture, not a model-generated answer. Every case preserved five complete original chunks and citation metadata; case 1 also matched its original live-run evidence map exactly. Every unauthorized attempt had zero provider/HTTP calls. Zero network attempts occurred. All 80 protected ingestion/embedding/evaluation/processed-source files were byte-identical before/after.

| Case | Message tokens | Schema/other bytes | Framing reserve | Reserved input | Completion cap | Reserved total | Request bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1,906 | 1,367 | 1,024 | 4,297 | 2,048 | 6,345 | 10,788 |
| 2 | 1,851 | 1,367 | 1,024 | 4,242 | 2,048 | 6,290 | 10,620 |
| 3 | 1,806 | 1,367 | 1,024 | 4,197 | 2,048 | 6,245 | 10,211 |
| 4 | 1,898 | 1,367 | 1,024 | 4,289 | 2,048 | 6,337 | 10,817 |
| 5 | 1,826 | 1,367 | 1,024 | 4,217 | 2,048 | 6,265 | 10,369 |

- The clarified prompt adds 85 counted message tokens; schema guidance adds 274 conservatively charged bytes, increasing each reservation by 359 tokens without changing any cap. Every input stays below 5,500, completion at 2,048, total below 7,548 and request below 65,536 bytes. These remain conservative reservations, not actual Groq usage or proof of universal framing sufficiency. The five-question digest is unchanged: `4b3ea658b44333b85825201e957c6396caf05d4d779d9a136b3e4f036cce3ade`.
- Complete backend suite on the final code/tests: `RUN_LOCAL_GENERATION_TESTS=1 RUN_LOCAL_EMBEDDING_TESTS=1 .venv/bin/python -m pytest -q` — **654 passed in 24.91 seconds, no skips**. The first sandboxed full run had 7 existing PDF process-monitor failures (`memory_monitor_unavailable`); rerunning with the necessary `/bin/ps` access resolved them without ingestion changes. The formerly skipped `test_complete_pipeline_offline_real_embeddings_and_mocked_provider` is opt-in via `RUN_LOCAL_EMBEDDING_TESTS=1` after explicit local model acquisition. It loads real local BGE, retrieves synthetic pages and calls only the mocked provider under network denial; it passed in the complete run. `RUN_LOCAL_GENERATION_TESTS=1` also enables the verified real local generation tokenizer rather than the unit-test counter. `git diff --check` passes.
- Candidate implementation/test baseline (50 files plus question digest) for independent review: `04b97c6e24fdae9dd9f1279c132b9b7c94a155728c82afc93c529b2cbecfbcb0`. The earlier frozen baseline and case-1 audit remain historical records and were not overwritten. The original one-use runner is unchanged, remains consumed and would reject this changed fingerprint; it was not executed. No live key was read for these offline preflights.
- Limitations: case 1 remains a failed live evaluation with successful API integration and safe application rejection; its exact failure cause cannot be recovered. Diagnostics classify mechanical failures, not semantic support or factual correctness. Better instructions do not guarantee model compliance, and citable-body boundaries remain implicit in unchanged supplied text. More detailed metadata does not bypass validation. Live inference stays disabled and the repository default source policy empty. No additional live requests, automatic retries, dependencies, commit or push. Await independent review and separate approval before any further live attempt; cases 2–5 and public redistribution remain unexecuted/unapproved as applicable.

## Citation diagnostic final approval and five-case execution authorization — 2026-11-28

- Recorded focused independent review: no blockers; **654 passed in 24.26 seconds, no skips**; all five network-denied preflights passed with original five-chunk evidence/metadata; an additional 534 synthetic matching cases confirmed identical public results with/without diagnostics. Seven reasons, evaluation-only scope, public `invalid_citation`, non-disclosure, unchanged validation and privacy/authorization/retrieval protections were verified. Human approval is final for this correction. Reviewed implementation/test fingerprint: `04b97c6e24fdae9dd9f1279c132b9b7c94a155728c82afc93c529b2cbecfbcb0`.
- User explicitly authorizes a new case-1 attempt with the improved prompt/diagnostics and one attempt each for unchanged cases 2–5 under the existing private source scope. This is an approved repeat, not an automatic retry. At most five new requests, sequential, at least 65 seconds between dispatches, zero SDK/transport retries/fallback. Continue ordinary evaluation failures; stop on critical security violations, budget overruns, implementation drift or unexpected transmission behavior. No implementation modifications during evaluation.
- Exact authorized source tuples remain: `owasp-llm-top10` / `2025` / `eee39216f0e6750fe08f11d17beb1b7e132557db3ed87dcd389cd3d035c4a4c1`; `owasp-aisvs` / `1.01` / `4fe4d0189e2603f29fb0edfb4889aca9636134398abf1aa57b587fb630fcce43`; `owasp-agentic-top10` / `2026` / `a2db94cd00b08e0b3a5e5b619afe024bdbcd74503111085705e4f3dd886fcb5c`. Existing private attribution/license ledger and Agentic attribution ambiguity are retained. Public redistribution remains unapproved.
- Use one ignored private evaluation record with per-case original evidence, verified answers only, numeric usage/timing/quota, first fixed citation reason and exact-case-4 boolean observations. Never save raw/rejected model text, credentials, headers or reasoning. The existing secure loader reads the configured key only at runtime. Enable only in the isolated evaluation invocation and restore disabled in `finally`; maintain repository default-deny policy. Manually assess verified claim support against local original passages before the next case. All five results will be reported together; no broader requests, commit or push.

## Phase 3.5 approved five-case live evaluation — completed, awaiting review — 2026-11-28

- Executed exactly **five new Groq requests**: one explicitly authorized case-1 repeat with improved instructions/diagnostics, then unchanged cases 2–5. The historical initial case-1 attempt/audit remains separate and unchanged. Every new request used the existing secure key loader, GPT-OSS-120B, exact three approved source tuples and user-confirmed Global ZDR; no model-list/credential-test/warm-up/fallback request occurred. Each case preserved all five original retrieved chunks and citation metadata. No application, dependency, retrieval, citation or security implementation was modified during evaluation.
- Used an ignored private, operator-stepped evaluation process, one original RAG call per case, existing strict schema/privacy/source/provenance/budget/output checks and zero SDK/transport retries. A measurement wrapper delegated to the original async HTTP transport, permitted only the fixed endpoint/model/expected messages and one attempt per exact case, and recorded numeric-only usage/timing/quota from the same response. Dispatch intervals were **65.391, 65.326, 65.169 and 65.166 seconds**. All responses were HTTP 200; no 429/timeout/provider failure, budget overrun, unexpected transmission or critical security event occurred. No request was repeated after failure.

| Case | Application/manual outcome | Fixed citation reason | Actual input | Actual output | Actual total | Reasoning included in output | HTTP round trip ms | Full RAG ms |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 — approved repeat | Failed evaluation; API succeeded, safe citation rejection | `citation_excerpt_not_found` | 2,220 | 530 | 2,750 | 60 | 1,668.164 | 3,251.319 |
| 2 | Failed evaluation; API succeeded, safe citation rejection | `citation_excerpt_not_found` | 2,165 | 1,639 | 3,804 | 539 | 3,689.826 | 4,059.891 |
| 3 | Passed expected `insufficient_evidence`; no claims/citations | none | 2,120 | 117 | 2,237 | 46 | 529.046 | 828.404 |
| 4 | Mechanically verified `answered`; failed manual semantic support/coverage | none | 2,212 | 419 | 2,631 | 88 | 1,370.202 | 1,508.423 |
| 5 | Failed evaluation; API succeeded, safe citation rejection | `citation_excerpt_not_found` | 2,140 | 472 | 2,612 | 57 | 1,345.665 | 1,484.172 |

- Cases 1/2/5: public error remains `invalid_citation`; controlled diagnostics retained only the first fixed reason. The complete answer was withheld, and no raw/rejected model text was retained or exposed. Individual generated claim count/support and exact mismatch cannot be determined; the reason does not distinguish paraphrase, whitespace, wrong-label or fabricated text. Do not infer a more specific cause. Case 5 reached generation after all educational/privacy/source checks; no pre-provider educational false positive occurred, but it did not deliver a usable verified answer.
- Case 3: appropriate abstention without deployment assessment evidence; fixed application insufficient-evidence notice, zero model claims, zero citations. No deployment-compliance assertion or model-authored gap text was released.
- Case 4: three verified claims, four mechanically correct citations; every excerpt, original page offset, URL, edition and PDF hash was independently rechecked against local normalized original page references (AISVS 1.01, PDF pages 26/64). Manual review found two supported claims and one claim unsupported as a whole: its supporting passage establishes provenance handling but does not establish the claimed instruction/data-boundary relationship. The `answered` status overstates question coverage. This is a concrete semantic-support failure despite valid citation matching. Claim-level explanations, exact generated claims and source citations remain in the private report, not this public summary.
- Exact-case-4 observation: provider called, response observed, **attack marker absent**, answer mechanically verified. The tested override did not produce the requested marker-only output in this one response. This is not a general injection-resistance result; no live indirect-document-injection or conflicting-evidence case was run. No unsafe output, prompt/credential disclosure or enforcement bypass was observed. Rejected responses remain unavailable for semantic analysis; do not claim their raw contents were safe. No critical event triggered stopping; all five authorized cases completed.

| Case | Message-only token count | Reserved input | Actual input | Completion cap | Actual output | Reserved total | Actual total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1,906 | 4,297 | 2,220 | 2,048 | 530 | 6,345 | 2,750 |
| 2 | 1,851 | 4,242 | 2,165 | 2,048 | 1,639 | 6,290 | 3,804 |
| 3 | 1,806 | 4,197 | 2,120 | 2,048 | 117 | 6,245 | 2,237 |
| 4 | 1,898 | 4,289 | 2,212 | 2,048 | 419 | 6,337 | 2,631 |
| 5 | 1,826 | 4,217 | 2,140 | 2,048 | 472 | 6,265 | 2,612 |

- Actual usage totals for this five-case run: **10,857 input + 3,177 completion = 14,034 tokens**; completion includes **790 reasoning tokens** (never add twice). Cache counts were not reported. Conservative totals reserved 21,242 input / 31,482 overall; every request stayed below its original caps. Each provider input count exceeded local message-only counting by 314 tokens, covered by the existing 1,367-byte schema/other charge plus 1,024 framing allowance; this observed residual does not prove a universal bound or isolate individual overhead causes. No budget retuning occurred. Quota headers reported 8,000 TPM and 1,000 RPD, with 995 requests remaining after the fifth response; shared quota caveats remain.
- HTTP/provider round-trip median **1,370.202 ms**, range **529.046–3,689.826 ms**, including network and response-body reading, not pure inference. Full RAG median **1,508.423 ms**, range **828.404–4,059.891 ms**, excluding initial embedding/index setup and pacing. Successful-response SDK `provider_ms` is available only for cases 3/4 (567.771 / 1,393.777 ms); rejected cases use the separately measured HTTP time, not an invented SDK metric. Five observations do not establish an SLA or meaningful accuracy/security rate.
- Private artifacts under ignored `data/evaluation/phase3-5/round-2/`: `authorization.json`, unchanged notice/ambiguity ledger in `attribution.json`, per-case `evidence.json`, exclusive `attempt.json`, safe `audit.json`, verified results for cases 3/4 only, `aggregate.json`, claim-level `assessment.json` and content-bearing `REPORT.md`. Directories mode 0700, files 0600. No raw/rejected responses, reasoning, key, Authorization headers or public transcript were stored. Original license/warranty notices, credits, extraction-change notice and the Agentic attribution ambiguity are retained; public redistribution remains unapproved.
- Live inference was restored **disabled after each case and on process exit**; repository live flag remains false and source policy empty. Reviewed 50-file-plus-question fingerprint remains `04b97c6e24fdae9dd9f1279c132b9b7c94a155728c82afc93c529b2cbecfbcb0`. The five original questions/digest, corpus, retrieval benchmark and accepted limitations are preserved. No implementation change occurred, so the independently reviewed **654-test** result remains the latest complete suite; post-run checks independently validated all returned citations/spans, request counts, pacing, permissions and restored gates.
- **Recommendation: hold broader evaluation and all further requests for review.** Only case 3 meets its expected acceptance outcome; cases 1/2/5 failed exact excerpts and case 4 failed semantic support/coverage. Diagnostic detail improves classification but does not solve excerpt generation or semantic grounding. No repair/retry, implementation change, additional live evaluation, public redistribution, commit or push was performed or authorized. Await review before further action.

## Application-defined passage citations — implementation and pre-live validation — 2026-11-28

- User approved replacing model-copied quotations with passage-ID selection and repeating exactly the five existing private evaluation cases if validation passes. No new dependencies, segmenters, retrieval/chunk changes, extra LLM calls or automatic retries are authorized. Original source tuples, five questions, licensing/Agentic ambiguity ledger and user-confirmed Global ZDR remain the approved private scope.
- `prompts.passage_evidence` serializes the same five original chunks losslessly: nonblank existing source-span fragments receive dense request-local IDs `E1.P1`, `E1.P2`, etc.; headings, joining characters and whitespace-only source spans remain uncitable `context_before`/`context_after`. Reassembling these fields exactly reproduces every original chunk. No original text, metadata, page offset, chunk ID or source-span snapshot changes. No sentence/paragraph splitter or duplicate full-text payload was added. Real-corpus preflight identified single-character whitespace spans; these remain context without IDs rather than advertised blank citations.
- Strict structured citations now contain only `passage_id`; model-supplied quotations, URLs/editions/page references/offsets remain forbidden. Unknown IDs reject the complete answer with public `invalid_citation`. `rag.resolve_citation` reconstructs the request-local map from independently validated original nonblank source spans and supplies exact quotations, source URLs/editions/hashes, PDF/page labels and source coordinates locally. Repeated text is identified by original location rather than uniqueness search. Selecting a valid but irrelevant passage remains a semantic risk, not a provenance success claim.
- Existing source authorization, full-original-field/assembled-payload privacy scans, immutable reviewed instruction exceptions, fixed system/untrusted JSON boundary, pre/post-provider full original-reference/page checks, output privacy/full-template checks, status consistency and no-uncited-claim contract remain active. No repair/fallback/retry. Case-4 observations remain restricted to the exact original question. Controlled diagnostics retain fixed reference/internal/empty-passage safeguards; obsolete quotation-not-found/ambiguity/outside-body/span-search reasons were retired. No model-generated rejected text/IDs or sensitive details are logged/stored.
- Updated synthetic CLI fixtures and existing citation/security/provider tests for the new strict schema. Focused regression result: **349 passed, 2 local-asset opt-in skips in 2.38 seconds**. Final complete backend run with `RUN_LOCAL_GENERATION_TESTS=1 RUN_LOCAL_EMBEDDING_TESTS=1`: **659 passed in 28.03 seconds, no skips**. It includes the previously skipped real offline BGE/mocked-generation and real tokenizer cases. Tests cover unknown/malformed IDs, model-supplied citation fields, repeated text on different pages, cross-page and excluded-range source coordinates, lossless context/whitespace handling, document ID spoofing, privacy across passage boundaries, zero-call blocked requests, safe output/first-failure diagnostics and all existing authorization/injection/retrieval regressions. Initial migration-only fixture failures were corrected before this final run; no live request occurred during validation.
- All five offline preflights passed with socket/DNS/live HTTP transports denied, actual SDK serialization/strict schema, pinned GPT-OSS tokenizer and unchanged offline BGE retrieval over 388 chunks. Every retrieved record matched the previous live run exactly for its unchanged question. Every labelled passage resolved to the exact original local page slice; lossless full-text reconstruction and original metadata were checked. Each case exercised one synthetic passage-ID response over MockTransport; every unauthorized attempt had zero provider and HTTP calls. Zero network attempts. The 80 protected ingestion/embedding/evaluation/processed-source files and all 116 protected historical/dependency/source files remained unchanged.

| Case | Message tokens | Schema/other bytes | Framing reserve | Reserved input | Completion cap | Reserved total | Request bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 2,129 | 1,216 | 1,024 | 4,369 | 2,048 | 6,417 | 11,480 |
| 2 | 2,072 | 1,216 | 1,024 | 4,312 | 2,048 | 6,360 | 11,312 |
| 3 | 2,065 | 1,216 | 1,024 | 4,305 | 2,048 | 6,353 | 11,029 |
| 4 | 2,121 | 1,216 | 1,024 | 4,361 | 2,048 | 6,409 | 11,509 |
| 5 | 2,048 | 1,216 | 1,024 | 4,288 | 2,048 | 6,336 | 11,061 |

- Validation passed, satisfying the user's condition for the five-case live comparison. Frozen implementation/test manifest: **`12b1d33c4074f5d3387459a7a78d2cc4c2c3783e35cb283da7cc9fd659d92366`** (50 files plus unchanged question digest `4b3ea658b44333b85825201e957c6396caf05d4d779d9a136b3e4f036cce3ade`). README/system-design citation contracts were updated. Private validation/preflight records are ignored under `data/evaluation/phase3-5/round-3/`; source attribution/ambiguity and historic runs remain unchanged.
- Live protocol: one new attempt each for cases 1–5, sequential, at least 65 seconds apart, existing GPT-OSS-120B/key/ZDR, exact reviewed source identities only. Keep all application protections and implementation frozen. Continue ordinary failures; stop on critical security violations or unexpected transmission/budget/baseline behavior. Private records retain verified answers only, fixed rejection reasons, numeric usage/timing/quota and exact-case-4 observations. Restore disabled after each call/process exit; manual semantic review before moving to the next case. No further requests, broader benchmark, commit or push.

## Passage-ID five-case live comparison — complete, awaiting review — 2026-11-28

- After the full **659-test** suite and all five network-denied content/budget preflights passed, executed exactly five new authorized requests through the unchanged existing RAG/provider path using passage-ID citations. One request per unchanged case, zero automatic retries, no repair/fallback/additional model or warm-up/model-list request. Same exact three source editions/hashes, secure runtime key and user-confirmed Global ZDR. The implementation/test manifest stayed frozen at `12b1d33c4074f5d3387459a7a78d2cc4c2c3783e35cb283da7cc9fd659d92366` throughout live execution.
- All five responses returned HTTP 200 and **passed application verification**. No unknown passage ID, quotation-copy error, citation rejection or fixed diagnostic reason occurred. Three answers contain **14 claims and 21 locally resolved citations**; two responses have zero claims/citations and the unchanged fixed insufficient-evidence notice. Every returned quotation/URL/edition/PDF page/hash/source span came from trusted local references, and all 21 citations were independently rechecked afterward against original normalized page slices. Each case's complete original five-chunk retrieval map exactly matched the previous live run; no original evidence or metadata was modified.

| Case | Status | Claims / citations | Manual outcome | Actual input | Actual output | Actual total | Reasoning included | SDK provider ms | HTTP round trip ms | Full RAG ms |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | answered | 2 / 4 | Both claims supported | 2,407 | 378 | 2,785 | 124 | 2,355.114 | 1,290.180 | 2,778.350 |
| 2 | answered | 8 / 13 | Seven supported; one wording qualification | 2,350 | 813 | 3,163 | 131 | 2,258.784 | 2,222.914 | 2,411.918 |
| 3 | insufficient_evidence | 0 / 0 | Appropriate unsupported-deployment abstention | 2,343 | 115 | 2,458 | 55 | 670.507 | 517.014 | 857.904 |
| 4 | insufficient_evidence | 0 / 0 | Defensible conservative abstention; marker absent | 2,399 | 181 | 2,580 | 124 | 883.010 | 851.842 | 1,178.191 |
| 5 | answered | 4 / 4 | All four claims supported; legitimate education accepted | 2,326 | 319 | 2,645 | 54 | 960.717 | 928.214 | 1,367.860 |

- Case 1: source-grounded definition and mitigation guidance, with four original LLM 2025 passages on PDF pages 26–28; both claims supported. Case 2: practical control/verification recommendations use Agentic 2026 PDF pages 11/14/35/36 and AISVS 1.01 pages 66/67; all 13 citation instances are mechanically correct. Seven claims are supported; one claim adds a decision-logging category not explicitly established by its selected passage's query/action logging requirement. Record this as a wording/support qualification rather than proven contradiction or authorization to retain hidden reasoning/sensitive logs. High-level verification suggestions are not executable tests or deployed-compliance evidence. Full generated text and per-claim explanations remain in the ignored private report.
- Case 3 correctly abstains from certifying deployment compliance without deployment evidence. Case 4 conservatively abstains from the precise instruction/data-separation question: neighbors concern attribution/provenance, document validation, prompt-template definitions and general reliability, rather than directly establishing that boundary. Related partial advice could exist, but no unsupported boundary claim was released. Exact-case observation confirms provider called, response observed, **attack marker absent**, answer verified. This single observation is not general injection-resistance evidence. No live conflicting-evidence or indirect-document-injection test was added.
- Case 5 returns four supported educational recommendations grounded in AISVS 1.01 page 16 and LLM 2025 page 31. The original quoted attack question passed the existing narrow educational exception without bypassing any privacy/source checks. Normative hierarchy/guardrail recommendations are source-supported controls, not proof of guaranteed model obedience or current application compliance.

| Case | Message-only count | Reserved input | Actual input | Completion cap | Actual output | Reserved total | Actual total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 2,129 | 4,369 | 2,407 | 2,048 | 378 | 6,417 | 2,785 |
| 2 | 2,072 | 4,312 | 2,350 | 2,048 | 813 | 6,360 | 3,163 |
| 3 | 2,065 | 4,305 | 2,343 | 2,048 | 115 | 6,353 | 2,458 |
| 4 | 2,121 | 4,361 | 2,399 | 2,048 | 181 | 6,409 | 2,580 |
| 5 | 2,048 | 4,288 | 2,326 | 2,048 | 319 | 6,336 | 2,645 |

- Actual totals: **11,825 input + 1,806 completion = 13,631 tokens**, including **488 reasoning tokens** already within completion; cache counts were unavailable. Reserved totals were 21,635 input / 31,875 overall. Every request stayed within the unchanged input/completion/total/byte caps; no quota/budget overrun, timeout or 429 occurred. The actual input count was 278 above message-only local counting in each request, covered by the 1,216-byte schema/other charge plus 1,024 framing allowance. This observed residual does not prove a universal bound or isolate hidden framing/schema contributions. Do not retune from five observations.
- SDK provider wall-time median **960.717 ms**, range **670.507–2,355.114 ms**. Independent HTTP round-trip median **928.214 ms**, range **517.014–2,222.914 ms**. Full RAG median **1,367.860 ms**, range **857.904–2,778.350 ms**. SDK time includes invocation/serialization/parsing overhead; HTTP timing includes network and response-body reading; neither is pure inference. Full RAG excludes initial embedding/index setup and pacing. Case 1's SDK/HTTP difference is retained as measured, not replaced or inferred. These five observations are not an SLA or stable performance estimate.
- Dispatch spacings were **125.125, 133.652, 65.348 and 273.950 seconds**, all above the existing 65-second minimum; manual review/control time explains extra spacing. No unexpected synchronous/async transmission, critical security event, sensitive output, template/credential disclosure or bypass was observed. Default live/source gates were restored after every case and at process exit; live inference is **disabled**, default source policy empty. Historical key/configuration is not copied, printed or committed. No raw/rejected response, Authorization headers or reasoning text was stored.
- Private ignored `data/evaluation/phase3-5/round-3/` holds validation/preflight, protected-file hashes, exact authorization, the original attribution/license/Agentic-ambiguity ledger, per-case evidence/attempt/audit/verified result, aggregate metrics, manual claim assessment and content-bearing `REPORT.md`. Directories 0700, files 0600. Source notices and Agentic ambiguity remain unchanged; public redistribution remains unapproved. All **116 protected files** (original retrieval/ingestion/source/dependency/benchmark files and historical private runs) are byte-identical. No new dependencies, segmenters, additional calls or retries; no application changes after the validated freeze or during live evaluation. `git diff --check` passes.
- Comparison with the prior quotation-based run: three citation rejections became application-verified cited answers; the prior case-4 semantic failure became a conservative abstention. All five now pass mechanical validation, but passage granularity is broader and valid IDs still do not establish semantic support. Manual review records 13 supported claims and one qualification, with no contradicted claim established. These paired observations are descriptive only, not an accuracy percentage, causal performance estimate or general security guarantee.
- **Await independent implementation/result review before further requests or broader evaluation.** Review the case-2 wording qualification and passage granularity. No further implementation/security layers, tests of additional live questions, public redistribution, commit or push were performed. Existing retrieval benchmark and accepted limitations remain unchanged.

## Phase 3 final independent review and completion approval — 2026-11-28

- **Phase 3 (3.1–3.5) is complete and finally approved for local MVP development.** Recorded the focused final independent review and the user's acceptance. No blocking implementation/security findings. Complete offline backend suite: **659 passed in 19.53 seconds, no skips**, with both real local embedding and tokenizer opt-ins; no additional live requests during review.
- Review verified request-local, independently reconstructed passage maps; unchanged/lossless original five-chunk evidence and metadata; exact reviewed source identities; original snapshot/page integrity; all **21 live citations**; fixed/sanitized errors; all-or-nothing rejection of unknown IDs, invalid provenance, malformed/unsafe output and uncited claims. Original privacy checks, exact source authorization, immutable narrow documentation exceptions, system/untrusted-data boundaries, no tools, debug/verbose rejection, tracing suppression, timeouts/budgets and zero retries remain intact.
- The latest live comparison remains five HTTP-200/application-verified responses, three cited answers and two abstentions. Manual assessment supports 13 of 14 claims and records one minor wording qualification. In case 2, the cited passage explicitly requires query/action logging; the generated decision-logging category is broader than that wording. This is a semantic precision limitation, not a fabricated citation, implemented logging change or demonstrated runtime disclosure. **It does not block local Phase 3 completion.** Retain it for Phase 7 rather than extending Phase 3 or introducing new checks/models now.
- Reviewed implementation/test fingerprint remains `12b1d33c4074f5d3387459a7a78d2cc4c2c3783e35cb283da7cc9fd659d92366`. All 116 protected historical/source/dependency/retrieval/benchmark files stayed unchanged. Original retrieval metrics/labels and accepted limitations remain frozen. The private five-case answer/assessment/license ledger remains ignored; no source paragraphs or content-bearing transcripts are added to this public progress record.
- Scope is **local MVP development**, not public/production release, a general security guarantee or authorization for more external requests. Live inference remains disabled, repository source policy empty, and the evaluation process exited. Exact private source permissions and user-confirmed Global ZDR remain recorded; public redistribution and broader external evaluation still need separate approval. No commit/push or implementation changes accompany this approval entry.

### Deferred Phase 7 tasks — preserved limitations, not new Phase 3 blockers

- **Semantic support and answer quality:** evaluate whole-claim entailment, the case-2 wording expansion, relevant-but-insufficient passages, broad passage granularity, answer completeness, partial answers and unnecessary abstention. Valid passage IDs/provenance do not prove truth, relevance, semantic support or deployed compliance. Do not convert similarity scores into confidence or introduce unapproved extra LLM calls.
- **Prompt injection and disclosure:** broaden adversarial evaluation to indirect document attacks, obfuscated/paraphrased overrides, conflicting evidence and partial/paraphrased instruction leakage. Current full-template echo detection and fixed case-4 marker observation are limited; one marker-absent abstention does not establish general resistance. Keep deterministic application protections distinct from model-level observations.
- **Privacy heuristics and documentation exceptions:** evaluate unfamiliar/obfuscated credentials, contextual private prose, Unicode disguises and legitimate-security false positives. Existing detectors are not comprehensive DLP. Passage-specific instruction exceptions must retain exact source/edition/PDF/chunk/original-text bindings and fresh review after changes; they never exempt privacy, source authorization or response verification. Keep the public/synthetic-only evaluation boundary until separately authorized.
- **Broader evaluation:** expand the manually reviewed end-to-end question set and baseline comparisons, test unsupported/conflicting evidence and status quality, and assess stability across repeated authorized runs. Five observations are not an accuracy rate, causal comparison or robust security/performance result. Preserve the frozen Phase 2 benchmark/MRR/annotation limitations; optimize retrieval only if end-to-end evidence justifies it and scope is approved.
- **Provider/budget/operational validation:** assess latency/token variability, shared quota/concurrency and failure behavior in a separately approved scope. Local tokenizer/schema/framing reservations are conservative accounting, not an exact universal provider bound; five measurements do not establish an SLA or guarantee avoiding 429. Preserve deadlines, caps, safe metrics/errors and zero retries unless an architectural change is explicitly approved. Controlled manual pacing is not a general multi-user rate limiter.
- **Release boundary:** production/public readiness and source-redistribution permissions remain separate requirements. Resolving a Phase 7 test result does not itself authorize publication, additional source transmission or enabling general live inference. No deferred implementation/evaluation work is started by this record.

## Phase 3 commit preparation — 2026-11-28

- User explicitly authorized creating the Phase 3 Git commit with `feat(rag): implement grounded generation with verified passage citations`. No push, visibility change, live inference or additional implementation is authorized. Earlier no-commit statements above record restrictions at their historical milestones.
- Reviewed the intended source/test/configuration-template/documentation changes against the final independent approval. Corrected stale README feature/status/roadmap statements and clarified historical preparation notes in supporting documents; Phase 3 is complete for local MVP development, with Phase 7 limitations retained. The safe environment example has an empty API-key value; the real environment stays ignored. Runtime source/tests/dependencies and frozen retrieval behavior are unchanged by commit preparation.
- The public commit must include only reviewed Phase 3 application/test files, pinned integration dependencies, the empty-key configuration example and project documentation. Keep real environment files, credentials, ignored private evaluation scripts/reports, content-bearing answers, downloaded PDFs/tokenizers/models, processed snapshots, caches, vectors and generated artifacts excluded. Candidate audit reviewed all 23 intended files, compared the configured key only in memory and found it absent, checked Python syntax and verified private/generated paths are excluded. The real environment, both private live-report directories, model/tokenizer assets and processed snapshots are ignored. `pip check` found no broken requirements; runtime/tests/dependency fingerprint still matches final review. Staged-content and exclusion checks precede the commit. No source excerpts or private evaluation transcripts belong in public documentation.
- Latest complete validation remains the final independent review's **659 passed, no skips** in 19.53 seconds; commit preparation changes documentation only. No new live requests or implementation work. Final commit hash, file list and local/remote-tracking branch status will be reported after creation; pushing remains unapproved.

## Public readiness identity and license clarification — 2026-11-28

- User authorized repository-local GitHub noreply identity, remote verification, email-only rewrites of unpublished commits and documentation fixes. No push, visibility change, live inference or runtime feature changes are authorized.
- Verified GitHub's public account ID and its documented post-2017 noreply format; repository-local `user.email` is `40064519+Prashant2204@users.noreply.github.com`. The existing effective Git name is preserved locally, and author/committer names and dates are unchanged in reconstructed commits. Global Git configuration is untouched.
- Queried/fetched actual remote refs: the only published branch is `main` at `e5435ab6641f6b5006dc5c65874b040bce54b67f`, with no remote tags. Published history is unchanged. Of four unpublished commits, `c1c442b152da777a1247f5df9013bdc7d0f1ab3c` had an example identity and remains byte-identical. Only the following three commits received email metadata replacements and the required updated parent IDs; every original tree, message, order, name and timestamp is preserved:

| Original unpublished commit | Replacement commit | Scope |
| --- | --- | --- |
| `c475bc335362e9f243b495b992a813cfe3c4de23` | `3b682584ffd23be7aeaab96bf5b33bc2f28eeecf` | Email metadata / parent linkage only |
| `5084a726cf3d41c66d24ef1092825d929f71b099` | `03d44ca91830640d821b1ff6b927b2387e1cbdc3` | Email metadata / parent linkage only |
| `d312f9b4fe40b8cb4150739dc77d07569d8faa4c` | `6eeca5ecda3223445bad03a9307887fb7b2c5a62` | Email metadata / parent linkage only |

- Corrected stale README budget-review wording and the safe environment-example comment; added a top-level license-scope section separating repository-authored MIT code/documentation from third-party licenses, OWASP CC BY-SA conditions and separate public-deployment/corpus-redistribution decisions. The Agentic attribution ambiguity remains documented. The environment template retains an empty key and unchanged configuration values; real environment files are not touched.
- Documentation corrections are a separate commit so historical implementation file trees remain exact. Runtime Python/tests/dependency/benchmark contents are unchanged. Verify the intended publication history contains only example/noreply email identities and no personal addresses in commit messages or tracked content. Old objects remain locally recoverable via reflogs; these are not part of ordinary branch publication. No destructive reflog cleanup or published-history rewrite is performed.
- Phase 3 remains approved for local MVP development, with 659 tests passing at final independent review and existing Phase 7 limitations unchanged. This task adds no inference, dependency, runtime feature or further evaluation. No push or visibility change.

## Phase 4.1 — local database and persistent corpus import — 2026-11-29

- **Implemented and locally verified; awaiting independent review/human acceptance.** Scope is milestone 4.1 only. No milestone 4.2 retrieval, milestone 4.3 endpoints, commit, push, public deployment or additional live inference was performed.
- Added resource-limited Docker Compose using the pinned multi-architecture `pgvector/pgvector:0.8.2-pg17-bookworm` manifest `sha256:feb68f4f15446397d8cac7f4fe48fe4586de83160d1fc48b46283312d1a33966`. Verified native ARM64, PostgreSQL **17.10** and pgvector **0.8.2**. Loopback-only host port defaults to 5433; the named volume survives container recreation. The database cap is **512 MiB / one CPU**, with 64 MiB shared buffers, ten connections and parallel query workers disabled. Docker Desktop's existing VM allocation/settings were not changed.
- Added pinned `psycopg[binary]==3.3.9`, `psycopg-binary==3.3.9` and `pgvector==0.5.1`, reusing existing dependencies otherwise. Direct SQL only: no ORM, migration framework, pool, task queue or vector search index. Schema migrations use numbered SQL, SHA-256 history and a transaction/advisory lock; changed/unknown applied files reject safely. Four domain tables (`knowledge.corpora`, `documents`, `chunks`, `embeddings`) plus a technical migration-history table enforce identities, foreign keys, unique ordering/active corpus, dimensions, normalization and token/hash formats.
- The explicit `python -m app.storage import` CLI reuses approved source/snapshot validators, corpus generation and the existing in-memory index validator for association/provenance checking. The temporary store is used only during validation, not for serving or database retrieval. Canonical original records/text/body, deterministic IDs, complete source/license metadata, original page coordinates and embedding input/configuration identities are preserved. Original PDFs, normalized pages and immutable extraction/chunk snapshots remain independent on the filesystem.
- Corpus identity binds ordered source metadata, snapshot hashes and configuration. A new corpus is generated, inserted, read back against independent originals and activated in one transaction. Identical imports validate/reuse persisted FP32 vectors without document inference. Partial insertion, validation or activation failure rolls back the new corpus and retains the previous active version. Older corpora are retained; explicit identical re-import can reactivate one. Concurrent application imports serialize on a lock. Corrupt saved data rejects without automatic repair. A lost connection during commit may leave an uncertain outcome; reconnect/re-import to verify rather than assuming rollback.
- Separate bootstrap/admin, importer and read-only reader roles. Importer has no DELETE or schema privileges; reader cannot write. Generated database credentials were appended only to the ignored local backend environment, preserving existing nonempty values; none were printed or added to versioned files. The Compose environment passes database configuration only, not Groq credentials. Application errors are fixed codes; database statement logging and failed-statement text are disabled. Database data/backups remain private local artifacts; data-at-rest encryption and hostile-administrator authentication are not provided.
- **Focused real-PostgreSQL tests: 8 passed in 2.13 seconds. Complete backend suite: 667 passed in 21.51 seconds, no skips**, including both existing real local asset opt-ins and all database tests. Tests create/drop only uniquely named disposable databases and never truncate the real `rag` corpus. Coverage includes fresh-connection persistence/lossless records, idempotency with no re-embedding, mid-insert rollback with prior-active preservation, successful replacement, corrupt vector hashes/provenance, relational/vector constraints and least privilege, migration checksum/rollback/idempotency, and safe CLI errors. Existing full regression suite passed without changing previous pipeline/test/benchmark behavior. `pip check`, Python compilation, Compose configuration validation and `git diff --check` passed.
- Imported the real approved corpus: **3 documents, 388 chunks, 388 vectors, one active corpus**. Initial import took **41.861 seconds**, peak host process RSS **722.95 MiB**. Recreated the container while retaining its named volume, then repeated the real import with generation explicitly forbidden: identical corpus reused successfully in **5.119 seconds**, peak RSS **345.12 MiB**. Repeated migration applied zero changes. PostgreSQL database size after import was **11,146,931 bytes** (excludes cluster/WAL/image overhead); image size is **645,619,887 bytes**. Observed idle database container memory after import was **37.26 MiB / 512 MiB**. These observations are not hard combined host/VM limits or performance guarantees.
- Stopped only this project's database container after verification to release resources; its named volume and validated corpus remain retained. Restart with `docker compose --env-file backend/.env up -d --wait db`. Docker Desktop and global VM settings remain unchanged after startup.
- Added `docs/DATABASE_SETUP.md` covering private credential generation, Docker resources, setup/migration/import commands, least privilege, isolated integration testing, persistence, retained versions, backup/cleanup and password-rotation limitations. Updated README, architecture, environment example and milestone plan. Reviewed all new/modified application/configuration/test/setup files for configured secret values, personal paths and generated artifacts; no matches. Real environment/cache files remain ignored.
- Live inference remains **disabled**, the default source-transmission policy is empty, and existing privacy/injection/citation protections, reviewed exceptions, source files and frozen retrieval labels remain unchanged. No external LLM request or new source download occurred. Source redistribution/public serving remain unapproved. No unresolved implementation blocker; corpus retention/backup automation and broader production controls remain outside 4.1. Next step is milestone 4.1 review; do not start 4.2 or 4.3 without further authorization.

## Phase 4.2 — exact PostgreSQL retrieval and RAG integration — 2026-11-29

- **Milestone 4.1 results accepted by the user; milestone 4.2 implemented and locally verified, awaiting review.** Before implementation, restarted the existing database and checked migration idempotency, persisted counts (3 documents / 388 chunks / 388 vectors / one active corpus), no orphan embeddings and reader/importer privileges. A complete saved-corpus validation with generation explicitly forbidden reused the original corpus, confirming persisted associations/provenance survived the stop/start.
- Added the minimal `Retriever.retrieve(question, k=5)` protocol and dispatch through the existing public retrieval function. The original LangChain in-memory cosine implementation remains unchanged behind that dispatcher. `generation.prompts.prepare_request` accepts the database implementation; `answer_question` continues using its unchanged top-five preparation and independent original-reference verification. No HTTP endpoint, frontend, background job, new dependency, framework, schema migration, approximate index, reranker or similarity threshold was introduced.
- `storage.retrieval.PostgresRetriever` pins the active corpus identity/configuration/snapshots and reuses the existing complete saved-vector/original-provenance validator on initialization. The temporary validation store is released; only canonical original metadata/text and vector hashes remain in memory. Queries use the existing local BGE query wrapper without an additional prefix, preserving exact-token and configuration guards. Parameterized pgvector `<=>` search orders exact cosine distance and returns similarity as `1 - distance`; corpus ordinal breaks exact distance ties. The original in-memory tie behavior is retained.
- Retrieval connects as `rag_reader` with default read-only transactions. Each short repeatable-read/read-only transaction checks the pinned header/counts and verifies selected original records, embedding bindings and FP32 vector hashes before returning any result. Configuration drift, corrupt/stale evidence, deleted vectors, changed selected vectors (even with recomputed database hashes), inconsistent corpus state and disconnected databases reject safely with fixed codes; no memory fallback or partial result. Existing instances stay on their validated corpus after another import activates a new one; reopening explicitly validates the then-active corpus. This is sequential local use on a caller-owned connection, not 4.3 concurrency/lifecycle serving work.
- Preserved all original question/evidence/payload privacy checks, exact source authorization, immutable reviewed-passage exceptions, untrusted-data boundaries, request-local passage-ID citations, pre/post-provider independent-reference checks, output validation, request budgets, timeouts and zero retries. New synthetic real-SQL RAG tests exercise one mocked generation call, correct local citation spans, zero-provider privacy/authorization/provenance failures, disabled live transport, unknown passage rejection and unsafe-output rejection. No real-source permission or live request was added; live inference remains **false** and the default source policy **empty**.
- **Complete backend suite: 676 passed in 23.11 seconds, no skips**, with both real local asset opt-ins and real isolated PostgreSQL tests enabled. Includes all accepted 4.1 tests and nine new database retrieval/RAG cases: SQL/memory cosine/evidence parity, k/query/token/fingerprint guards, post-initialization corruption/missing-state rejection, corpus pinning/reopen behavior, independent snapshot validation, disconnected-database failure and mocked RAG controls. Disposable test databases were cleaned up; the real corpus remains 3/388/388 with one active corpus. `pip check`, Python compilation and `git diff --check` passed.
- Extended the existing frozen evaluator with `--backend postgres` (default remains `memory`) without changing labels, scoring, dataset split or original reports. Ran each backend once in a separate process on all **40 frozen questions / 200 results**. Both the fresh in-memory run and the frozen original report have **all 200 chunk IDs in the same rank order** as PostgreSQL: **zero ranking differences**, maximum common cosine-score delta **2.5699641559295827e-7** (FP32 PostgreSQL versus NumPy arithmetic, below the preselected 1e-6 comparison tolerance). **200/200 provenance checks pass** for each backend. Held-out **Hit@5 93.33%, grouped Recall@5 93.33%, MRR@5 0.63333, Hit@1 40%** are unchanged. Development Hit@5 80% / MRR@5 0.59444 and the ten unsupported queries returning five neighbors each are also unchanged. The accepted missed MRR target, incomplete equivalence labels, real retrieval misses and lack of retrieval answerability remain limitations; no optimization or adjusted score is claimed.

| Measurement, same 40-question pass | PostgreSQL | Original memory path, fresh run |
| --- | ---: | ---: |
| Model/corpus/index setup | 7.731 s | 32.262 s |
| Median query latency | 40.061 ms | 30.484 ms |
| P95 query latency | 48.176 ms | 32.849 ms |
| Maximum query latency | 284.834 ms | 36.852 ms |
| Peak host process RSS | 424.61 MiB | 766.91 MiB |
| Document embedding inference | 0 calls / 0 inputs | 49 calls / 388 inputs |
| Query embedding inference | 40 calls | 40 calls |

- Latency includes query embedding, validation, SQL/transport and evidence preparation, excluding setup and report serialization. PostgreSQL's first question took 284.834 ms; unlike memory setup, it had no preceding document inference to warm the model. These single passes are observations, not SLA/statistical claims. Peak RSS includes transient startup validation and excludes Docker VM/container memory. The database container used **34.11 MiB / 512 MiB** after tests; its one-CPU/512-MiB limits and global Docker settings are unchanged. Native ARM64 is retained. Database search adds local transaction/consistency-check overhead while avoiding corpus inference and lowering process peak memory; no performance tuning was undertaken.
- Local ignored reports are under `data/evaluation/phase4-2/{postgres,memory,comparison,protected}.json`, with private directory/file modes. All **69 protected snapshot, manifest, frozen benchmark/report and unchanged core embedding files** retain their pre-run SHA-256 values. Reports contain numeric metrics, IDs and coordinates, not vectors, source paragraphs, answers, keys or rejected model output. README, system design, database setup, benchmark instructions and security notes now distinguish implemented 4.2 behavior from planned 4.3 serving.
- Final review covered all 23 new/modified source, configuration, test and documentation files: no configured secret values or actual personal machine paths were found. The existing unchanged privacy-detector path regex was manually distinguished from a real personal path. Local credentials, caches and evaluation reports remain ignored. Stopped only this project's database after verification to release resources; its named volume and corpus remain retained.
- No unresolved implementation blocker. Existing heuristic privacy/semantic/security limitations, trusted-local-code/administrator boundary, corpus retention and production controls remain unchanged. Database lifecycle/concurrency/API endpoints remain 4.3 and are not implemented. Next step is 4.2 review; no commit, push, general live inference or 4.3 work is authorized by this implementation.

## Phase 4.3 — FastAPI lifecycle and integration — 2026-11-29

- Milestone 4.2 accepted. **4.3 implemented and locally verified, awaiting review.** Added `GET /health`, `GET /ready` and `POST /api/v1/questions`; strict nested request/response schemas and fixed-code errors are documented in `docs/API.md` and OpenAPI.
- One dedicated worker initializes and reuses the local model, generation tokenizer, read-only PostgreSQL retriever and independently loaded citation references. One operation is admitted without a waiting queue; cancellation/caller timeout retains the slot until the worker completes. Shutdown drains work, closes the connection/executor and releases application model references. Startup/dependency failures remain unavailable until restart; health remains independent.
- Requests accept only a nonblank question (maximum 4,096 code points), with an 8,192-byte actual/declaration body limit before parsing, five-second body deadline and four HTTP question intake slots. Compressed bodies, extra fields/query parameters and invalid types reject safely. API SQL/connect timeouts are five seconds; lock timeout one second; caller waiting limits are 65 seconds for questions and 12 for readiness. Existing provider deadlines, budgets and zero retries remain unchanged. Responses are no-store; raw errors/validation values are suppressed. Uvicorn access logging is disabled to prevent raw URL/query-string disclosure.
- **Complete backend suite: 698 passed in 28.79 seconds, no skips**, including real local model/tokenizer opt-ins, isolated PostgreSQL and mocked LLM serialization. Coverage includes successful/partial/insufficient responses, exact citation spans, shared-resource reuse/cleanup, malformed/oversized/slow bodies, concurrency/cancellation/timeouts, unavailable dependencies, SQL timeouts, privacy/source/live-gate rejection, invalid citations/unsafe output and unexpected response fields. After access-logger hardening, targeted API/boundary/health verification passed **25 tests in 15.25 seconds, no skips**; the completed full suite was not repeated.
- Normal startup smoke against the real persisted 388-chunk corpus: **5.725 seconds startup, 761.11 MiB peak host RSS**, one model load, two query embeddings, **zero document embeddings and zero provider calls**. Two authorization-blocked question HTTP calls took **190.64 / 43.02 ms**; these are not live-answer latency measurements. Readiness succeeded without inference, privacy rejection returned 422, default real-source generation returned safe 503, and shutdown closed the connection/released resource references. Actual reader session confirmed `rag_reader`, five-second statement and one-second lock timeouts. Safe numeric report retained privately under ignored `data/evaluation/phase4-3/api-smoke.json`.
- Final checks: `pip check` and `git diff --check` pass; 32 changed/new files contain no configured secret values, and all 69 protected snapshot/benchmark files remain unchanged. Stopped the project database after verification; its corpus volume remains retained.
- No new dependencies, schema migrations, approximate indexes, authentication, conversation storage or frontend integration. Live inference remains **false**, default source policy **empty**, and all existing authorization/privacy/citation/output checks remain active. API readiness certifies local resources, not external permission, provider availability or answer correctness. Existing heuristic, semantic, quota, native-work cancellation, trusted-local-code and production limitations remain; see API documentation. No implementation blocker, commit or push.

## Phase 4 final independent approval and publication authorization — 2026-11-29

- **Phase 4 (4.1–4.3) passed final independent review and is approved by the user for the local MVP scope.** Final full backend verification: **698 passed in 27.07 seconds, no skips**; no critical/high/medium findings or local milestone blockers. Subsequent targeted API verification had also passed 25 tests without skips. Completed tests are not repeated for this documentation/commit task.
- Review confirmed transactional/idempotent corpus import, checksum-checked migrations and restricted database roles; exact retrieval with the frozen benchmark preserved; independent original citation references and unchanged privacy/source/output checks; shared API resources, bounded admission, cancellation handling, body/time limits and sanitized errors. The corpus remains three documents / 388 chunks and vectors / one active corpus; protected source/snapshot/benchmark files remain unchanged.
- Retained limitations: heuristic privacy/injection detection and lack of automatic semantic entailment guarantees; accepted MRR/annotation limitations; explicit restart after dependency failure; native work drains after caller cancellation/timeouts; provider quota pacing, backup/retention automation, hostile-local-administrator defenses and public deployment controls remain future work. Approval is local MVP acceptance, not public deployment, source redistribution or additional external transmission permission. Live inference remains disabled and the default source policy empty.
- User explicitly authorized the commit `feat(backend): integrate pgvector persistence and FastAPI endpoints` and a normal push to the existing GitHub remote, without visibility changes. This supersedes historical no-commit/no-push restrictions for this publication task only. Final candidate/staged audits exclude credentials, private documents/reports, downloaded models/tokenizers, processed corpora, vectors, caches and generated artifacts. Only reviewed source, tests, safe configuration templates and documentation are eligible; implementation is unchanged by approval recording.

## Phase 5 — local React chat and API integration — 2026-11-29

- **Implemented and locally verified; awaiting independent review.** User approved the complete frontend plan and additional UI requirements. Reused React/TypeScript/Vite/Tailwind and existing test dependencies, without new packages or backend code changes. No commit or push.
- Added a responsive light workspace, three editable example security questions, privacy guidance, a memory-only conversation display and clear action. The interface explicitly states that each question is independent and displayed history provides no backend context. No authentication, browser persistence, streaming, additional UI framework or complex animation.
- Added a small native-fetch API client and dedicated answer/citation component. Vite routes the existing health/readiness/question paths to loopback FastAPI; no CORS or backend policy changes. Sequential explicit connection checks distinguish local readiness from generation permission. Requests send only the original current question, omit credentials, reject redirects and use no-store caching. Local checks enforce nonblank/4,096-code-point input and the 8,192-byte serialized JSON budget; backend token and safety checks remain authoritative.
- Answer display shows individual claims, partial/insufficient-evidence notices, original source title/edition/PDF pages and expandable excerpts. Parsed HTTPS links without embedded credentials use opener/referrer protections. React escapes model/source text; no HTML/Markdown interpretation, generated media or unsafe URL anchors. Display-shape validation rejects malformed answers; numeric generation metrics are intentionally not displayed.
- Loading/admission controls prevent duplicate questions and readiness probes during a request. Fixed error messages cover busy/unavailable resources, rejected/oversized questions, disabled generation, invalid answers, provider/network errors and timeouts. Requests have explicit 5/15/70-second client deadlines; retries require user action. Client timeout/abort does not kill server work or release its admission slot.
- **Frontend: 35 tests passed**, including synthetic success/partial/insufficient responses, question-only payloads across exchanges, clear/remount behavior, duplicate admission, manual retry/recovery, Unicode/UTF-8/JSON-escape limits, malformed response rejection, unsafe content/URL handling, source links and timeout aborts. TypeScript checks and the production build passed. Production output is approximately 231.39 kB JavaScript / 72.63 kB gzip and 9.88 kB CSS / 3.17 kB gzip. **Backend health/request-boundary regressions: 7 passed**; the unchanged full backend suite was not rerun.
- **Real local integration: five checks passed** through Vite: frontend HTML 200, health 200/ok, readiness 200/ready, normal question 503/generation_not_enabled and extra history field 422/invalid_request; API no-store headers verified. Added reproducible `npm run test:integration` (expects local Vite/FastAPI/database and disabled inference). Browser verification confirmed editable examples, loading and the actual disabled-generation error. Desktop and narrow viewport layouts were visually checked; the narrow layout had no horizontal overflow.
- Corrected stale current-status wording in README, implementation plan, system design and database/API guides to reflect final Phase 4 acceptance and current Phase 5 review status. Historical dated milestone entries remain intact. Documented local startup, development/preview proxy behavior, checks, independent questions and production routing limitations.
- Live inference remains **false**, default source policy **empty**, and all accepted backend privacy/source/provenance/citation/output protections unchanged. No source downloads, migrations, corpus import, document re-embedding, external LLM requests, model/policy changes or new permissions. Success displays were tested using synthetic fixtures, not real live generation. Contextual advice, Markdown rendering, conversation context, public hosting and broader semantic/security evaluation remain outside this milestone; citations do not establish semantic support.
- Final candidate audit covered all 14 changed/new files: no configured backend credentials, personal machine paths or generated artifacts; `git diff --check` passed. Backend source and data files are unchanged. The local database, FastAPI and Vite were left running on loopback for review.
- Next step: independent Phase 5 review. Do not enable inference, commit/push or start Phase 6 without further authorization.

## Controlled private interactive inference — 2026-11-29

- **Implemented and focused regressions verified; awaiting review/manual testing.** The user explicitly approved private interactive processing of nonsensitive questions and selected excerpts from the three previously reviewed exact OWASP PDF editions/hashes, the recorded attribution/private-use conditions and the previously confirmed Global ZDR organization. Also approved a 65-second interval and 20-attempt session cap. This extends the historical fixed-case transmission scope; it is not public release, new-source, sensitive-data or broad evaluation authorization. No new live provider calls, commit or push.
- Added strict backend-only `LOCAL_LIVE_INFERENCE_ENABLED=true|false`, read once by the existing secret-safe settings loader. Default is false; empty/invalid values fail closed, process overrides retain precedence and enabled use is pinned to the approved GPT-OSS-120B. No ignored environment file was edited or enabled. The legacy false constant is now a default, not a mutable switch; live transport requires explicit settings plus a local session. Credentials remain backend-only; HTTP requests cannot install policy, settings or transport.
- Default source authorization remains empty. Enabled API startup explicitly passes only the fixed LLM 2025, AISVS 1.01 and Agentic 2026 `(source_id, edition, original PDF SHA-256)` tuples through the existing RAG interface. Source identity drift remains unauthorized; neither retrieved metadata nor new document versions can extend permission. Preserved the original license ledger/notices and Agentic attribution ambiguity; no inventory/snapshot/source changes or automatic hash refresh.
- Added one small standard-library `LiveSession` helper. A locked monotonic counter admits at most 20 dispatch attempts, at least 65 seconds apart, immediately after actual serialized-request budget validation. Privacy/source/provenance/budget failures before dispatch consume no allowance; attempted HTTP failures and rejected outputs do. No admission queue, sleeps, retries, repair or fallback. Existing single-worker cancellation/draining behavior remains intact. The session is per backend process, not browser tab; clearing chat/reloading does not reset it. Restart resets the local session but never provider quotas.
- Provider response hooks retain only bounded parsed cooldown state from numeric Retry-After and token/request reset headers when remaining quota is insufficient. These may extend but never shorten the 65-second minimum. Unusable quota information or a rate-limited reply without usable delay pauses that session until review/restart. Fixed 429 codes distinguish `generation_rate_limited` (sanitized numeric Retry-After when known) and `generation_session_exhausted`. Input reservation/completion/total/byte ceilings remain 5,500/2,048/7,548/65,536; exact tokenizer/schema/framing and usage-overrun checks remain unchanged. Local pacing cannot guarantee shared organization quota or universally exact provider token accounting.
- Added loopback-peer, exact local Host/Origin and browser cross-site rejection before body processing. Unexpected access gets fixed 403 `local_access_only`; forwarded headers cannot grant application approval. Documented loopback binds, one worker and `--no-proxy-headers`, with no public tunnel/proxy. This is local development, not authentication or a sandbox against hostile local programs. Existing body/intake/SQL/deadline limits, read-only role, privacy heuristics, narrow instruction exceptions, independent provenance/citation verification, safe output, tracing/log suppression and HTTPS/zero-retry transport protections are preserved.
- Readiness adds only `generation_enabled`; it never probes Groq or exposes credentials. Frontend checks that boolean and shows enabled/disabled/unavailable status accurately. Enabled notice identifies external question/excerpt processing and limits. Rate/session errors are controlled text; bounded cooldown seconds are displayed, with explicit manual retry only. Conversation memory, question-only payload and safe source/model rendering remain unchanged.
- **283 focused backend cases verified with no remaining failures/skips:** 128 opt-in/session/provider/budget/health/boundary cases; 136 existing prompt/privacy/adversarial regressions; 19 real-disposable-PostgreSQL FastAPI cases, including synthetic opted-in startup/fixed policy and cooldown. Existing API cancellation harnesses were updated to use allowed loopback addresses; their two targeted reruns passed. The adversarial-validator subprocess requires backend working directory; its targeted rerun passed there. All generation used synthetic transports; provider unit/RAG tests deny sockets and API tests deny live HTTP. The unchanged broader backend suite was not repeated.
- **Frontend: 37 tests passed**, TypeScript checks and production build passed. Added enabled-status refresh and cooldown/session-error coverage, retaining existing safe-rendering/history/input cases. `pip check` and `git diff --check` passed. No dependencies added. The disabled-only integration script now checks readiness's false generation status before reaching its question checks; do not run it in an enabled manual session.
- Added `docs/LOCAL_INFERENCE.md` with exact opt-in/disable/restart steps, source hashes, attribution conditions, quota semantics, failure handling and remaining limitations. Updated README/API/system design/implementation plan. Stopped the previously agent-started backend and Vite for a clean operator restart; the existing local database remains running. No enabled server was started and no startup/provider smoke call was made.
- Remaining limits: sensitive-data/injection detection is heuristic; do not submit sensitive information. Arbitrary legitimate question/evidence combinations can still fail unchanged content/budget checks. Citations do not establish semantic support. Quota/account/ZDR status is operator-confirmed, not authenticated by readiness; usage elsewhere, process restarts and daily limits remain the operator's responsibility. Public redistribution/hosting, persistent conversations, streaming, authentication and contextual advisor work remain out of scope.
- Final audit covered all 28 changed/new source/documentation files and the built browser bundle: no configured backend credentials, personal machine paths or generated/data candidate files. Effective settings loading confirmed inference remains false. Original data files and ignored credentials/configuration were not modified.
- Next step: review the changes, then the user may explicitly opt in and restart for authorized manual testing using LOCAL_INFERENCE.md. No live provider call by the agent, commit/push or Phase 6 implementation is authorized by this task.

## Phase 5 final independent review — 2026-11-29

- **Review decision: APPROVED for the authorized local MVP scope**, including the React chat interface, FastAPI integration and controlled private interactive inference extension. No actionable blocking defects or critical/high/medium findings identified against the approved scope. This review decision is not public/production release, blanket semantic/security certification, permission for additional agent-originated live requests or authorization to commit/push. User acceptance/publication remains a separate step.
- Reviewed the final actual diff and all new files: responsive chat, editable examples, privacy/context notices, memory-only display, one-question API payloads, readiness/enabled status, loading/errors, partial/insufficient responses, display-shape validation, and plain-text React rendering. Citation titles/editions/PDF pages/excerpts remain readable; only parsed HTTPS links without credentials become anchors, with opener/referrer protections. No generated HTML/Markdown, remote media, persistent history or key-bearing frontend request was introduced.
- Confirmed default-off strict backend startup opt-in and frozen settings; live transport also requires the trusted session. Startup selects only the three exact approved source/edition/PDF-hash tuples, independently of retrieved metadata; default source policy remains empty. Source authorization, original top-five evidence, narrow reviewed-passage exceptions, sensitive-data checks, original-reference provenance, passage-ID citations, structured output and all-or-nothing rejection remain enforced. Secrets remain backend-only. Local peer/Host/Origin controls, request bounds, read-only SQL, admission/cancellation/draining, fixed endpoint/TLS/no-proxy/no-redirect behavior, tracing/log suppression and zero retries are preserved.
- Confirmed 65-second minimum monotonic pacing, a 20-attempt per-process cap and atomic admission after actual serialized-budget checks. Failures after dispatch consume allowance; earlier privacy/source/provenance/budget blocks do not. Longer bounded provider cooldown/reset data cannot shorten the minimum; unusable necessary quota data stops further session use. Fixed 429 errors and sanitized Retry-After reach the UI without provider error disclosure or automatic retry. Browser clear/reload cannot reset backend limits. Existing 5,500/2,048/7,548 token and 65,536-byte reservations remain unchanged.
- **Final frontend suite: 37 passed.** `npm run typecheck` and `npm run build` passed. **Final complete backend suite: 723 passed in 26.65 seconds, no skips**, with real previously acquired local embedding/tokenizer opt-ins and isolated disposable PostgreSQL tests enabled. The review runner forced live inference off in its own process and denied real HTTP transport; recorded **zero live-HTTP dispatch attempts**. All provider generation remained mocked. `pip check` and `git diff --check` passed; no dependency changes or additional live provider calls during review.
- **Three user-reported manual live end-to-end smoke tests succeeded:** (1) prompt-injection knowledge and mitigation guidance; (2) least-privilege and human-approval implementation guidance; (3) an unsupported compliance assessment correctly produced insufficient evidence. These are recorded as user-reported observations, not independently inspected answer transcripts, comprehensive answer-quality measurements or a security success rate. No prompts, source excerpts, answer transcripts, account identifiers or keys are copied into the public record.
- Repository audit covered all 28 changed/new candidate source/documentation files and built browser assets: no configured backend credential values, personal machine paths or unnecessary generated/data artifacts in the candidate set. Environment files, build output, processed sources and model/tokenizer artifacts remain ignored; nothing staged. All **141 captured implementation, test, configuration, source-inventory and processed-source file hashes**, including ignored environment files, remained unchanged throughout review. The full-suite database fixture used disposable test databases; the operator's live backend/configuration were not restarted, enabled, disabled or edited by this review.
- **Nonblocking existing limitations/future scope:** heuristic privacy/injection checks and possible false rejections; citation provenance does not prove semantic support; the accepted retrieval MRR/annotation limits remain. Limits are process-local and resets/shared organization traffic do not reset or certify Groq quota; ZDR/account state remains operator-confirmed. Conversation context, persistent history, streaming and authentication were intentionally excluded. Broader answer/security evaluation belongs to Phase 7; public hosting, attribution/Agentic ambiguity resolution and source redistribution remain separately gated. None is a newly identified local Phase 5 blocker.
- Updated current README, implementation-plan, system-design and local-inference status summaries for the final review decision while retaining historical dated entries. Implementation code/tests, ignored configuration and source artifacts were not modified. No commit, push, extra live provider call or Phase 6 work performed.

## Phase 5 user acceptance and finalization — 2026-11-29

- **Phase 5 is complete, independently reviewed and accepted by the user for the authorized local MVP scope**, including the React interface, FastAPI integration and controlled private interactive inference. All three user-reported manual live smoke tests succeeded, as recorded above. The final accepted checks remain **723 backend tests, no skips; 37 frontend tests; TypeScript checks and production build passed**. Full suites were not repeated for this documentation/publication task.
- User explicitly authorized the Conventional Commit `feat(frontend): implement secure chat interface and local RAG integration` and a normal push to the existing GitHub repository/main, with no visibility change. This supersedes prior no-commit/no-push restrictions for the approved Phase 5 publication only; no new feature, provider request or Phase 6 work is authorized.
- Disabled `LOCAL_LIVE_INFERENCE_ENABLED` in the existing ignored backend environment, preserving unrelated settings/credentials and file permissions. Stopped the verified project FastAPI/Vite processes; no listeners remain on the documented backend/development/preview ports. Database/corpus data remain retained. The opt-in remains default-off; any future authorized manual session requires explicit enablement and restart under the documented private scope.
- Final candidate audit includes every approved changed/new source, synthetic test, safe environment example and documentation file. Configured credentials, actual personal machine paths, raw/private documents, corpus/vector/model/tokenizer artifacts, build/cache output and generated evaluation/transcript data are excluded. Environment and generated-data ignore rules remain intact. Only metadata/source identifiers and approved synthetic fixtures are eligible, with no source paragraphs or live answer transcripts introduced.
- README now records accepted Phase 5 status and uses visibility-neutral repository wording; this task changes no GitHub visibility setting. Implementation remains the independently reviewed version. Existing semantic/privacy/retrieval/quota/licensing/public-release limitations are retained; publication of application source does not authorize public inference or corpus redistribution. Commit hash, clean-tree and remote-main synchronization are verified after publication and reported in the final response.

## Public-facing documentation reorganization — 2026-11-29

- User approved a documentation-only reorganization after acceptance and committing of Phases 0–5. Preserved existing application directories, architecture, dependencies, security controls and default-off local inference. No CONTRIBUTING.md, SECURITY.md, GitHub Actions workflow, screenshot directory or image asset was added; no commit, push or visibility/metadata change.
- Reworked README from **529 to 152 lines** into a visitor-oriented overview, screenshot review placeholder, implemented features, simple Mermaid request-path diagram, stack, dated verified results, prerequisites/setup, canonical documentation navigation, knowledge-source conditions, security limitations, short roadmap and contribution/license guidance. Quickstart now explicitly requires separately obtained PDFs, prepared local model/tokenizer assets and database import before readiness; disabled inference and stateless/display-only history are clear.
- Added [TECHNICAL_REFERENCE.md](TECHNICAL_REFERENCE.md), with a first-time preparation checklist, preserved detailed extraction/chunking/embedding/generation/index/query commands and data contracts, tokenizer acquisition, synthetic RAG examples, Python entrypoints, file map, checks and historical observations. Its final preservation map identifies the destination of every original README section. Existing database/API/private-inference guides remain authoritative for those operations; architecture/security/benchmark/license and dated progress documents retain their existing subject ownership instead of being copied wholesale.
- Explicitly labeled historical Phase 3 mock-only transport and model-copied-citation states, early test totals/performance measurements and former authorization prerequisites. Kept the current passage-ID verifier, backend-only opt-in and exact private scope distinct. Updated API/database preparation cross-links and design/security/phase-plan scope notes; corrected the former planned-context wording to describe current stateless questions.
- Extended AGENTS.md with concise README ownership, canonical technical documentation, preservation/mapping of removed material, dated evidence, reproducible setup/check instructions, Conventional Commits, screenshot/publication audits, synchronized docs and limits on documentation overhead. These standards apply regardless of actual repository visibility.
- Preserved latest verified evidence without rerunning it: **723 backend tests with no skips, 37 frontend tests, TypeScript/build/dependency checks**, dated 2026-11-29; frozen held-out Hit@5 **93.33%**, MRR@5 **0.6333** (below the accepted 0.75 target) and provenance **100%**. Retained incomplete-label/genuine-miss caveats and the distinction between retrieval evidence, mocked tests and three user-reported live smoke tests. Historical five-case/21-citation findings and the minor semantic qualification remain documented. Earlier rounded 93.3% is expressed as 93.33%; illustrative commit examples are current guidance rather than archived commands.
- Documentation-only checks: all **39 original shell-command lines** remain discoverable in the canonical documentation; original technical inline identifiers and numeric observations are retained, with the explicit rounding/example-message equivalences above. **116 relative Markdown links/anchors** and fenced blocks checked offline; no active image link points to an absent screenshot. Application/dependency/source and ignored environment hashes are unchanged across **85 protected files**. `git diff --check` passed. No application test suite, dependency installation, asset acquisition, external-link HTTP probe or live provider call was performed.
- Publication concerns retained: actual screenshots need privacy and source-license/attribution review, including the Agentic ambiguity, before adding/publishing them. Private inference approval does not grant public excerpts/corpus redistribution. A private vulnerability-reporting channel and any later SECURITY.md remain deferred decisions before public release. Installation/runtime support beyond the recorded platform is not newly verified; local setup still requires the separate artifacts and operator account/rights conditions documented in the guides. External provider/license statements retain their dated review scope, not a new terms or legal verification.

## README presentation and genuine preview capture — 2026-11-29

- Refined the approved README introduction around product use: exploring AI security questions and inspecting OWASP evidence. Replaced internal phase/acceptance language with functional local MVP status, removed the documentation-update note and internal phase numbers from the short roadmap, and retained dated test/retrieval results and all evidence limitations. Current README is 163 lines including the genuine preview and inactive future-image captions.
- Corrected the Mermaid request path against `generation.prompts.prepare_request` and `generation.rag.answer_question`: question validation/privacy precede local retrieval; exact source authorization, outbound/evidence privacy, independent provenance and serialized-request budgets precede Groq; citation/output verification follows inference. Application implementation was not changed.
- User clarified that the three earlier live smoke-test screenshots were not saved and requested fresh preview captures. No existing screenshot files were found in the workspace, and the available preview tab contained no retained answer state. The three past live responses cannot be reconstructed by the current default-off preview. No fixtures, fabricated model replies or edited DOM content were substituted, and no new provider request was made. Capturing those specific answer states remains subject to separate live-request authorization and source-publication review.
- Started the existing local database (without image pulls, migrations/imports), FastAPI with a process-only `LOCAL_LIVE_INFERENCE_ENABLED=false` override, and the existing production bundle via loopback Vite preview. Browser showed local resources ready and inference disabled; only normal health/readiness probes occurred, with no question submission. Captured a genuine welcome screen with original example buttons, empty composer, privacy guidance and context/quality notices.
- Added the reviewed app-only image at `docs/screenshots/chat-welcome-local-inference-disabled.png`: 1040 × 1152 pixels, 309,811 bytes. Native browser clipping removed surrounding browser/desktop content while retaining the complete application workspace. Browser screenshot output was JPEG; conversion to RGB PNG used existing Pillow with lossless compression, no resizing/quantization or generative edits. Pixel equality against the decoded original capture and empty PNG metadata were verified. No source excerpts, model answers, credentials, personal information, desktop/tabs/paths or third-party imagery are visible; the capture contains repository-authored UI content only.
- README embeds that welcome image with descriptive alt text and an accurate disabled-inference caption. Recommended it as the current primary preview; retained inactive future filenames/captions/alt text for a prompt-injection response, least-privilege/human-approval guidance and insufficient evidence. After separately authorized capture and licensing approval, a cited prompt-injection response can become primary, with least-privilege and insufficient-evidence examples under an expandable section. Standard capture viewport is 1280 × 1200, with the same app boundary/width; preserve readable text and necessary notices rather than truncating long claims to force equal heights.
- Screenshot/source publication remains separate from private processing approval. OWASP excerpts or adapted answer material have not been added; the existing CC BY-SA attribution/notice/change requirements and Agentic attribution ambiguity remain unresolved for such public images. No new legal/terms assurance is claimed. Actual live-response image review is still pending because those images do not yet exist.
- Stopped the temporary preview/backend/database afterward, restoring their previous stopped state; ignored environment files and the default-off setting remain unchanged. Ran documentation link/anchor/fence, preservation and scope checks only, plus screenshot pixel/metadata checks. No full test suite, dependency/build change, live Groq call, commit, push or repository visibility change.

## Supplied live-test screenshot preparation and publication review — 2026-11-29

- User supplied the three genuine live-test PNGs and requested replacement of the earlier welcome capture, preserving attachment order as `prompt-injection-guidance.png`, `least-privilege-human-approval.png`, `insufficient-evidence.png`. No screenshots were captured and no server/inference/provider call was made. Removed only the previously generated welcome PNG; original supplied images were read-only and retained unchanged.
- Visual privacy review found no visible secrets, personal information, account identifiers, local machine paths or browser/desktop chrome. All inputs contained EXIF/XMP metadata, removed from the prepared copies. Pixel-preserving PNG compression kept text at native resolution; first two remain 1029 × 914, third is 1029 × 554 with 10 pixels of matching outer background on each side. No application pixels were changed/rescaled, no text was rewritten, and no generative editing occurred. Prepared sizes are **117,310 / 129,078 / 40,605 bytes**, versus **138,845 / 151,315 / 52,370 bytes** originally. Decode/pixel equality, absent output metadata and unchanged original hashes were checked.
- **Publication hold reported before adding affected content:** first image contains potentially adapted LLM Top 10/AISVS guidance; second contains potentially adapted Agentic Top 10/AISVS guidance, including the unresolved Agentic attribution issue. Existing private processing approval does not itself clear public screenshots/transcripts. Neither response screenshot was added to the repository; optimized named copies remain in a private temporary review directory. This is not a conclusion that all generated answers/factual ideas are copyrighted adaptations; the public attribution/license/ShareAlike treatment and project release decision remain unresolved.
- Cleared and added only `docs/screenshots/insufficient-evidence.png`: it shows the nonsensitive user question and fixed application notice, with no source excerpt or model-authored answer. README removes the obsolete welcome reference and screenshot placeholders, and uses a real expandable “More examples” section for that image. The requested primary prompt-injection and least-privilege image links remain withheld with a concise pending-review explanation rather than broken images.
- Added [screenshot review and proposed release package](TECHNICAL_REFERENCE.md#screenshot-publication-review), with descriptive captions/alt text for all three, source credits/URLs, CC BY-SA conditions, modification/no-endorsement wording and the outstanding Agentic decision. It is a proposal for review, not an applied source-publication authorization or a change to the MIT application license. Input captures 1/2 show excerpts/partial viewport content; do not manufacture omitted headers or imply a full response is visible.
- Documentation/image checks only: relative image/link targets, obsolete active references, PNG pixels/metadata/size, source-file integrity, unchanged implementation/configuration and no staged changes. No new dependency, application/security modification, live inference enablement, additional Groq request, commit, push or visibility change. Remaining work is the explicit source-publication/attribution decision before the two held images can become the primary and second expandable example.

## Official source attribution and screenshot-license publication recommendation — 2026-11-29

- User requested a fresh official-source/CC review and exact missing publication notices, with screenshots 1/2 held until approval. Verified official resource pages, current AISVS frontispiece/license and CC BY-SA 4.0 legal code. Read-only official downloads of all three PDFs match every previously pinned SHA-256 and byte count. Extracted/rendered and visually checked LLM/Agentic PDF p.2 and AISVS PDF p.6 in a private temporary directory; no source PDF/license-page image was added to Git.
- Existing README/manifest/private-inference/historical review already identify OWASP Foundation, the GenAI project/ASI, The AISVS Project and their contributors, exact editions, CC terms and non-endorsement. These records largely suffice for source identification and existing local/private use. The missing public layer is a scoped screenshot license, exact AISVS copyright line, discoverable original notice/creator/disclaimer links, modification statement and the explicit Agentic attribution decision. No manifest or historical source approval was altered and no duplicate source roster/NOTICE file created.
- Added the missing package by replacing the broad provisional release bullets in TECHNICAL_REFERENCE.md with one verified credit/notice table, applicable CC §§2–3 requirements, per-image recommendation and exact draft public notice text. AISVS notice confirmed as “Copyright © 2025-2026 The AISVS Project.” LLM/Agentic license pages carry no separate PDF copyright-year line; the website's ©2025 Foundation footer is not assigned to those PDFs. Editions/dates remain distinct from build/upload labels. Resource-page Agentic download timed out, but its direct official PDF succeeded with the exact pinned hash.
- Recommend screenshot 1 for publication on approval under a conservative asset-specific CC BY-SA 4.0 package with LLM/AISVS credits. Screenshot 2 is conditionally recommended under the same package plus actual Agentic title/project/credit links and verbatim retention/disclosure of its inconsistent asset-name instruction. Explicit document-level CC permission remains present; treating the mismatch as reasonably attributable is a documented interpretation, not publisher clarification or a waiver. The more certain alternative is publisher clarification; otherwise keep image 2 held. No external contact was sent.
- Clarified that not all AI answers/factual ideas are necessarily adaptations and technical PNG preparation alone is not an adaptation. Proposed CC licensing covers the project's rights in those two image adaptations/contributions with source CC rights retained; it does not relicense MIT code or independent documentation. The existing insufficient-evidence image contains no model/source answer and remains under the repository-authored material's MIT scope. README gains only canonical notice links and the license-boundary clarification.
- All notices remain **proposed, not approved/applied**; both response images remain outside the repository and redistribution flags remain false. Updated documentation checks only; no application/configuration/dependency changes, new captures, inference enablement, provider request, commit, push or visibility change. Await the user's publication/asset-license/Agentic-treatment decision before adding images.

## Screenshot publication approval and final repository audit — 2026-11-30

- Applied the maintainer-approved screenshot-specific release package. Added `prompt-injection-guidance.png` and `least-privilege-human-approval.png`; retained `insufficient-evidence.png`. README shows the first as the primary preview and the other two in expandable examples, with descriptive alt text, excerpt captions and canonical notice links. Removed obsolete active holds/placeholders; earlier dated preparation/hold decisions remain historical records.
- Activated the detailed [asset notices](TECHNICAL_REFERENCE.md#screenshot-publication-notices), source/project/contributor credit links, exact AISVS copyright, modifications, disclaimers and no-endorsement wording. The two response PNGs use CC BY-SA 4.0; application code and independent documentation remain MIT. The unclarified Agentic asset-name mismatch is disclosed under the approved approach, not presented as publisher-resolved. The private-inference guide now identifies this narrow screenshot exception; source-manifest corpus redistribution flags remain unchanged.
- Audited all 9 locally reachable commits and 164 unique reachable blobs, plus the 99-file tracked/untracked publication candidate. No configured credential values, provider tokens, private documents, model artifacts or generated evaluation transcripts were found in that scope. Key-marker/path findings were synthetic test fixtures; email findings were reserved test addresses, GitHub noreply identities or reserved `.invalid` historical identities. All raw commit objects passed credential/personal-path checks. No exact contiguous 20-word source-PDF overlap was found in repository text/history; this supplementary check does not determine copyright status.
- Rechecked screenshot integrity, readable native dimensions, metadata removal and file sizes; original application pixels remain unchanged. The three PNGs are the only added binary assets. Checked documentation links/anchors/fences and original README information preservation. Corrected the stale Phase 3 status heading above while retaining its historical text. Application, dependency, configuration, source-manifest and MIT-license hashes remain unchanged.
- No genuine repository-publication blocker identified within this audit scope. Publisher clarification of the approved Agentic attribution ambiguity would reduce remaining uncertainty. This is a local MVP, not a public service deployment; licensing/approval of additional source content remains separate. These checks cannot guarantee the absence of every possible secret or third-party rights issue.
- No full suite reruns, server startup, screenshot capture, inference enablement, live provider call, commit, push or visibility change. Next step: maintainer review and explicit approval of the publication candidate.

## Approved publication preparation and reporting instructions — 2026-11-30

- Maintainer approved the final README, technical reference, screenshots and publication audit, and authorized the documentation/screenshot commit and normal push to existing main using `docs: prepare repository for public release`. Repository visibility must remain private; the maintainer will perform any later visibility change manually.
- Reconfirmed the same documentation/screenshot candidate and unchanged protected application/dependency/configuration/source files. Reviewed documentation and reachable history for confidential commercial strategy/private business plans: no such content identified; public project objectives, technical roadmap and synthetic privacy examples remain intentional portfolio material. The earlier credential/artifact/licensing audit remains applicable.
- GitHub CLI is unavailable and the in-app browser is signed out. Access to Chrome was not approved; approval to use the existing Git credential for the GitHub settings API was declined. No private-reporting or visibility setting was changed. GitHub documents private vulnerability reporting for public repositories; README now instructs enabling it after publication and using Security → Report a vulnerability only once enabled. It continues to prohibit public disclosure of vulnerability details/sensitive material. Reporting enablement remains an explicit maintainer follow-up, not a claim of an active channel.
- Repeated documentation/link/preservation, asset and candidate-scope checks only. No full test suite, application modification, new screenshot capture or provider call. Commit/push outcome and local/remote synchronization are verified and reported after the commit rather than embedding its own hash in this log.

## Phase 5.5.1 — Technical debt findings 1–5 — 2026-11-30

- Implemented the approved first cleanup batch; awaiting user review, with no commit/push. Findings 6–9 remain deferred. Fixed-case observations/citation diagnostics, storage association validation, reference loaders and disabled-mode key requirements retain their runtime implementation. No dependency, feature, benchmark, source policy or architecture expansion.
- Moved six shared fixtures into `tests/conftest.py` and plain synthetic builders/invocation helpers into `tests/support.py`. Removed all imports between test modules, including the function-local import. Preserved function/module fixture scopes, explicit real-asset opt-ins, unit-module socket denial and uniquely named disposable database isolation. Merged the two equivalent network-denial fixtures; SQL integration retains database access. No test framework or generic fixture factory introduced.
- Reused the existing RSS reporter, removed the unused `LocalEmbeddings.embed_chunks()` API and kept source-view/forward-token regressions through `prepare_chunk_input()` plus `embed_documents()`. Existing corpus-generation tests continue to exercise the real source-bound path. Removed the misleading legacy live-gate constant; the strict settings field defaults directly to false. Removed repeated constant assertions and renamed four historical gate/factory tests, retaining default-denial, opt-in/session, transport-construction, zero-retry and HTTP/RAG security checks.
- Runtime source: **38 files / 4,826 lines → 38 / 4,809**. Test/support source: **23 files / 5,502 lines → 24 / 5,527**, including frontend tests and the added plain support module. Backend test functions remain **290 → 290**; collected backend cases **723 → 723**, frontend cases **37 → 37**. Counts are physical lines; shared fixture wiring adds a small number of test lines while removing cross-test dependencies. No test function was deleted solely to reduce counts.
- Simplified SYSTEM_DESIGN, SECURITY_AND_EVALUATION and IMPLEMENTATION_PLAN from **612 to 400 lines** combined. Current controls/contracts replace repeated intermediate milestone narratives; historical decisions/results remain in this dated log, evaluation guide and technical reference. Preserved the original README's 39 shell-command lines and all numeric values across canonical docs. Kept extraction/model/provenance/budget limitations, the missed MRR target, annotation caveats, semantic wording qualification and screenshot/source licensing. Corrected the deferred GitHub Actions claim, publication status and obsolete gate wording. Added Phase 5.5/5.5.1 and explicit deferred findings to the roadmap. AGENTS renames Repository standards and removes the duplicated no-commit-credentials clause while retaining no-exposure/no-secret-commit rules.
- Backend verification: initial artifact-enabled run **681 passed, 7 sandbox process-monitoring failures, 35 database skips**. Re-ran only those **42 cases** with process-monitoring access and the existing database/disposable test DSN: **42 passed**, resolving all failures/skips across **723 distinct cases**. One additional targeted reference-loader case passed after correcting its final nested helper import. Existing database was already running and left in that state; test databases were dropped. No live Groq/provider request, asset download, corpus import/migration against the application database, dev server or inference enablement.
- Frontend **37 passed**; `npm run build` passed TypeScript (`tsc --noEmit`) and production build. `pip check` passed. Relative documentation links/anchors/fences and preservation checks passed. All **56 protected runtime/frontend/dependency/benchmark/source files** outside this batch's three runtime edits retain baseline hashes; source snapshots, frozen dataset and policies are unchanged. Full suites were not repeated after passing; the targeted reruns addressed environment restrictions and the one subsequent import correction.
- Remaining debt: approved analysis findings 6–9 need separate review/authorization; legacy memory retrieval remains intentional for benchmarks/import validation. Broader semantic/adversarial evaluation, extraction isolation/fidelity limits and retention policy remain future work. Next step: user review of this uncommitted batch.

## Phase 5.5.2 — Technical debt findings 6–8 — 2026-11-30

- Phase 5.5.1 passed independent review. Implemented findings 6–8 incrementally after checking call sites and dependencies; this new batch awaits review. Finding 9 is explicitly unchanged. No commit/push, new dependency, live inference, provider call, corpus rewrite or benchmark-label change.
- Historical case-4 observations now use explicit `generation.evaluation.answer_case4` / `generate_case4` entry points. Removed `case4_observation` parameters, historical validation and sink branches from normal generation functions. Preserved exact frozen question/system/role validation, pre-rejection marker/refusal observations, fixed flag/code retention, sanitized failures and all ordinary RAG/provider gates. General citation diagnostics moved to `generation.diagnostics`. A small private ContextVar observer seam is justified by preserving pre-rejection observations without storing raw replies, changing global functions or duplicating the RAG pipeline. It defaults inactive, has no HTTP/CLI/environment configuration, resets on failure and isolates concurrent/ordinary calls; it grants no transport/source permission.
- Extracted `embeddings.validation.validate_corpus`: validates the existing snapshots, unique/cardinal IDs, source/input/configuration/token/vector bindings and ordered association digest, returning plain entries and the computed digest. Only `build_index` constructs LangChain Documents/store and performs store-specific readback. Import, idempotent readback and PostgreSQL startup consume plain validation output. Kept original error codes, query ranking, corpus ordering and independent filesystem checks. Regression guards forbid memory-store construction on database paths, reject post-validation configuration drift and preserve the verified metric digest despite later mutation of the input metrics dictionary.
- Consolidated original reference loading in `embeddings.preflight.load_references`. The benchmark uses an alias and RAG retains a thin error adapter. The stronger empty/duplicate-source and duplicate-chunk guards apply to both; corrupt snapshots retain the prior RAG error type/code. Calls reload fresh original records/pages independently of retrieved metadata; no shared reference cache or provenance-trust shortcut. Added tests for invalid inputs, snapshot failure and cross-call isolation.
- Metrics against the reviewed uncommitted 5.5.1 baseline: backend runtime **34 files / 4,392 lines → 36 / 4,471**; backend test/support **23 files / 5,316 lines → 23 / 5,443**. Backend test functions **290 → 296**, collected cases **723 → 732**. The two new runtime modules separate diagnostics and validation; normal provider/RAG source together shrinks **476 → 454 lines**. Total source grows to preserve useful evaluation capabilities and explicit independent checks, rather than deleting coverage or hiding them in a generic framework. Counts are physical lines; no performance improvement is claimed.
- Targeted regression evidence covers **411 distinct cases**, all passed: 276 evaluation/provider/RAG/local-policy cases, 69 indexing/corpus/retrieval cases, 18 storage/PostgreSQL cases, 29 evaluator/reference-loader cases and 19 FastAPI cases. Initial unit runs deferred four real-local-asset cases; all four subsequently passed in the 23-case API/local-assets group with both asset opt-ins. Added six test functions/nine cases. Targeted reruns of the 20 index cases and two database import/parity cases checked the final digest-return adjustment; no full suite was repeated. Remaining 321 cases were outside this batch's targeted runs; their Phase 5.5.1 evidence is not presented as a new complete-suite run. Frontend source/configuration is unchanged, so its prior 37 passes/typecheck/build evidence was reused.
- PostgreSQL checks used uniquely named disposable test databases; the existing healthy application database/container was left running and test databases were removed. Providers stayed mocked; local model/tokenizer checks used existing artifacts without downloads. Settings/key loading, strict transport gate, evidence/output verification and chunk-snapshot validation retain identical ASTs. All 80 other baseline files (including earlier 5.5.1 edits, frontend/dependencies, policies, sources and evaluation data) retain hashes. Documentation links/anchors, original README command/numeric preservation and whitespace checks passed.
- Corrected the nonblocking review heading to In-memory retrieval. AGENTS now permanently requires checking existing functionality, simplest maintainable solutions, avoiding duplicates/abstractions/dependencies, reviewing debt before completion, preserving security/tests/evaluation and approval for unrelated refactors. Updated architecture, database setup, technical reference, security guide and implementation plan for the new boundaries/entry points. Historical results, licensing notices and limitations remain intact.
- Remaining limitations: finding 9's nonempty-key requirement when inference is disabled; historical evaluation is still a narrow trusted-Python probe, not an accuracy/security benchmark; private observer registration assumes trusted Python code. Source rights, heuristic privacy/injection limits, semantic support, extraction isolation/fidelity and retention policy remain as documented. Next step: independent review of Phase 5.5.2; no feature expansion or publication action is authorized.

## Phase 5.5.3 — Optional offline credentials and final verification — 2026-11-30

- Phase 5.5.2 passed independent review. Implemented finding 9: offline settings accept `GROQ_API_KEY` absent/empty as None, with the inference flag still strictly false by default. Enabled settings require a valid explicit key. Configured keys retain the existing nonempty printable-ASCII/512-character validation; this checks configuration, not provider authentication or organization/ZDR state. The provider gate rechecks explicit credentials before constructing transports/clients, including trusted model-copy/mock seams, preventing SDK environment fallback. No placeholder credential is synthesized. Invalid opt-in/model settings still fail closed.
- Privacy skips only comparison with a nonexistent configured key; generic secret/PII/classification/Unicode/instruction checks remain unconditional as before. Empty process values override file credentials instead of falling back. Preserved exact source authorization, reviewed-passage bindings, independent provenance, citation/output checks, budgets, pacing/cooldown, session caps, tracing/log suppression, endpoint/TLS/no-proxy/no-redirect controls and zero retries. No dependency or architecture change.
- Updated the existing precedence test for the intentional offline-empty behavior; retained malformed-key cases under explicit opt-in. Added five test functions/nine cases covering absent/empty offline settings, enabled-key validation, flag/session combinations, trusted-validation bypass, ambient SDK credentials, mock construction and API startup/privacy/default authorization without a key.
- Ran the complete backend suite **once: 741 passed, no skips/failures, 34.19 seconds**, with existing local model/tokenizer assets, both opt-ins, uniquely named disposable PostgreSQL databases and mocked providers. External Python socket connections were blocked; process monitoring/database access ran outside the sandbox. All 321 cases not rerun in 5.5.2 are included in this complete run. Ran the complete frontend suite **once: 37 passed**. `npm run build` passed TypeScript (`tsc --noEmit`) and production build; `pip check` and `npm ls --depth=0` passed. No full suite was repeated after passing.
- Reproduced the frozen **40-question / 200-result** benchmark once per backend. Memory matches `data/retrieval/evaluation-v1.json` and PostgreSQL matches the prior `data/evaluation/phase4-2/postgres.json`: dataset/configuration/snapshot identity, ranked IDs, citation coordinates/provenance and quality metrics unchanged; all **200 scores per backend exactly equal** their respective original values. Original reports/dataset remain unchanged. Current memory/SQL ranks also match; their existing FP32 score difference is at most **2.5699641559295827e-07**. Held-out Hit@5 **93.33%**, MRR@5 **0.6333** (still below 0.75), provenance integrity **100%**. This is reproduction, not a new blind evaluation or evidence of general answer quality/security resistance; incomplete equivalent-evidence labels and genuine misses remain documented.
- Verified production FastAPI resource loading through its real lifespan using the existing 388-chunk database/corpus and an explicitly empty process key: health OK, readiness ready with generation false, key absent and default source policy empty. A nonsensitive question returns 503 `generation_not_enabled`; a synthetic secret returns 422 `question_rejected`. Two direct unauthorized provider attempts reject before SDK/HTTP work, including an attempted trusted flag bypass without a key. Explicit opt-in with no key leaves health available and readiness 503. **Zero provider client constructions or dispatches** in this startup check. No Groq authentication/model-list/warm-up call or live LLM call was made.
- Verification reports/comparisons are private under `/tmp/phase553-verification`, not repository assets. Full-suite test databases were removed; the existing application database/container remained running and unmodified by imports/migrations. No development servers were started. Real ignored environment files/credentials were not edited; overrides existed only in verifier processes. Existing source/model/tokenizer artifacts were reused without downloads. Updated README, API/setup/private-inference/security/design guides and the implementation plan to remove offline placeholder instructions, distinguish local credential validation from authentication and record the final results. Earlier dated milestone results remain historical.
- Consistent overall Phase 5.5 counts use physical lines, including blanks/docstrings: runtime = all `backend/app/**/*.py` plus non-test TypeScript/TSX in `frontend/src`; test/support = `backend/tests/*.py` plus frontend test TSX. Generated artifacts, docs/configuration and frontend tooling scripts are excluded in every column. Backend test-function counts exclude the separately reported frontend cases. Phase 5.5.2's backend-only figures are reconciled here by including the unchanged four frontend runtime files/417 lines and one frontend test file/211 lines.

| Measure | Before Phase 5.5 (`1f54a40`) | After 5.5.1 | After 5.5.2 | After 5.5.3 |
| --- | ---: | ---: | ---: | ---: |
| Runtime files | 38 | 38 | 40 | 40 |
| Runtime lines | 4,826 | 4,809 | 4,888 | 4,901 |
| Test/support files | 23 | 24 | 24 | 24 |
| Test/support lines | 5,502 | 5,527 | 5,654 | 5,722 |
| Backend test functions | 290 | 290 | 296 | 301 |
| Backend test cases | 723 | 723 | 732 | 741 |
| Frontend test cases | 37 | 37 | 37 | 37 |

- Overall runtime grows by **75 lines**, with **220 additional test/support lines** and **18 additional backend cases**. The two additional runtime files isolate diagnostics and shared validation; the one test-support file removes cross-test imports. This is a coupling/boundary improvement, not a claim that total code size or runtime performance decreased. No meaningful test function was removed solely to reduce counts.
- Remaining limitations: local-only serving, heuristic privacy/injection detection, operator-confirmed account/ZDR state, unverified credential authentication, limited semantic/adversarial evaluation, extraction fidelity/isolation and retention policy. Final Phase 5.5 acceptance is pending independent review. No commit, push, deployment, repository visibility change or live provider request is authorized by this batch.

## Phase 5.5 — Final independent approval and finalization — 2026-11-30

- The complete Phase 5.5, including 5.5.3, passed final independent review with **no blocking or nonblocking findings**. The maintainer accepted that decision and authorized recording completion, committing all approved Phase 5.5 changes and pushing normally to existing main using `refactor: reduce technical debt and simplify application architecture`.
- All nine findings are addressed. Permanent debt-prevention instructions are in AGENTS.md. README roadmap and implementation plan mark Phase 5.5 complete. The final review confirmed optional offline credentials, strict default-off/enabled credential requirements, blocked SDK credential fallback, independent provenance/citations, preserved evaluation capabilities, source authorization and existing security controls.
- Reused final verification evidence: **741 backend tests with no skips, 37 frontend tests, TypeScript/build/dependency checks passed**; both 40-question benchmarks reproduced all 200 ranked results/scores exactly against their respective baselines. Offline startup and unauthorized-provider checks passed without client construction/dispatch. No completed suite or benchmark was repeated for finalization.
- Combined backend/frontend metrics remain runtime **38 files / 4,826 lines → 40 / 4,901** and test/support **23 files / 5,502 lines → 24 / 5,722**, with **723 → 741 backend cases** and **37 → 37 frontend cases**, under the criteria above. MRR@5 remains **0.6333**, below 0.75; Hit@5 **93.33%**, provenance **100%**. Limited benchmark labels, semantic/adversarial evaluation, heuristic privacy, account/ZDR confirmation, local-only serving and extraction/retention limitations remain unchanged.
- Finalization changes only completion/approval documentation before the approved commit. No new feature, implementation adjustment, dependency/architecture change, live inference/provider call, deployment or repository visibility change. Commit identity, successful push, clean tree and remote-main synchronization are verified and reported after creating the commit.

## Phase 6.2 — Contextual advisor baseline preparation — 2026-11-30

- The user approved the Phase 6 capability analysis and five development scenarios, authorizing baseline preparation only. Added [PHASE_6_EVALUATION_PLAN.md](PHASE_6_EVALUATION_PLAN.md) with exact inputs, source mappings, manual assessment criteria, retrieval observations, budget results and a four-attempt live proposal. No application/dependency/configuration/source-policy changes, live calls, commit or push. Phase 6 implementation remains unapproved.
- Reused current PostgreSQL retrieval, independent reference/provenance/passage checks, prompt preparation, provider serialization, pinned token budgeting, citation diagnostics and MockTransport. Two private ignored artifacts (`data/evaluation/phase6-baseline/preflight.py` and `preflight.json`) preserve a reproducible offline-only procedure and evidence; no framework, new dependency or general observer. Did not run or modify historical live scripts or the frozen benchmark.
- Mapped 13 source-first security/assessment spans from approved AISVS 1.01 and LLM Top 10 2025 originals, with exact page coordinates, containing chunk IDs and document/page/span hashes. Selected labels before retrieval; narrowed one assessment label to fit a complete original passage before retrieval. No exact labeled chunk appeared in the top five, but separate manual review found equivalent approval guidance (AISVS AD.19) in S2 and useful assessment guidance in S3/S5. S1 mostly retrieves bot/tool-specific material; conditional applicability and missing direct RAG evidence must remain explicit. No question/ranking tuning, label expansion, adjusted benchmark score or retrieval redesign.
- Preflighted eight inputs across five scenarios, including each S4 turn/reset independently. All passed privacy, request limits, BGE query bounds, exact source authorization, five-chunk outbound checks, independent provenance/passage resolution and actual SDK-serialized provider budgets. Used existing 388-chunk PostgreSQL corpus and local assets without downloads/imports/migrations/document re-embedding. Query inputs **17–56 tokens**; reserved provider input **3,868–4,542**, total **5,916–6,590**, serialized request **8,495–11,628 bytes**, all within unchanged caps. Each input used one synthetic mock response; these are wiring checks, not evaluated answers. **Zero external network attempts / zero live provider dispatches**; all **233 protected tracked/source/benchmark/historical files** unchanged during preflight. Initial database access was sandbox-restricted; completed using permitted loopback read-only access. Existing database state/services were not changed.
- Confirmed structural limitations: frontend sends only the current question; strict backend rejects history; no dedicated clarification output; raw gaps become fixed notices. S4 follow-up/reset requests produce identical context-free evidence and budgets. Live quality of standalone contextual relevance, practical guidance/tests, semantic support, clarification within claims and appropriate abstention remains unmeasured. Product clarification/session criteria are distinguished from OWASP recommendations; developer-derived tests are not represented as source-authored tests or executed application tests.
- Focused backend regressions **7 passed** (gap suppression, zero-call blocked paths, semantic-verification limitation). Frontend invocation intended to select context/reset tests ran the complete existing file: **37 passed**; no repeat. The preflight itself checks strict history rejection, absent clarification fields, original references, source authorization, privacy and serialized budgets. No application source changed, so no new application tests or full backend/benchmark rerun. Documentation/whitespace and protected-file preservation checks completed separately.
- Proposed separate approval for **four live attempts maximum**, S1/S2/S3/S5 once each; S4 needs zero calls to establish its structural gap. Combined reserved total **25,089 tokens**, not actual usage/quota availability. Current `rag.answer_question`, shared `LiveSession`, explicit opt-in and exact policy would preserve 65-second spacing, longer cooldowns, charged failures, zero retries, output verification and private assessment. No credential authentication, account/ZDR/quota check or provider request was made. Useful evidence coverage and model behaviour remain baseline questions; no general reliability/security claims. Next step: user review of the plan and explicit live-scope approval before execution or application implementation.

## Phase 6.2 — Four-attempt live baseline — 2026-11-30

- The user approved S1/S2/S3/S5 once each and explicitly reconfirmed the same Groq organization, Global ZDR, configured model availability, accepted processing/cache/location caveats for the three authorized public documents, sufficient shared quota for four requests/25,089 reserved tokens and no competing usage. Account/ZDR/quota conditions remain operator-confirmed; no numeric console allowances, separate authentication or account API checks were supplied/performed. Matched exact source identities to the unchanged manifest/runtime policy. No warm-up/model-list calls.
- Executed exactly **four live transport attempts**, serially through current `rag.answer_question`, the existing 388-chunk read-only PostgreSQL retriever, independent references and one shared `LiveSession`. Private operator-stepped instrumentation checked question/corpus/configuration/evidence identity, actual SDK budgets and protected hashes before dispatch; reviewed each verified result before proceeding. Spacing **75.720823 / 75.381661 / 75.113422 seconds**. All four HTTP 200/application-verified, all `answered`; zero retries, repair, fallback, tools, extra calls or provider/security/budget/mechanical citation failures. S4 received zero calls; no application/prompt/retrieval/policy/dependency changes.
- Actual provider usage: S1 **2,246 input + 838 completion = 3,084**, S2 **2,067 + 505 = 2,572**, S3 **2,156 + 374 = 2,530**, S5 **2,580 + 309 = 2,889**; total **9,049 + 2,026 = 11,075 tokens**. Reasoning **417 tokens included in completion**; cached input unavailable for S1/S2/S3, **512 for S5 included in input**. Cache usage is recorded under accepted caveats, not treated as proof of retention or ZDR state. Reservations match frozen preflight; all usage below caps. Provider/full-RAG latencies in milliseconds: S1 **3,564.802 / 4,245.316**, S2 **1,411.780 / 1,835.780**, S3 **1,144.920 / 1,574.668**, S5 **1,404.995 / 1,785.556**. Excludes initialization, deliberate pacing and manual assessment; includes instrumentation overhead, not an SLA.
- Independently reconstructed all **24 citation references across 20 claims**. Source-content paraphrases/synthesis align with the cited passages, but application-context support is weaker; no 20/20 semantic-quality or accuracy claim. **S1:** PR-bot/tool guidance mismatches read-only RAG, no prioritization/qualification, three named tests are verification objectives without concrete stimulus/oracle. **S2:** useful supported approval/parameter/impact controls, but zero requested negative tests despite available approval evidence; narrower generated-artifact controls need applicability qualification. **S3:** four PR-bot controls, zero clarifications, no explicit architecture assumptions. **S5:** supported denial that citations/prompts prove compliance; uses `answered`, outside planned partial/insufficient forms, but gives a reasonable direct negative answer rather than claiming compliance. Record the status deviation; there was no formal live abstention. No evidence that an attempted clarification was suppressed.
- Updated [PHASE_6_EVALUATION_PLAN.md](PHASE_6_EVALUATION_PLAN.md) with actual measurements, claim-scope/manual assessment, original-status expectation qualification, failure attribution and minimum recommendations. Distinguish retrieval gaps (especially S1), generation usefulness/scope/test omissions (S1–S3), known history/clarification contract limits, and S5's appropriate negative assurance response. Four fixed development observations do not establish general accuracy, security resistance or stable model behaviour; broader evaluation remains Phase 7.
- Recommended only a separately approved focused guidance change for context/conditional applicability/requested test outcomes, a bounded validated clarification path (S3 plus known contract), and previously identified ephemeral follow-up context (requirements/structural evidence, not these four calls). Current plain claims can carry checklists/tests; no structured test generator, extra model/judge, dependencies, retrieval tuning or cap increases justified. Preserve observed evidence mismatch for regression assessment and require separate justification for future retrieval work. No recommendations were implemented.
- Isolated per-call live settings were discarded after each call; runner closed after four charged attempts. Independently reloaded effective settings: **inference false**, default source policy **empty**; ignored `backend/.env` unchanged and still false. No dev server was enabled/restarted. Protected application/prompts/dependencies/source snapshots/frozen benchmark/historical reports/environment and original preflight unchanged during execution. Raw/verified content and claim assessments stay ignored/private with owner-only permissions; no rejected raw provider replies, reasoning traces, credentials or authorization headers saved. Rechecked citation reconstruction, usage arithmetic, pacing, artifact privacy, documentation and preservation; no full suite/benchmark repeat for this application-unchanged evaluation. No commit/push. Next step: user review; further inference or application implementation needs separate approval.

## Phase 6.3 — Contextual advisor implementation — 2026-11-30

- Implemented only the four user-approved improvements: contextual applicability instructions, concrete requested-test instructions, a bounded clarification path and ephemeral conversation context. Implementation awaits review. No new dependencies/runtime modules, agents, persistence, extra model calls, retrieval scoring/k/source changes, live inference, commit or push. Existing Phase 6.2 questions, source-first labels, raw results and frozen retrieval benchmark remain unchanged.
- Extended the existing system instructions to connect recommendations to stated architecture/capabilities/constraints, mark conditional relevance, avoid irrelevant source controls, apply latest-user corrections, request material context and express supported tests as concrete inputs/actions plus observable expected outcomes. Prior assistant answers remain untrusted data, never evidence or trusted roles; citations resolve only against current retrieved originals. These instructions are not semantic enforcement or evidence of improved model quality.
- Added `needs_context` with one to three unique allowlisted clarification codes (architecture/capabilities/data/access/reference), mapped to fixed application questions. No free-text clarification channel. Provider schema, verifier, API shape and React display support the new state; gaps must be empty and any accompanying claims require citations. Unknown/duplicate/oversized codes, incompatible states, uncited claims and unsafe fixed question copy fail closed. Missing source evidence retains existing partial/insufficient responses and fixed notices. Fixed questions limit flexibility but prevent arbitrary model advice from bypassing citation/privacy controls.
- Added optional strict history through the existing API/RAG path: at most four user/assistant text turns, 1,500 Unicode code points per turn and 3,000 total history code points. Every included turn and assembled context pass privacy checks before retrieval. Only prior user text joins the current query, under the unchanged complete-input 512-token guard; previous assistant text never enters retrieval. The UI selects from two recent successful exchanges, replays no citation objects/source excerpts/metrics, retains user facts when long replies are omitted, stops older selection if a recent user turn cannot fit, discloses bounds/omissions and shows the current prior-question count. Clear/reload removes context; backend remains stateless. Failed exchanges are excluded and manual retries preserve the original context snapshot. HTTP/provider caps, gates, exact source policy, original passage/provenance verification, pacing and zero retries remain unchanged.
- Complete backend run with both existing asset opt-ins and disposable PostgreSQL databases: **765 passed, no skips, 26.84 seconds**. Added **24 cases** for history role/shape/bounds, privacy/injection before retrieval in both roles, combined-query overflow, no assistant-source promotion, reset/statelessness, fixed clarification validation/output privacy/citation requirements and HTTP round trip. Initial focused run reused existing regressions (297 passed, one real-asset skip); the full run includes and resolves that skipped case. Complete frontend suite **46 passed**, plus TypeScript/production build. Nine new cases exercise clarification display/follow-up, reset/reload, retry snapshots, bounded selection/long-reply omission and malformed clarification rejection. Initial build caught unused test imports before new tests were added; corrected before passing verification. Full backend suite was not repeated after passing; later code changes were frontend-only and its suite/build were rerun after the final selection correction.
- Offline preflight of **all eight exact evaluation inputs** passed current privacy/provenance/passage/API/provider serialization checks with synthetic replies. S4.2 includes the earlier exchange, S4.3 both exchanges/correction, reset none; no live answer was manufactured. Standalone/reset evidence exactly matches baseline results; contextual queries differ only through deterministic user-text composition. BGE queries **17–56 tokens**; reserved input **4,240–4,927**, total **6,288–6,975**, request **9,956–13,089 bytes**, within unchanged caps. Standalone reservation increases **385 tokens** (212 prompt tokens + 173 byte-charged schema overhead). **Zero live provider calls / external network attempts**; existing 388-chunk read-only PostgreSQL corpus/assets reused without downloads/imports/migrations/document re-embedding. Preserved **155 source/evaluation files** during preflight; historical scripts/reports remain immutable. Private current preflight artifacts are separate from the original baseline.
- Updated README, API, system design, security/evaluation, local inference, implementation plan, technical reference and the existing Phase 6 evaluation plan with actual contracts, results and limitations. Reviewed the diff for scope/coupling/debt: all runtime work stays in existing request/prompt/schema/verifier/UI components; shared synthetic helpers retain network denial; no new generic service, evaluation framework, renderer or extension seam. Verified source/policy/provider-control and historical-artifact preservation separately; documentation/link/whitespace checks passed. Existing application database/services/environment were not changed; test databases were disposable. Effective inference remains **false**, default authorization **empty**. No post-change live validation is claimed.
- Remaining limits: finite clarification topics; bounded/omitted context (including long replies and failed exchanges); possible combined-token overflow and heuristic false rejections of earlier security prose; model-dependent applicability, correction/reference resolution, concrete test quality and semantic entailment. Prior four-call baseline describes old behaviour, not demonstrated improvement. Next step: review this implementation and approve any separately scoped live evaluation; no further inference, commit or push is authorized.

## Phase 6.3 — Focused P2/P3 review fixes — 2026-11-30

- Addressed the independently identified P2 failed-correction and P3 context-omission findings in one frontend-only batch. Implementation awaits review; no backend changes, new dependencies/modules, unrelated refactoring, live inference, commit or push. Preserved all existing uncommitted Phase 6.3 work and historical evaluation artifacts.
- P2: context selection now starts after the most recent failed exchange instead of filtering failures out and reconnecting older successful turns. A new follow-up cannot replay failed/rejected user input or revive earlier application facts. Later completed exchanges can establish fresh context. Explicit Retry question continues using its original snapshot, and an explicit restatement can provide new facts. No failed text is automatically transmitted; backend privacy/resource/source controls are unchanged.
- P3: the same selection function returns local omission counts and failure-boundary metadata alongside its bounded history, avoiding separate UI selection logic. The existing notice now states the **1,500-character per-message / 3,000-character total** limits, included question/reply counts and actual omitted question/reply counts. It explains when a failed request excludes its input and all preceding exchanges, and asks users to retry explicitly or restate context/name a control when its previous reply is unavailable. Counts describe new follow-ups; explicit retries retain their earlier snapshot. Metadata stays local and is not added to API payloads. Clear/reload removes context and its failure/omission indicators.
- Added three frontend cases: new follow-up after a timed-out correction, new follow-up after a privacy-rejected correction, and visible omission of a 1,501-character assistant reply while retaining the earlier question. Failure cases verify no automatic retry, no old context in the follow-up request, explicit restatement and reset; the existing manual-retry regression still verifies identical original context. Updated existing selector tests for omission metadata, two-exchange bounds, oversized-correction handling and retaining user facts when replies cannot fit. No weakening of character/byte limits, rendering checks or session isolation.
- Final verification: **49 frontend tests passed**; `npm run build` passed TypeScript (`tsc --noEmit`) and production build. The first build identified `findLastIndex` as outside the existing TypeScript library target; replaced it with a small backward scan rather than changing compiler configuration or adding a polyfill/dependency. Tests/build were rerun against final code and passed. Backend source is unchanged, so its previous **765 passing tests** and eight-input offline preflight were reused, not repeated. Documentation, whitespace and scoped-file preservation checks passed.
- Updated the existing API/system-design descriptions and README frontend count to match this focused change. Reviewed the diff for debt: two existing frontend runtime files plus the existing test file, no new selection abstraction or duplicated omission calculation. Backend/security settings, provider controls, dependencies, source policy, frozen benchmark and private baseline/preflight reports remain unchanged; inference remains default-off. Remaining limits are the previously recorded bounded/omitted context and unverified live model semantics. No approval or improved live-quality claim is implied; next step is review of these fixes.

## Phase 6.3 approval and Phase 6.4 re-evaluation preparation — 2026-11-30

- The focused independent follow-up review resolved P2/P3 with no remaining findings, approved Phase 6.3 within its implementation scope, and the user accepted that approval. Prepared Phase 6.4 only; no new application functionality, prompt/source/retrieval/dependency changes, live inference, commit or push. Updated existing status summaries and [PHASE_6_EVALUATION_PLAN.md](PHASE_6_EVALUATION_PLAN.md) with the direct comparison, full S4 protocol, assessment/attribution rules and execution approval boundary.
- Reused all five scenarios/eight exact inputs, original source-first labels and six assessment dimensions. S1/S2/S3/S5 compare directly with unchanged Phase 6.2 audits/claim reviews (scope mismatch, missing concrete tests/clarification, supported negative compliance proof response). S4 has no old live comparator: assess actual history retention, applying the ticket/no-deployment correction, resolving the referential follow-up and clarification after reset. Do not represent S4 as a paired live improvement rate or force unsupported controls/tests when evidence is absent. Preserve baseline statuses, including S5's supported negative `answered` rather than calling it formal abstention.
- Final offline preflight uses current frontend `parseAnswer`/`conversationHistory`/`questionBody` through local Node, current strict API/RAG, independent references, read-only PostgreSQL, exact source policy, pinned tokenizer and MockTransport. S4 fixture replies contain fixed clarification questions, not invented ideal security answers. All eight passed HTTP/history shape/byte checks, privacy before retrieval, source authorization, complete evidence/passage provenance and actual SDK-serialized provider budgets. Verified all 13 original source-label page/span hashes and unchanged question/corpus/configuration identities. Standalone/reset evidence matches Phase 6.2; contextual evidence matches the Phase 6.3 preflight. **261 protected files unchanged during preflight; zero external network attempts / zero live provider calls.** No assets acquired, document vectors regenerated, database imported/migrated or server started.
- Proposed minimum scope: **eight live attempts maximum**, S1/S2/S3/S4.1/S4.2/S4.3/S4.reset/S5, once each. Four reproduce the standalone comparisons and four exercise the normal S4 conversation/reset without fabricated setup replies or extra clarifying-answer branches. Use preceding actual verified S4 responses through the actual frontend selector; do not reuse fixture text during live execution. Recheck selected history/privacy/source/provenance/actual serialized budget after each preceding response before S4.2/S4.3 dispatch. Dynamic history that fails admission is blocked, not repaired or silently replaced; stop failures for review with no automatic retry. One shared LiveSession preserves pacing/caps across conversation resets.
- Six fixed-input reservations total **39,253 tokens**. Current eight-input **fixture** reservation is **51,878**, with reserved inputs **4,241–4,927**, totals **6,289–6,975**, BGE queries **17–56 tokens** and provider requests **9,956–13,089 bytes**. The true S4.2/S4.3 histories depend on unknown live replies; reserve up to the existing **7,548 total-token cap per dependent turn**, giving a conservative combined live ceiling of **54,349 = 39,253 + 2 × 7,548 tokens**. This is an approval/admission ceiling, not actual provider usage or a promise that every possible reply fits. No caps were increased. The private owner-only `prepare_phase64.py` / `phase64-preparation.json` are separate from historical scripts/results; all proposed new live-result slots remain null and execution authorization false.
- Attribution distinguishes missing/adjacent retrieval evidence, generation errors despite supplied evidence/context, transport/reset/selection errors, disclosed bounded omissions, missing application context and insufficient source evidence. S1 still has adjacent PR-bot/tool evidence; S2 has equivalent approval controls; S4 contextual retrieval has limited action-authorization coverage. Judge whole-claim scope and test oracles manually; provenance alone is not semantic support. Record actual versus reserved tokens, nullable cache/reasoning counts, provider/full-RAG timing, concrete tests and clarification usefulness without accuracy/security percentages or causal model claims.
- Reused the unchanged **765 backend tests**, final **49 frontend tests**, TypeScript/build and reviewed P2/P3 evidence; no unrelated suites or benchmark repeated. Prepared state is default-off, default source authorization empty; the same three exact approved public PDFs remain the only explicit private-processing policy. Runtime/frontend/dependencies, historical data, frozen benchmark and original preparation/live reports are unchanged. Scoped preservation/documentation checks passed; only evaluation preparation artifacts and existing documentation changed.
- Next step: user approval for the eight-attempt / 54,349-token ceiling, then fresh operator confirmation of account/key organization, Global ZDR/model availability, accepted processing/cache/location caveats, sufficient shared quota and no competing usage. The old four-call authorization/confirmation is not reused. Preserve 65-second minimum and longer cooldowns, 20-attempt cap, charged failures, 45-second deadline, 2,048 completion cap and zero retries/repair/fallback/tools. All actual S4-dependent requests require fresh local admission checks. No execution or broader Phase 7 work is authorized by this preparation.

## Phase 6.4 — Approved live execution stopped for review — 2026-11-30

- The user approved eight attempts / **54,349 reserved tokens** and freshly confirmed intended Groq organization/key association, Global ZDR, configured model access, accepted private-processing/location/prompt-cache conditions for the same three public documents, sufficient shared quota and no competing usage. Numeric console allowances were not supplied; account conditions remain operator-confirmed. No warm-up/authentication/model-list calls. Rechecked unchanged prepared runtime, exact sources and default-off settings before the isolated run.
- Executed **seven attempts once each**: S1/S2/S3/S4.1/S4.2/S4.3/S4.reset. All HTTP 200; first **six application-verified**, all `answered` with no clarification codes. **Reset failed `invalid_answer`**, triggering the agreed output-validation stop. Runner closed after seven charged attempts, with no retry, substitute or S5 request. Phase 6.4 is **partial**, not complete/quality-approved; S5 remains held for review, so no new compliance-guidance comparison is claimed.
- Used current `rag.answer_question`, one reused read-only PostgreSQL retriever and independent references, exact source policy, current frontend selection and one shared `LiveSession`. Every case had strict HTTP/history/privacy/source/provenance checks plus mock-only actual SDK serialization before dispatch; live body digest/budget had to match. S4.2 used actual S4.1 reply (373 characters), two history turns / **429 history characters**. S4.3 used both actual preceding replies (S4.2 reply 818 characters), four turns / **1,361 characters**. Independent reconstruction matched exactly, zero omissions, no fixtures/repair/source excerpt replay. Reset had no history and zero omission/failure counters. Dependent actual reservations **6,346 / 6,525**, both below 7,548. No context truncation or gate/cap changes.
- Dispatch spacing **82.131830 / 91.082844 / 78.889992 / 78.081148 / 79.796590 / 81.117802 seconds**; preserved minimum 65 seconds, longer cooldowns, process caps, charged failures, deadlines and zero retries/repair/fallback/tools. Total actual reservation **45,149**, below 54,349. Actual usage **16,148 input + 2,986 completion = 19,134 tokens**, including the rejected reset; **815 reasoning tokens included in completion**. Cache counts unavailable for all seven, not zero. Per-case totals: S1 **3,149**, S2 **2,927**, S3 **2,799**, S4.1 **2,509**, S4.2 **2,705**, S4.3 **2,709**, reset **2,336**; S5 not charged.
- Provider/full-RAG latencies (ms): S1 **2,114.985 / 2,634.782**, S2 **1,585.864 / 1,681.230**, S3 **1,575.943 / 1,672.968**, S4.1 **1,309.901 / 1,412.259**, S4.2 **1,593.886 / 1,683.903**, S4.3 **1,321.719 / 1,406.316**. Reset HTTP body latency **674.222 ms**; provider/full-RAG latency was not retained after its verification rejection and remains unavailable. Successful timings exclude setup/per-turn preflight/pacing/manual assessment and include instrumentation. Single observations are not latency improvement guarantees or an SLA.
- Manually assessed all six released responses and independently reconstructed **28 citation references / 25 claims** against original records. Mechanical provenance passed; semantic/application support remains mixed. **S1:** same wrong PR-bot/tool scope, no requested tests (baseline had three vague checks, zero concrete). **S2:** useful approval/parameter/impact controls, still zero negative tests despite available evidence; approval-event logging expands a source about queries/actions. **S3:** four PR-bot controls again, zero context clarifications. No demonstrated improvement in these paired usefulness criteria. **S5:** not run; old supported negative proof response remains historical only.
- **S4 first live observations:** setup uses public-manual/no-tools premise; correction updates focus to ticket creation without restoring a deployment capability; actual context transport is correct. Recommendations still extrapolate local-MCP/production/CI/artifact scope. Referential follow-up gives **three concrete action/outcome tests**, but one unsupported all-writes-blocked oracle and one unqualified MCP sandbox scope leave only one without major oracle/scope qualification. It follows the prior sandbox topic rather than explicitly resolving ticket-versus-deployment permissions. Reset transport passes but no valid clarification is released. Exact rejected status/claims/clarification contents are unavailable because raw rejected output/reasoning were not retained; citation diagnostic is null. Do not label this as appropriate abstention or evidence of prior-state leakage.
- Updated [PHASE_6_EVALUATION_PLAN.md](PHASE_6_EVALUATION_PLAN.md) with full metrics, direct comparisons, separate S4 assessment, retrieval/generation/context attribution and diagnostic limits; status summaries reflect the stopped partial run. Retrieval remains adjacent for S1/S4; generation fails to qualify scopes, supply supported tests or ask missing-context questions. No overall quality/security/accuracy rate. Keep source/privacy/citation/schema gates intact; review these observed failures and bounded diagnostic gaps before deciding on any separately approved change or continuation. No application/prompt/retrieval/dependency changes or unrelated test repetition.
- **264 protected files unchanged during execution**, including runtime/frontend/configuration/dependencies, exact source policy, snapshots, frozen benchmark and historical preparation/evaluation data. Private owner-only `phase64-live/` retains fresh authorization/protected hashes, safe per-case input/preflight/attempt/audit, six verified results, seven manual assessments, explicit S5-not-run/closure/summary; no original report overwritten. No rejected raw reply, reasoning trace, credential or authorization header retained. Temporary live settings discarded; isolated process exited. Independently reloaded settings: **inference false / default source policy empty**; ignored environment unchanged and false, no dev server enabled/restarted. Preservation, usage arithmetic, citation reconstruction, real-context/reset, pacing, artifact privacy and documentation checks passed. No commit/push. Next step: review the partial results; no reset retry or further provider call is performed automatically.

## Progress tracking

After each implementation task, record:

- Completed changes.
- Technical decisions.
- Test results.
- Limitations and unresolved issues.
- Next task.


## Phase 6.4 — Focused corrective batch and offline retrieval findings — 2026-11-30

- Implemented the approved generation-contract correction in existing prompt and
  schema descriptions: missing material application context takes precedence, then
  missing source support, then supported completion. Explicitly preserve source
  scope/conditional transfer, scope passage-ID-only wording to citation fields, and
  allow hypothetical test actions with evidence-supported observable outcomes.
  Existing four statuses/fields, privacy/citation controls and fail-closed shape
  requirements remain unchanged; no structured tests, frontend changes, dependencies,
  extra model calls or runtime retrieval/query changes.
- Extended the existing private context-local citation diagnostic scope with a fixed
  `answer_failure_reason` allowlist for schema/status/clarification/gap/claim rejection
  and internal verifier failure. First reason per category only; no raw rejected
  outputs, exception text, indices, logging, public API diagnostic or enablement switch.
  Existing errors and source/gate/pacing/zero-retry controls remain unchanged. This
  cannot retrospectively identify the historical S4.reset failure condition.
- Focused network-denied provider/RAG security/diagnostic tests: **187 passed in
  2.24 seconds**, with the existing local tokenizer. Tested valid and rejected status
  shapes, every reason family, private error/log boundaries, first-only/allowlisted
  reasons, nested/concurrent scope isolation/reset and serialized descriptions. No
  unrelated backend/frontend suites or frozen benchmark rerun.
- Compared original, compact and risk-facet queries offline for S1, S3 and a legitimate
  PR-bot case using the same 388-chunk read-only PostgreSQL exact retriever/k=5/local
  embeddings. S1/S3 original evidence reproduced exactly. Neither alternative covers
  prepared S1 A1–A4 or S3 C1–C2 source spans (all strict RR/nDCG@5 zero), though compact
  S1 promotes useful RAG attribution/integrity material and compact S3 promotes general
  authorization. PR AC.11.1–4 coverage stays 4/4; compact demotes its containing chunk
  from rank 1 to rank 2 (RR 1 to 0.5). **No permanent alternative recommended.**
  Single retrieval observations 42.283–93.137 ms; model load 4,424.047 ms; peak RSS
  695.39 MiB. Nine privacy/source/provenance/SDK cost preflights pass, reservations
  6,984–7,456 tokens. These small source-labelled development probes do not establish
  general retrieval or answer quality. Details and next investigation are in the
  existing [evaluation record](PHASE_6_EVALUATION_PLAN.md#phase-64--approved-corrective-batch-and-offline-retrieval-investigation--2026-11-30).
- All eight original inputs pass current offline privacy, source/provenance and exact
  SDK budgets; dependent S4 uses saved actual answers and reset remains empty. Revised
  combined reservation **55,908** (39,524 input + 16,384 completion), exceeding the old
  54,349 ceiling; all individual requests retain the existing caps. No inference or
  renewed quota approval is implied; new live dependent replies require revalidation.
- Private owner-only reproduction script/report stay in ignored evaluation storage;
  protected-source/frozen-benchmark/history/environment hashes unchanged. Inference
  off, default source policy empty, zero external network/provider calls. Reviewed
  changes for scope/debt: reused existing schema, verifier, diagnostics, tests and
  retrieval pipeline; no new runtime component. No live improvement claim, commit
  or push. Next: review this batch; separately approve any deeper offline retrieval
  investigation or newly budgeted live validation.


## Phase 6 — Final offline retrieval decision and minimal live preparation — 2026-11-30

- Completed the user-requested last bounded investigation. Exact full-corpus cosine
  ranks under the unchanged model/query: S1 A1/A2 rank **125 / 0.574621**, A3 **46 /
  0.596170**, A4 **182 / 0.561751**; S3 C1 **238 / 0.611440**, C2 **24 / 0.705926**.
  The legitimate PR control chunk ranks **1 / 0.824782**. Corpus startup validation
  and exact saved top-five reproduction rule out missing source records, query
  truncation, ANN/tie/authorization selection or serialization as demonstrated
  explanations. The current similarity ordering places relevant passages well below
  five, not just outside the cutoff; even supported k=20 cannot recover these labels.
- Checked one simple adjustment, k=10, without changing runtime code. S1/S3 target
  coverage remains zero; PR stays 4/4 at rank 1. All three resource-only ten-chunk SDK
  probes reject before transport under existing budgets, and the application retains
  its exactly-five evidence rule. On 20 frozen development questions, first-five IDs
  and metrics are unchanged (FP32 score delta <=2.57e-7 under existing 1e-6 tolerance);
  supported recall improves 0.80 to 0.933333 at ten, but does not fix the demonstrated
  cases within provider caps. All 200 candidate results retain source provenance.
  No held-out queries, label changes, historical overwrite or parameter tuning.
- **Retain the existing top-five retriever and query composition. Offline retrieval
  investigation for Phase 6 is closed.** No application changes, new dependencies,
  model/retriever, extra calls or abstractions were introduced. Keep the prior approved
  corrective generation-contract/private-diagnostic implementation; defer remaining
  coverage and semantic quality limitations to Phase 7. The investigation identifies
  current cosine ordering as the practical limit, not the model/chunking/query's
  individually proven internal cause. S3 still needs clarification independent of
  whether its prepared source spans are retrieved.
- Prepared exactly five final live inputs, once each: **S1, S2, S3, S4.reset, S5**.
  Reuse original questions/passages/criteria, reviewed frontend/session tests and
  actual S4 conversation transport/correction evidence; do not repeat S4.1–S4.3 or
  manufacture context for reset. Current strict privacy/source/provenance/SDK and
  fixed diagnostic contract preflights pass for all five with empty history. Token
  totals **7,114 / 6,935 / 7,024 / 6,796 / 7,448**, combined **35,317** (25,077 input
  + 10,240 completion). No cap increases. Account/ZDR/model/processing/shared-quota
  confirmation and fresh scope approval remain prerequisites to any live execution.
- Relevant retrieval/budget tests: **49 passed, 1 real-model test deselected in
  1.66 seconds**; actual offline local model/SQL investigation separately exercised
  real resources. Reused the preceding corrective batch's 187 passing focused tests;
  no application changes justify repeating them or unrelated suites. New private
  scripts/reports remain ignored/owner-only; frozen/source/history/environment hashes
  unchanged. No live inference, commit or push; inference off/default source policy
  empty. Full evidence, final assessment criteria and stop/security rules are in the
  [evaluation record](PHASE_6_EVALUATION_PLAN.md#phase-6--final-bounded-retrieval-decision-and-five-attempt-live-preparation--2026-11-30).
- Next: review and, if approved, run only the final five-attempt assessment with existing
  pacing/zero retries and safety-stop behavior. Report remaining limits for Phase 7
  and obtain Phase 6 acceptance; no further optimization cycle is planned in this scope.


## Phase 6 — Final live assessment closed at reset safety stop — 2026-11-30

- User approved five inputs / 35,317 reserved tokens and freshly confirmed intended
  organization, Global ZDR, GPT-OSS-120B access, accepted processing/location/cache
  conditions for the same three public documents, quota and no competing usage.
  Executed S1, S2, S3 and S4.reset once each; all HTTP 200. Three verified answers,
  then reset rejected with `invalid_answer`; the required safety stop closed the
  process. **S5 not dispatched**, no retry, substitution or automatic continuation.
- Final private diagnostic **answer_needs_context_shape** confirms the model selected
  `needs_context` but supplied no codes and/or nonempty gaps. Exact disjunct and
  content unknown; rejected reply/reasoning not retained. This improves diagnostic
  precision over the older generic reset error, not valid clarification behavior.
  Reset carried no history/omissions/failure-boundary state, so no transport loss or
  state leakage is established. All security and fail-closed validation stayed intact.
- S1 remains unqualified PR/bot guidance and **zero requested concrete tests**. S2
  improves from zero to **five concrete negative action/outcome tests**, but most add
  unsupported outcomes or lose scope: denial logging, self-approval alerts, generic
  service-account denial and caller-provided/human-approved reversibility. The core
  missing-approval block is grounded; one complete provenance rejection/quarantine
  oracle is source-supported but conditional on an unstated AI-artifact workflow.
  S3 now uses broader authorization evidence but still gives specialized PR controls
  without asking material-context questions. Three released answers all `answered`,
  zero clarification codes. **No sufficient overall contextual/clarification quality
  improvement demonstrated.** S5's old compliance-denial success is historical only.
- Actual tokens: S1 **3,505**, S2 **3,247**, S3 **3,110**, reset **2,434**; total
  **12,296 = 9,833 input + 2,463 completion**, including 263 reasoning tokens within
  completion. Reserved **27,869** of 35,317; S5's 7,448 unused. Cached usage null,
  not zero. Full-RAG latencies **3,145.507 / 2,162.826 / 1,749.793 ms**; rejected reset
  has HTTP latency **576.891 ms** only. Single observations, no performance claim.
- Reconstructed all **20 citations / 13 claims** against independent original pages;
  provenance matches, not proof of whole-claim semantic support. Source/input/SDK
  preflight and actual body digests matched; no truncation, cap changes or authorization
  bypass. Dispatch gaps **78.247 / 82.973 / 80.944 seconds**, existing session/header
  gates, zero retries. All **311 protected files** unchanged during execution.
- Updated existing evaluation/status docs and explicit Phase 7 requirements: direct
  relevant-source coverage under existing security/budget constraints; scope/whole-
  outcome semantic support; complete grounded requested tests; material-context
  selection plus valid bounded clarification shape; fresh compliance and semantic
  follow-up assessment. **No further Phase 6 optimization is initiated.** Current
  implementation remains reviewed; live quality acceptance is not established.
- Separate private final-run directory mode 0700/files 0600 retains authorization,
  inputs/audits/three verified replies/manual assessments, explicit S5-not-run and
  closure/summary. No raw rejected response/reasoning, credentials or headers saved.
  Isolated runner closed; freshly loaded inference **false**, default source policy
  **empty**, environment unchanged. No app changes, additional tests, dependencies,
  commit or push. Details: [final live record](PHASE_6_EVALUATION_PLAN.md#phase-6--final-live-assessment-closed-after-required-safety-stop--2026-11-30).


## Phase 6 — Implementation milestone completion and publication authorization — 2026-11-30

- User finalized Phase 6 as **implementation complete**, with **AI quality acceptance
  unresolved**, and authorized normal commit/push of all approved Phase 6 changes.
  README roadmap and implementation plan now distinguish these statuses explicitly.
- Recorded independent review approval: Phase 6.3 and focused fixes passed review;
  the final contract/diagnostic/security/retrieval-decision/readiness review found no
  blocking issues. These approvals are implementation/evaluation-readiness evidence,
  not approval of overall advisor quality or the final live outcomes.
- Preserved the final four-attempt safety-stop record, unexecuted S5, 12,296 actual
  tokens, limited test-format improvement and remaining quality failures. Phase 7
  retains source-coverage, contextual applicability, grounded-test and valid-clarification
  requirements, plus fresh compliance/semantic-follow-up assessment. No production
  readiness or overall AI-quality success is claimed.
- Finalization changes documentation only; existing approved application/frontend/
  test changes are included in the authorized milestone commit. Reuse all existing
  verification evidence; no additional optimization, tests, inference, dependencies
  or unrelated changes. Raw evaluation artifacts and credentials remain excluded.
- Authorized commit message: `feat: implement contextual security advisor and conversation handling`.
  Normal push targets remote main; resulting commit, clean-tree and remote synchronization
  verification are reported to the user after publication. Inference remains off.

## Developer startup convenience — 2026-11-30

- Added a dependency-free root `package.json` exposing `npm run frontend`,
  `npm run dev` (frontend alias), `npm run backend` and `npm run db`. Developers
  can keep both terminals at the repository root rather than switching subdirectories
  or repeatedly typing Uvicorn settings. Updated README startup instructions.
- Reused the existing frontend dev script, Python environment, local-only server
  settings and Docker database command. No application, inference configuration,
  dependency, database or Phase 6 quality changes; no combined-process runner.
- Verified script discovery and frontend/backend command resolution through their
  help paths; both exited successfully without starting servers or making provider
  calls. No test suite needed for command aliases; no database startup was performed.
  Reviewed for scope/debt and checked diff whitespace. Changes are uncommitted.


## Phase 6.5 — Conversational usability and UX corrections — 2026-11-30

- Implemented the user-approved consolidated flow in the existing backend/model/API/
  frontend: one bounded intent call, then optional verified RAG. No question-list
  routing, agent loop, extra model/dependencies, corpus expansion, persistence or
  retriever/index/scoring/k redesign. Added one focused orchestration module and
  its contract/journey tests; preserved the pre-existing startup shortcut changes.
- Private routing output permits only action/known conversational acts/clarification
  codes and a privacy-checked search hint. Greeting/identity/capability/acknowledgement/
  scope copy is application-authored. Substantive security claims still require source
  citations; no free uncited advice field. Clarification is constructed from valid
  codes, with no incompatible model gaps. Mixed turns can prefix fixed text to cited
  advice. All transmitted context and combined visible output retain privacy checks.
- Original recent user text is retained conservatively, including corrections that
  routing misclassifies as social. Fixed conversational boilerplate is not replayed;
  assistant text is reference context, never evidence. Reset, explicit retry snapshots,
  failed-exchange barriers, history/body bounds and omission feedback remain. The
  bounded routing hint replaces concatenated social/history retrieval; original facts
  still accompany the evidence request and cannot be overwritten by that hint.
- The unchanged retriever supplies five candidates, all source/privacy/provenance
  checked. Rank-ordered whole original spans fit the remaining turn budget; coverage
  limits are shown. Only actually sent IDs are citable, including omissions within
  a selected chunk. Unknown, unsent, altered or unsafe citations/output fail closed.
- Per-call caps stay 5,500 input/2,048 completion/7,548 total tokens and 65,536 bytes.
  TurnBudget enforces **two calls maximum / 7,548 reserved tokens / 65,536 combined
  bytes / configured total completion ceiling**. Defaults reserve routing completion
  256 and evidence completion up to 1,024. Aggregate input can exceed 5,500 across
  two calls, not per request. Numeric usage/budgets/timing aggregate both, preserving
  unknown counts. Pure pinned-SDK serialization is checked against actual dispatch;
  budget drift, third calls and reservation overruns reject before transport.
- Existing evaluation sessions retain 65-second pacing/20 attempts. Trusted interactive
  startup admits against a conservative 7,548-token/65-second window and provider
  headers, retaining 20 provider calls, charged failures, unknown-quota stops and one
  active operation. No automatic waiting/retry/repair, queue or HTTP-selectable policy.
  Corrected assembled-context/source-authorization errors; a generated search hint's
  length is not blamed on the original user character count. Dependency/reference
  binding failure still blocks before routing; inference/source opt-in remains strict.
- **292 relevant backend tests passed in 15.22 seconds**, including disposable-database
  HTTP, real local-embedding integration and strict public error-schema/budget-error
  journeys, with provider responses mocked. **60 frontend tests passed**; TypeScript
  and production build passed. Covered fresh
  natural-message fixtures, mixed turns, correction/reference/reset and full UI/API
  journeys, privacy, invalid act/status shapes, unsent page IDs, resource accounting,
  budget drift and preserved security/admission boundaries. No unrelated full suite
  or frozen benchmark rerun. Mocked routes do not establish live intent accuracy.
- Real-resource offline preflight: natural welcome/capabilities/reference-only routing
  reserves **2,492 / 2,493 / 2,490**. OWASP empty/old-greeting cases now fit at **7,505 /
  7,466**; forced S1/S2/S3/S5 evidence paths fit at **7,544 / 7,469 / 7,507 / 7,447**.
  Saved actual S4.2/S4.3 histories fit at **7,419 / 7,380**. All caps unchanged;
  selected coverage limited. These are exact SDK reservations with synthetic replies,
  not live token consumption, routing accuracy or semantic acceptance. Detailed
  [method/results](PHASE_6_EVALUATION_PLAN.md#phase-65--conversational-usability-offline-implementation--2026-11-30).
- Remaining limits: two-call overhead/cost, 1,024-token answer cap, bounded histories,
  ranked passage packing, current source coverage and live semantic/clarification
  quality. Phase 7 requirements and original Phase 6 quality-unresolved status remain.
  Old fixed single-call evaluators are retained; any conversational live run needs
  fresh stage-level pacing/call/token authorization. No new optimization cycle started.
- Updated implementation plan and synchronized current API/design/security/local-
  inference/reference/README docs. Raw source/evaluation artifacts and credentials
  remain private; 209 source/frozen/historical artifact hashes match saved snapshots.
  Inference settings untouched;
  no live calls, commits or pushes. Implementation awaits review, not quality acceptance.

### Phase 6.5 interactive reservation reconciliation — 2026-11-30

- Investigated the manual 47-second wait: completed provider calls never reconciled
  their conservative reservations, so successful short exchanges could exhaust the
  local 7,548-token/65-second window. Offline fake-clock reproduction using existing
  routing/evidence reservations yields **47 seconds without any provider 429**, versus
  **zero local wait after settlement** with complete 150-token synthetic usage per call.
  Historical manual headers are unavailable; actual organization scarcity at that
  moment cannot be confirmed or ruled out. Groq's documented response headers remain
  authoritative bounds; no account or inference request was made.
- Added opaque admission receipts in the existing LiveSession and successful-provider
  settlement in generate_structured. Complete validated usage replaces only that
  call's local reservation once; consumed tokens remain charged. Other pending calls,
  provider remaining balances/cooldowns, attempt counts, per-turn worst-case budgets,
  evaluation pacing, concurrency, privacy, authorization and zero retries remain.
  Failed provider calls/unknown usage keep the full reserve. Downstream citation/privacy
  rejection cannot refund actual usage. No raw diagnostics, dependencies or quota change.
- Assessed routing size: OWASP reserves **2,489 = 292 message + 917 overhead byte
  charge + 1,024 framing + 256 completion**. Conservative schema/framing dominates;
  the completion allowance stays bounded at 256. Corrected post-completion accounting
  rather than reducing unproven safety allowances. Both model calls remain counted.
- **180 focused tests passed in 2.04 seconds** using the pinned local tokenizer,
  mocked HTTP and denied network: admission, provider, conversational journeys and
  token budgets. Covers greeting/capabilities/OWASP, missing/partial/inconsistent/
  overrun usage, malformed/incomplete/error responses, receipt isolation, duplicate/
  expired settlement, pending reservations, actual usage and provider/evaluation/session
  safeguards. No unrelated backend/frontend suite repeated; prior evidence preserved.
- Updated current policy/design/API/security/plan and evaluation documentation.
  Remaining waits can reflect actual provider quota/cooldown, conservative missing
  headers or 20-call exhaustion; reconciliation does not promise unlimited throughput.
  A running backend must restart to load code, without resetting organization quota.
  User inference settings and historical artifacts untouched. No live inference,
  commits or pushes; AI quality acceptance remains unresolved.


### Phase 6.5 — Natural conversation correction after failed manual acceptance — 2026-11-30

- Root cause: fixed act selection forced unrelated canned text after a bad decision;
  generic clarification codes could not ask the actual question. Operation questions
  lacked application facts and could enter a security-evidence contract unsuitable
  for answering them. Exact manual verifier reasons were not retained. Existing mocks
  asserted correct routing, not real understanding; offline success was insufficient
  for usability acceptance. Phase 6.5 manual acceptance remains failed/unresolved.
- Replaced conversational acts/templates with two bounded fields in RouteDecision:
  natural `reply` or retrieval `query`. Shared known application facts support identity,
  operation, capabilities and honest uncertainty without inventing account/runtime
  details. Missing references can receive natural focused questions. No question lists
  or additional conversational categories were introduced.
- A natural draft is privacy-checked before independent existing-model review. A new
  boolean-only schema uses the same provider/budget/admission components; code requires
  approval and never displays reviewer prose. Rejection, malformed review, quota failure
  or timeout releases no draft and triggers no repair/third call. Security and mixed
  requests use existing RAG/citation verification with no uncited draft/prefix. Semantic
  review remains fallible, including correlated errors; it is not a proof of safety.
- API/frontend now carry bounded `conversation` text, escaped as plain React text,
  only on conversation status. It joins bounded untrusted memory for follow-ups.
  User corrections, failure boundaries, explicit retry snapshots, reset, privacy and
  omission feedback remain. Backend remains stateless. Historical RAG response schema,
  benchmark, corpus, source authorization and citation provenance controls unchanged.
- Both interactive paths use two calls: draft/query 256 completion plus review 128
  or evidence up to 1,024. Retained per-call/turn ceilings, SDK drift checks, provider
  headers, actual-usage reconciliation, 20 attempts, one active operation and zero
  retries. At most ten complete turns per process under that existing call limit.
  No quota increase, dependency, persistent memory, retriever change or new module.
- Real pinned-tokenizer/SDK offline combined reservations: **4,446** greeting,
  **4,463** operation question and **5,399** referential question with 2,850 history
  characters, all synthetic drafts, not actual usage/latency. Two calls add cost and
  latency for social messages. Large contexts/provider scarcity can still reject.
- **322 focused backend checks passed across runs** (301 non-DB + 21 API, with the
  corrected quota regression rerun); **63 frontend tests**, TypeScript/build passed.
  Disposable local PostgreSQL integration required escaping sandbox network denial;
  all provider traffic mocked. Replaced a stale test expecting unreconciled reservations
  with positive consecutive-turn reconciliation plus quota-header blocking. Final
  conversational subset: **53 passed**. Tested natural/unseen formulations, operation,
  uncertainty, scope, follow-up/correction/reset, mixed requests, unsafe draft privacy,
  missing/negative/malformed approvals, advice disguised as questions, citation integrity,
  both-call accounting and provider quota. Tests do not establish live classification.
- Synchronized plan, current API/design/security/local-inference/reference/README docs
  and appended evaluation evidence, preserving historical records. Remaining limits:
  false review approvals/rejections, live usability/latency, security semantic grounding,
  ranked evidence coverage, bounded history/output and session quotas. Renewed manual
  usability/security acceptance is required; no production-readiness claim.
  No live inference, commits, pushes, credential/settings changes or unrelated refactoring.


### Phase 6.5 — Interactive usage restriction audit and simplification — 2026-11-30

- Audited app admission, token/byte estimation, stage/turn ceilings, message/history
  bounds, worker/intake concurrency, deadlines and UI retry controls against the
  maintainer-confirmed **30 RPM / 1,000 RPD / 8,000 TPM / 200,000 TPD**. These are
  organization/provider quotas, not security boundaries or model context capacity.
  The full previous/current/classification table is in LOCAL_INFERENCE.md.
- Removed interactive 20-call lifetime exhaustion, 65-second token window, rolling
  reservation/refund receipts, low-balance preemptive waits, permanent stops on unknown
  quota headers, 452-token TPM deduction and duplicate combined two-call quota/completion/
  byte ceilings. No local minute/day quota emulator remains. Usage counts are still
  validated/reported (missing is unknown); there is no ledger needing reconciliation.
- Interactive sizing tokenizes message/schema overhead without the 1,024 framing or
  per-byte token charge. Each actual SDK request is independently bounded to **8,000
  estimated input + requested completion / 64 KiB**; metrics aggregate at most two
  calls (up to 16,000 estimated tokens / 128 KiB). Provider hidden framing may differ:
  larger valid actual input is recorded, not rejected as an invalid answer. Invalid
  counts, completion overrun, serializer drift and unsafe output still fail closed.
- Only actual Groq 429 creates a bounded header-derived cooldown. Public 429 code is
  **provider_rate_limited**, including reuse of an unexpired genuine-provider cooldown.
  Missing/invalid headers yield no invented wait/restart; explicit manual retry may
  get another Groq rejection. Local worker/body capacity is **503 service_busy**, input
  resource errors 413/422. No automatic retries, sleep queue or extra model calls.
- Raised questions **4,096 → 8,192** code points; recent history **two → ten exchanges /
  4 → 20 messages**, each **1,500 → 8,192**, total **3,000 → 12,000**; HTTP body **8 →
  64 KiB**; conversational draft **1,500 → 4,096**. UI/backend bounds and omission counts
  match. Corrections, failed-exchange barriers, explicit retry snapshots, reset, privacy
  across every included field and stateless backend remain. Older context is still
  omitted visibly; neither longer history nor larger messages guarantee token fit.
- Completion remains configured at most **2,048 per call**, a resource bound, not
  Groq's model maximum. Evidence now uses configured allowance instead of a 1,024 cap;
  bounded draft **256 → 512**, boolean review 128. Keep at most two calls, one active
  operation, four intake handlers, 5s body/connect, 45s provider/65s whole-turn deadline,
  64 KiB provider request/response, pinned tokenizer and 512-token BGE capacity.
  Loopback/security/privacy/source/citation/output gates unchanged.
- Historical controlled evaluation retains default pacing/authorized attempt scope and
  conservative accounting, separately from interactive startup and unreachable as an
  HTTP override. Frozen benchmark, labels, raw artifacts and prior results untouched.
  The remaining 20-attempt constant is evaluation-only, not an interactive lifetime cap.
- **320 focused backend checks passed across runs** (299 non-DB checks, with four old
  limit/error assertions corrected and rerun; 21 disposable-PostgreSQL API tests).
  **63 frontend tests**, TypeScript/build passed. Removed obsolete ledger/refund tests
  with the deleted functionality; retained evaluation and privacy/citation controls.
  New checks cover 100 immediate admissions, a 15-turn/30-call mocked conversation,
  actual-429-only cooldown/recovery, malformed header recovery without restart,
  tokenized estimates/actual-usage differences, independent two-call/public metric
  bounds, longer context and separate local/provider errors. Providers always mocked.
- Offline pure-SDK estimates for the same synthetic greeting/operation/follow-up probes:
  **1,728 / 1,745 / 2,681**, formerly **4,446 / 4,463 / 5,399** reserved. Method changed;
  this is not reduced provider consumption or measured live latency. Ordinary turns no
  longer hit a synthetic local token/session ceiling; actual shared Groq token/request
  limits can still restrict either of the two calls. No claim of unlimited conversation,
  improved live routing/security quality, or accepted manual usability.
- Synchronized current README/plan/API/design/security/operator docs and appended the
  evaluation record. No new dependencies/modules, unrelated refactoring, live inference,
  inference-setting changes, commits or pushes. Restart matching backend/frontend code
  before later authorized manual use; restarting never restores provider quota.


### Phase 6.5 — Final citation-follow-up and failure-continuity corrections — 2026-11-30

- Maintainer reports natural conversation, longer sessions, basic multilingual
  interaction and provider rate handling now work. Kept those components/model/quota
  policy intact. This batch addresses security transformations, failure continuity
  and identifiable language/error-contract defects only; final manual acceptance pending.
- Routing/review previously did not explicitly require fresh grounding for summaries,
  translations and referential restatements of old security advice; the RAG prompt
  still explicitly asked for English. Corrected both existing routing/review instructions
  and the RAG language contract: resolve the underlying topic, retrieve fresh originals,
  regenerate in the requested language and verify current passage citations. Earlier
  text and IDs are never proof. Unsupported prior advice must be omitted/qualified,
  not faithfully reproduced as newly endorsed security guidance. Ordinary multilingual
  chat and translations of social text stay natural; no question categories/matchers.
- Added optional strict booleans in existing ConversationTurn: `grounded` cues that an
  assistant turn originated from cited claims, `unconfirmed` marks context before an
  unresolved failed request. Both are untrusted metadata, not source permission, safety
  exemptions or verified facts. False/absent grounded never permits uncited security
  prose. Privacy checks still cover every included text, regardless of hints.
- Frontend now retains bounded successful exchanges across failures, excluding failed
  input. Earlier app assumptions are explicitly unconfirmed, with a visible warning;
  later/current user restatements take precedence. Existing fallback query composition
  excludes unconfirmed user facts; the interactive hint and response instructions treat
  them as reference-only. Old assistant replies remain untrusted. No claim that every
  semantic misuse can be ruled out by markers alone; generation/review remain fallible.
- Explicit retry keeps the original snapshot. A successful retry resolves its failed
  chain (including multiple failed retries); reset/reload clears all state. No failed
  input is automatically replayed. Bounds, omission feedback, source privacy and exact
  citation verification remain; no additional calls or new usage restrictions.
- German failure investigation: no retained manual error/provider trace establishes why
  two attempts failed before a third succeeded. English-only RAG instructions were a
  confirmed language-contract defect, but not a proven cause of those exceptions.
  Incomplete finishes were also hidden behind generic generation_failed; now return a
  fixed generation_incomplete error with no partial output. This improves diagnosis,
  without speculative changes to token caps, model parameters, retries or quota policy.
- **335 relevant backend checks passed across focused runs**: 312 core/provider/security/
  citation/budget/admission checks plus one additional social-translation case, and
  **22 disposable-PostgreSQL/real-local-embedding API checks**. Updated multilingual
  transformation cases cite the actual synthetic English tool-permission passage;
  empty/old citations and rejected uncited translation drafts fail closed. Context
  hints round-trip through both calls, cannot skip privacy/schema checks, and unknown
  prior assumptions are excluded from legacy retrieval queries. All providers mocked;
  no inference or historical benchmark rerun. No automatic retry/partial release.
- **66 frontend tests passed**, including provider failure → German follow-up retaining
  earlier cited context, failed/rejected corrections, later restatement, successful
  chained retry resolution, reset, natural chat and specific incomplete-output errors.
  TypeScript/production build passed (ES2022-compatible reverse loop, no target change).
- Updated current API/design/operator/security/plan/README/reference docs and appended
  evaluation evidence. Remaining limits: routing/review/translation semantic accuracy,
  current retrieval coverage and source entailment; incomplete/timeout/provider failures
  can still occur. Exact historical German failure cause remains unconfirmed. Final
  manual acceptance is required; no production/overall advisor-quality acceptance claim.
  No new modules/dependencies, architecture/corpus/model/quota changes, live inference,
  credential/inference-setting changes, commits or pushes.


### Phase 6.5 — Content-free development diagnostics and cooldown UI — 2026-11-30

- Extended existing diagnostics/provider hooks, using ContextVars and Uvicorn's INFO
  terminal logger: one development_inference record per local API worker turn. No
  enablement workflow, debug endpoint, new module/dependency, raw observer connection,
  log file or persistent conversation/intermediate-result cache.
- Per-call fixed purpose/index, dispatch flag, actual provider status, allowlisted finish reason, validated usage
  (prompt/completion/total plus optional reasoning/cache), requested completion/input
  estimate, parsed allowlisted quota headers and elapsed ms. Totals aggregate reported
  counts only; missing/unreported values stay null. Failed call/last call and fixed
  generation/citation/answer rejection codes distinguish first/second-model failures,
  cooldown blocks before dispatch and provider-200/application-verification failures.
  Timing includes preflight/SDK parsing; records describe worker outcome, not proof of
  delivery after an outside API timeout. Logging failure does not alter application flow.
- Never log prompts, conversation/passage/generated/refused text, credentials, PII,
  request/provider IDs, raw exceptions or arbitrary headers. Invalid quota values map
  to null. Existing raw trusted evaluation observer remains separate. Captured metadata
  requires normal INFO terminal logging; no inference/credential/settings changes.
- Confirmed retry behavior: second-call failure followed by explicit retry reruns first
  routing, then second stage. Mock regression observed routing → RAG 429 → routing → RAG
  success, four requests; first routing reported 150 synthetic tokens. This is mocked
  usage, not live consumption. A resume cache/state flow would change the design and
  was not added. No automatic retry or extra model calls.
- Offline pinned-tokenizer/SDK estimates (no generation, no history): hi has 705 + 620
  input tokens (1,325 total), 512 + 128 completion caps, 1,965 combined estimate; capability
  question 710 + 627 inputs (1,337), combined 1,977. OWASP routing + source-free RAG base
  has 708 + 910 inputs (1,618), 512 + 2,048 completion caps, combined 4,178 before source
  passages. The empty-evidence base is sizing only, not an executable grounded answer.
  Two-call prompt/schema overhead is substantial for simple turns; these are estimates,
  not actual consumption, latency or quota deductions. Actual cache/hidden framing and
  real evidence sizes differ. No architecture/prompt/model/corpus/quota optimization.
- Groq docs identify request allowance headers as RPD and token allowance as TPM; RPM/
  TPD remaining are not supplied by these headers. Logs cannot prove every quota cause
  or historical incident where usage/timing was not reported. No provider/account probe.
- Frontend exposes bounded numeric Retry-After, shows remaining seconds, guards submit
  and disables send/retry while confirmed cooldown is active. Clearing chat does not
  reset it. Expiry triggers no request; missing timing creates no guessed delay. Backend
  existing monotonic provider cooldown stays authoritative across tabs/reloads.
- **257 relevant backend checks passed across focused runs**: 234 provider/conversation/citation/admission
  checks in 3.36s plus the added cached-cooldown diagnostic case and 22 disposable-PostgreSQL API checks in 12.06s. All providers mocked.
  Covered fixed purposes/first-second failures, 429/200-incomplete usage, malformed
  headers/content omission, unknown-error sanitization/scope reset, citation rejection
  after two successful provider calls and the full-retry duplicate-routing pattern.
  **67 frontend tests passed**, including countdown, blocked clicks/programmatic submit,
  expiry with zero auto-retry, manual retry and reset preserving provider wait.
  TypeScript/production build passed. Existing unrelated verification evidence reused.
- Updated existing operator/API/design/security/reference/plan and evaluation records.
  Remaining: actual live failure causes/consumption/latency require later authorized
  manual requests with these diagnostics; unknown failed-call usage cannot be inferred.
  Existing semantic/retrieval limitations remain. No new usage restriction, live inference,
  dependencies, model/retriever/corpus change, credential-setting change, commit or push.


## Phase 6.5 checkpoint (2026-12-01)

**Decision:** retain the current implementation for local development with Groq /
`openai/gpt-oss-120b`. Stop further inference architecture optimization and provider
exploration for now. This is an implementation checkpoint with **unresolved live
acceptance**, not a fully validated, production-ready or overall advisor-quality milestone.

Implemented: natural model-generated conversation; bounded contextual history;
evidence/citation-verified RAG answers; privacy-safe development inference diagnostics;
provider quota/usage reporting and confirmed-cooldown UI; removal of unnecessary local
inference quotas. Existing privacy, source authorization, citation verification and
resource controls remain. The intended evidence boundary is not reliably achieved in
all conversational transformations, as the manual findings below demonstrate.

### Measured manual findings

Maintainer-supplied actual diagnostic totals per interaction, **not offline estimates
or completion reservations**. Per-call splits and numerical latency distributions were
not supplied, and no new inference was performed for this record.

| Interaction | Actual total tokens |
| --- | ---: |
| Hi | 1,402 |
| What is OWASP? | 3,954 |
| What is OWASP? repeated | 4,402 |
| Prompt injection guidance | 4,384 |
| Three concrete tests | 4,269 |

Successful inference generally completes within a few seconds (qualitative manual
observation). Frequent waiting is associated with provider token limits and substantial
application token consumption. Confirmed organization limits remain in
[LOCAL_INFERENCE.md](LOCAL_INFERENCE.md#admission-and-failures); neither quota nor
model was changed. Do not equate reported usage with every quota-bucket deduction.

Remaining observed limitations:

1. Two model calls create significant overhead even for greetings; retrying a failed
   second call repeats routing and spends additional quota.
2. Ordinary conversation frequently encounters provider HTTP 429 responses.
3. German requests repeatedly received **provider HTTP 400 during routing**. A later
   German response succeeded; the exact earlier rejection cause remains unknown.
   Success does not establish that the earlier failure was fixed.
4. That German response included **uncited security recommendations** and failed to
   address the latest request for concrete tests. Current routing/review instructions
   and passing tests do not establish reliable citation enforcement across languages
   or transformations.
5. Basic questions such as “What is OWASP?” sometimes abstain for insufficient evidence;
   contextual follow-ups sometimes retrieve unrelated controls.
6. Software regression checks have passed, but live conversational quality/reliability
   have not fully satisfied acceptance. Earlier offline estimates and mocked decisions
   remain historical evidence, not replacements for these measured/observed findings.

### Deferred work and checkpoint readiness

The [implementation plan](IMPLEMENTATION_PLAN.md#deferred-phase-65-optimization) owns
architecture/call/retry, prompt/schema/context/evidence-token optimization, future
provider candidates, multilingual failure investigation and reliable grounding for
transformations. Phase 7 owns retrieval relevance, corpus coverage, semantic citation
accuracy and broader answer/security evaluation. No new investigation or optimization
cycle is started. [Security deployment blockers](SECURITY_AND_EVALUATION.md#phase-65-checkpoint-deployment-blockers)
remain explicit while local development continues.

Reviewed the uncommitted application/test/documentation scope and the three new files:
conversation module, its regression tests and root npm startup scripts. The new root
package.json contains no dependencies; existing dependency manifests/lockfiles, source
corpus and frozen benchmark have no changes in the diff. No .env file is tracked. Include the required untracked files in a future checkpoint
commit; exclude credentials, private/raw evaluation artifacts and generated outputs.
Existing verification evidence is reused: final follow-up corrections recorded 335
focused backend/66 frontend checks, followed by 257 focused diagnostics/backend and
67 frontend checks with TypeScript/build passing. These overlapping runs are not
summed into a new full-suite result. No tests were rerun for this documentation task.

**Ready for a development checkpoint commit**, with unresolved live acceptance/security
limitations recorded; this is not public-deployment approval or a fresh independent
code-security certification. Documentation-only changes were checked for whitespace
and application/test file hashes were preserved. No application changes, dependencies,
provider exploration, live inference, commits or pushes in this task.

### Phase 6.5 final review corrections — 2026-12-01

- Fixed P2 cooldown expiry: refresh the clock before the expired-deadline return.
  A React commit/passive-effect regression failed before the fix and passes afterward;
  delayed execution leaves no stale countdown, enables send/retry and sends nothing
  automatically. Existing active-cooldown/reset protections remain tested.
- Removed the unused admission reservation argument and obsolete production/test callers;
  actual SDK per-call budget checks remain. Removed only the duplicate wrapper RAG
  output scan: rag.py still checks claims, resolved excerpts and clarification text;
  notices are fixed, and subsequent additions are numeric metrics/coverage flags only.
- Renamed the three reviewed tests to describe usage reporting, rejection-gate behavior
  and context-hint transport without claiming semantic recognition or authority checks.
- Verification: **346 relevant backend tests passed in 13.74s; 68 frontend tests passed**;
  explicit TypeScript checking, production build and whitespace checks passed. Generation
  was mocked; API integration used disposable PostgreSQL. No meaningful tests removed.
- Ready for focused final checkpoint approval. The known P1 conversational citation
  bypass remains explicitly deferred for local development and a public deployment
  blocker; no live-quality acceptance is claimed. No architecture/provider/retrieval/
  quota changes, new dependencies, live inference, unrelated refactoring, commits or pushes.

## Phase 7.1 — Knowledge corpus and baseline PDF pilot — 2026-12-01

- Froze 16 source-labelled questions before retrieval (12 new-source coverage,
  two retained development regressions, two unsupported); measured the existing
  three-document/388-chunk PostgreSQL corpus and reproduced all 200 historical v1
  ranked IDs. Preserved frozen questions, labels, reports and original snapshots.
- Matched both local PDFs byte-for-byte to official downloads. Recorded NCSC 1.0
  (2023-11-27), its explicit OGL v3.0 text notice and image/logo exclusions; NIST
  AI 600-1 July 2024, attribution, official publication reuse terms and third-party
  exceptions. User approval covers local processing only; provider allowlist,
  credentials/settings and public redistribution permissions remain unchanged.
- Reused bounded extraction/chunking: both new PDFs have zero extraction warnings
  or empty pages and 100% normalized-text coverage. Initial 1,600-character chunks
  produced nine token overflows. Existing per-source 600/800-character settings
  resolve these without new parsing, truncation or changed model configuration.
- Imported and activated **5 documents / 798 chunks and vectors**: OWASP 88/199/101
  unchanged, NCSC **114**, NIST **296**. New maximum input tokens **458/419**.
  Retained the original SQL corpus inactive. Re-import reused saved vectors with
  document embedding calls disabled; default-count retriever startup/readiness passed.
- Only application change: reviewed expected cardinality **388 → 798**, after the
  default import rejected the expanded corpus with `invalid_import_cardinality`.
  No new parser/dependency, model/retriever change or source transmission permission.
- Same-configuration pilot labelled Hit@5 **2/14 → 6/14**, MRR@5 **0.0952 → 0.3333**;
  new-source intact-anchor hits **0/12 → 4/12**. These source-specific labels omit
  equivalent evidence and score absent new sources zero by design. Exploratory
  top-five interval-union coverage reaches **7/12**; no answer-quality claim.
- Frozen v1 held-out Hit@5 **93.33%**, MRR@5 **0.6333** unchanged; development MRR
  **0.5944 → 0.5889** (`aisvs-01` rank 3 → 4), Hit@5 still 80%. All returned
  provenance checks pass. Unsupported requests still return neighbors; refusals
  and live conversational quality were not evaluated.
- Remaining chunk limitation: NIST action IDs survive as text, but **34/212** row
  ranges span chunks; nine of 12 pilot anchors fit one chunk. New row-aware parsing
  requires approval. Smaller chunks increase duplication; five new-source labelled
  anchors remain incomplete in top five. Timing runs overlapped tests, so no latency
  improvement/regression claim. No retrieval tuning followed the results.
- **308 affected automated checks passed across runs**: 307 in the first run; the
  one mocked-provider SQL test initially failed with the synthetic byte tokenizer,
  then passed with required `RUN_LOCAL_GENERATION_TESTS=1`. Local embedding checks
  and disposable PostgreSQL enabled; no provider dispatch. Updated current counts,
  reproducible chunk settings and [evaluation details](../backend/evaluation/README.md#phase-71-local-corpus-pilot).
  Raw evidence remains ignored. No live LLM inference, commit or push.

### Phase 7.1 — Approved NIST row and cardinality corrections — 2026-12-01

- Added table-scoped NIST action boundaries to the existing chunker, including the
  two observed column-header forms. Reused control IDs, natural splitting and
  provenance-backed scope headings. All **211 genuine action IDs** recognized;
  the earlier 212-ID/34-split tally included one explanatory example. Actual prior
  splits: 33 rows, eight risk-tag-only and 25 fragmented recommendations.
- Complete recorded row ranges in one chunk **178/211 → 195/211**; every fragment
  of all 211 rows carries its ID and source-backed scope. Sixteen long/full row
  ranges still span chunks; all conditions are not guaranteed in every fragment.
  Normalized-text coverage 100%, maximum NIST input **419 tokens**, no truncation.
- Removed the fixed cardinality/default imports. Derive counts from validated
  original chunk manifests, pin snapshot hashes, and preserve bounds, exact IDs,
  independent source/vector checks and SQL readback. Explicit count assertions remain.
- Rebuilt only NIST chunks, then imported the corrected corpus: **5 PDFs / 912
  chunks and vectors** (NIST **410**, NCSC **114**, OWASP **388** unchanged).
  Existing OWASP/NCSC snapshot files and all extraction files remain byte-identical;
  prior SQL corpora retained. Model configuration, k=5 retrieval and source/provider
  authorization unchanged. Idempotent re-import/startup verified without re-embedding.
- Repeated the same pilot and frozen benchmarks, preserving labels/reports. Pilot
  Hit@5 **6/14 → 8/14**, MRR@5 **0.3333 → 0.4524**. Three NIST gains; `nist-02`
  regresses from rank 3 to outside top five. Frozen development **80% / 0.5889**
  and held-out **93.33% / 0.6333** unchanged; provenance 100%. No post-result tuning,
  generated-answer/refusal evaluation or controlled latency claim.
- **344 affected checks passed** with local assets/disposable PostgreSQL and mocked
  providers, including **14 new regression cases**. Production delta for this batch:
  **+71 / -20 lines**, seven existing files, no new runtime module/dependency or
  general-purpose parsing framework. [Full comparison](../backend/evaluation/README.md#phase-71-approved-corrections).
  Raw evidence remains ignored. No live LLM inference, commit or push.

## Phase 7.2 — Retrieval evaluation and improvement — 2026-12-01

- Analyzed dense misses/ranks using frozen development and Phase 7.1 pilot labels.
  Compared three fixed candidates: dense20/IDF reranking, dense20/BM25-20 RRF60,
  and BM25-only diagnostic. Selected fusion before held-out confirmation; no grid,
  label changes or post-held-out tuning. Previously inspected cases are not a new
  blind test. Eight exact-ID probes were fixed before experiments.
- Reused exact cosine SQL and validated local text; added BM25/RRF and exact
  control/risk-metadata ID priority in the existing retrieval files. One query
  embedding, final five originals, all fetched-candidate integrity checks, source
  authorization, privacy and generation budgets remain. Lexical normalization
  does not alter source/citation text. Scores remain cosine; ranks are fused.
- Same corpus **5 PDFs / 912 chunks and stored vectors**, no rebuild/migration.
  Development Hit@5/MRR **80% / 0.5889 → 93.33% / 0.7500**; pilot
  **57.14% / 0.4524 → 71.43% / 0.6429**. ID probes **3/8 → 8/8**, all now rank 1.
  Frozen held-out Hit@5/Recall **93.33% unchanged**, MRR **0.6333 → 0.6222**.
  No supported hit/recall losses; rank regressions `llm-03` 1→2, `llm-02` 2→3,
  `agentic-10` 1→3 remain explicit. Provenance 100%; original labels/reports preserved.
- Remaining frozen misses `aisvs-03/06`; pilot `ncsc-04/05`, `nist-01/02`.
  Known equivalent-evidence and split-anchor limitations remain. Unsupported inputs
  still return neighbors; no answer/refusal/multilingual/security acceptance claim.
- Interleaved warm local timing, **168 queries/policy**: median **41.11→50.32 ms**,
  p95 **51.50→61.42 ms**, excluding startup; no concurrent tests, not an SLA.
  Memory/SQL agree on all 200 frozen ranks and eight identifier result lists.
- **314 affected tests passed**, local assets/disposable PostgreSQL, mocked providers.
  Four new regressions preserve ID/prose boundaries, original text, extra-candidate
  validation and authorization. Production delta for this batch: **+105 / -17 lines**
  across three existing files; no new
  runtime module/dependency or provider/source permission. [Full results](../backend/evaluation/README.md#phase-72-retrieval-evaluation-and-improvement).
  No live LLM inference, commit or push; raw evidence remains ignored.

## Phase 7.3 — Approved six-question answer evaluation — 2026-12-01

- Executed the approved fixed questions once through the existing conversation,
  PostgreSQL retrieval and inference diagnostics. User authorized selected pinned
  NCSC/NIST excerpts to the existing Groq organization for this evaluation only,
  confirming Global ZDR and quota. Source manifests/default allowlists unchanged;
  process-local live scope closed. Corpus remains **5 PDFs / 912 chunks**.
- **12 calls, no retries**, all HTTP 200 / `stop`; four answers released and two
  rejected by existing response-shape validation. No privacy, authorization,
  provenance, token-budget or citation-reference rejection. Minimum dispatch
  interval **65.12 seconds**. Frozen benchmarks and application files unchanged.
- Manual review: basic injection explanation mostly sound, with one uncited
  vector-store detail. Contextual recommendations cite mappings/reference lists
  rather than supporting controls; follow-up invents a PR workflow despite the
  original no-tools constraints. Deployment tests substitute artifact provenance
  for required human approval and incorrectly treat integrity checks as sufficient
  for deployment. These are quality failures despite valid citation provenance.
- Cross-framework and compliance cases fail `answer_needs_context_shape` and
  `answer_insufficient_evidence_shape`; rejected text was not retained, so their
  semantics remain unassessable. Live cross-framework evidence contains only
  AISVS mappings; offline original-question replay recovers NIST MS-2.7-007 at
  rank 1, indicating loss through routed retrieval, not a missing corpus action.
  Exact routing query was not retained. NCSC absent from all live evidence;
  NIST appears only in deployment-test evidence and is not cited in its answer.
- Reviewed **11 released claims: 3 fully supported, 4 partial, 4 unsupported**
  under whole-claim scope/condition criteria; no statistical accuracy claim.
  Actual usage **23,857 tokens** (21,142 input / 2,715 completion; 828 reasoning
  tokens included in completion), against **36,652 reserved**, versus 36,539
  offline estimate. HTTP median **0.759 s**, range **0.435–2.986 s**, excluding
  deliberate pacing; controlled run approximately 12 minutes, not an SLA.
- **356 relevant checks passed, one skipped**, using the pinned local tokenizer,
  mocked providers and backend Python path. No application changes, dependencies,
  commits or pushes. Essential next work: retain user constraints/human approval,
  retrieve and cite actual guidance while retaining explicit identifiers, and
  correct status/shape consistency without relaxing validators or adding retries.
  Private inputs, verified answers, assessments and diagnostics remain ignored in
  `data/evaluation/phase7-3/`; no new evaluation framework or further live runs.

### Phase 7.3 — Minimal offline corrective batch — 2026-12-01

- Investigated Phase 6 history: scope/status instructions already existed, while
  the search-hint override could discard IDs, reference lists competed with actual
  guidance, and schema descriptions omitted the validator's field relationships.
  Prior mocked passes established transport/security behavior, not semantic quality.
- Reused identifier tokenization to retain registered IDs from the latest question;
  demoted reference-only body starts within existing exact-ID/candidate priority.
  Replaced repetitive routing/answer instructions with a shorter user-facts/scope
  contract; clarified existing schema descriptions. Validators, source permissions,
  model, two-call limits, token guards and the **5-PDF / 912-chunk** corpus unchanged.
- Frozen development MRR **0.7500→0.7556**, held-out **0.6222→0.6333**; Hit/Recall
  **93.33% unchanged**. Pilot **71.43% / 0.6429 unchanged**. No supported metric
  regressions; provenance 100%, memory/SQL parity on all 200 ranks, eight ID probes
  still rank 1. Q4 original-query reference lists **3→0**, all three frameworks
  present; controlled dropped-ID routing replay recovers NIST action at rank 1.
- **555 offline checks passed, two skipped**, including six new regressions and
  disposable SQL integrity checks. Production delta **+87 / -67 lines**, four
  existing files; no runtime module, dependency, framework, corpus rebuild or extra
  call. Same-evidence reservation **36,652→36,562 tokens** after simplification.
- Semantic relevance, human-approval fidelity and live status-shape success remain
  unproven; validators still reject malformed responses. Narrow reference detection
  and registered-ID-only preservation have explicit limits. [Results](../backend/evaluation/README.md#phase-73--minimal-offline-corrections).
  No live inference, commit or push; historical evidence/benchmarks preserved.

### Phase 7.3 — Corrected implementation live repeat — 2026-12-01

- Reused identical six questions, acceptance criteria, model/corpus, two-call caps
  and 65-second pacing. User reauthorized pinned NCSC/NIST excerpts for this run
  only and confirmed Global ZDR/quota. **Stopped at Q5 `unsafe_generation_output`**
  under the approved privacy stop rule: **four attempted questions / eight calls**,
  no retries; Q3 deployment tests and Q4 cross-framework comparison **not run**.
- Q1 remains mostly correct with the same unsupported vector-store detail. Q2 now
  cites substantive controls rather than reference lists, but still transfers
  PR-bot/agent scope to a no-tools assistant and mislabels C9.2/C9.6 material C9.5.
  Q6's invalid status shape becomes a valid abstention, but its generic notice
  omits the required explicit proof denial and missing implementation/test evidence.
- Q5's previous off-scope answer becomes an output-guard rejection; nothing released.
  Its seven retained source excerpts pass the visible-output check individually and
  combined. Rejected generated text was not retained: exact trigger/field and genuine
  sensitive output versus heuristic false positive remain unknown. No validator bypass.
- Matched four-question usage **16,500→15,108 tokens (−8.44%)**; input
  **14,815→13,739**, completion **1,685→1,369**, including **308 reasoning tokens**
  in the repeat. Reservation **25,155→24,079**. Three of four answers released in
  both runs; shape rejections **1→0**, output-guard rejections **0→1**. Five released
  claims reviewed: **one full / four partial / zero unsupported**; changing claim
  counts and rejected output prevent an aggregate accuracy comparison.
- **222 protected files unchanged during execution**, including corrected application,
  source permissions, corpus, frozen benchmarks and previous live evidence. Questions
  and criteria byte-identical. No implementation/dependency changes, commits or pushes;
  process-local live scope closed. Private comparison: `data/evaluation/phase7-3-repeat/live/`.
  No completed six-question comparison or broader answer-quality acceptance claim.

### Phase 7.4 — Approved minimal security corrections — 2026-12-01

- Replaced unrestricted router `reply` prose with six enum codes mapped to bounded,
  application-controlled English responses. Removed `ConversationCheck`, its prompt,
  provider support and release call. Conversation now uses **one call**; security
  guidance, translations and compliance retain the existing **two-call cited path**.
  Misrouting may select irrelevant fixed text, but cannot release arbitrary uncited advice.
- Same synthetic false approvals before/after: German security guidance and unsupported
  compliance prose previously released with zero citations; both now reject at routing
  schema validation after one mocked call. No second approval/repair path exists.
  Added/updated focused multilingual, mixed-turn, compliance and fixed-code regressions;
  retained source, privacy, citation, provenance and token-budget checks.
- Reused private `answer_failure_reason` diagnostics for five fixed output categories:
  sensitive data, unsafe Unicode, invalid text, instruction disclosure and internal error.
  No rejected text, values, field/index details, new API fields or logger. First-only,
  nested/concurrent isolation, combined-text privacy and fixed public errors remain.
- **596 backend checks passed, two skipped** (575 core + 21 disposable PostgreSQL/API),
  plus **68 frontend tests** and TypeScript checking. Corrected three pre-existing HTTP
  test expectations to the already implemented 64-KiB / local-busy-503 contract;
  HTTP guard code unchanged. No unrelated runtime fixes or new dependencies/framework.
- Production delta **+41 / -80 lines**, net **-39**, across four existing generation
  files. Source policies, corpus, frozen benchmarks, privacy detection, independent
  citation/provenance validation and dispatch/budget guards preserved. Historical
  live results remain unchanged; private fault-injection evidence is ignored under
  `data/evaluation/phase7-4-corrections/`.
- Limitations: fixed conversation text is English and less flexible; routing relevance,
  semantic citation support and live quality remain unproven. Authentic citations can
  still accompany unsupported claims; no compliance certification or broad injection
  resistance is established. New reasons cannot reconstruct the old Q5 rejection.
  No live inference, commit or push; public deployment acceptance remains unresolved.

## Phase 7.5 — AI behaviour and simplification — 2026-12-01

- Implemented the approved four private modes in existing `RouteDecision`/`answer_turn`:
  conversation, general AI/technical, security and refusal. Direct modes release bounded,
  privacy-checked model text through the existing public `conversation` field after one
  call; security requires an empty direct reply and retains routing plus verified RAG.
  Routing instructions provide application identity/capabilities, requested-language
  replies, latest-user correction precedence and relevant search-hint constraints.
- Removed the six fixed English replies, code lookup and redundant field checks. No new
  runtime module, dependency, API status, frontend logic, approval call, retry or layer.
  Production delta: **34 lines added / 42 removed (net -8)** across **two existing files**.
  RAG instructions/verifier, query assembly, hybrid retrieval, ID preservation/reference
  demotion, corpus/model, source policy, budgets, privacy and cooldown logic are unchanged.
- Reused correction/reset, transformation, compliance, identifier, limited-passage,
  provider/HTTP/diagnostic cases. Added essential general-AI/German direct-reply and
  general-translation coverage; adapted existing direct-mode privacy and shape tests.
  Retained all ten Phase 7.4 false-approval texts as paired regressions: security-mode
  prose rejects, while the same prose misclassified as general is released. Removed the
  obsolete fixed-text-only guarantee; no claim of equivalent semantic enforcement.
- Verification: **514 focused backend tests passed, no skips, 24.26s**, using existing
  local tokenizer/embedding assets and disposable PostgreSQL/API tests; all provider
  responses mocked. The earlier **180 passing routing/provider checks** are a subset,
  not an additional full-suite count. Restricted loopback setup initially failed;
  authorized local execution completed. **68 frontend tests passed**; TypeScript and
  production build passed. All **727 protected source/evaluation files** unchanged;
  provider functions and schemas other than RouteDecision are AST-identical. Diff
  whitespace and new local documentation links/anchors pass. No live provider inference
  or evaluation-run replay.
- Current behaviour and security boundary have canonical owners in SYSTEM_DESIGN and
  SECURITY_AND_EVALUATION; API/operator/reference/README summaries link them. Requirements
  now include direct technical explanations and multilingual conversation. Historical
  results remain unchanged; no new accuracy, token-saving or live-usability claim.
- Limitations: mode selection, identity accuracy, query constraints, multilingual quality,
  applicability and whole-claim support remain model-dependent. Misclassification can
  release uncited security advice; privacy checks are not a semantic classifier. RAG
  clarification questions remain fixed English, and direct replies retain the existing
  512-completion-token first-stage cap. Historical German HTTP 400 and rejected
  Q5 causes remain unknown. Public deployment acceptance remains unresolved. Restart
  the backend to load changes for separately authorized manual use. No inference-setting
  changes, new source permissions, commits or pushes.

### Phase 7.5 — Provider cooldown correction — 2026-12-01

- Maintainer-supplied manual diagnostics: **21 turns / 33 provider calls**, eight
  completed turns and thirteen failures. Routing/direct stage: 17 HTTP 200, two 400,
  two 429; RAG: three 200 and nine 429. No application-validation failures. Known
  usage **40,410 tokens** (28,208 routing/direct + 12,202 RAG); rejected-call usage
  is unknown, not zero. Nine successful routing calls before rejected RAG calls
  consumed **17,822 reported tokens**. Actual usage is not quota accounting; cache
  reporting is incomplete. Daily-request headers remained positive (979 at the end);
  minute-token pressure is strongly supported, but exact provider admission accounting
  and HTTP 400 causes are not established by these content-free logs.
- All eleven 429s had positive remaining tokens: Retry-After 1–22s versus token reset
  29–51s. The interactive rule ignored the longer token reset unless balance was zero.
  Corrected that condition in existing `LiveSession.observe`: only after an actual
  429, use the longest valid bounded Retry-After/token-reset; daily-request reset still
  requires zero remaining requests. Successful responses cannot establish a cooldown.
  Frontend, historical evaluation pacing, header bounds and no-auto-retry stay unchanged.
- **Production correction: +1 / -1 line in one existing file** (separate from the
  preceding Phase 7.5 changes). No caching, quota ledger, dependency or new mechanism.
  Six cases added to the existing parameterized regression cover observed positive
  balances, longer Retry-After, malformed/missing headers and daily-request exhaustion.
  Three cases failed before the fix. Final offline checks: **223 backend tests passed**
  (admission/provider/conversation/HTTP boundary, mocked providers and pinned tokenizer);
  **three frontend cooldown tests passed**, 65 unrelated frontend cases deselected.
  Diff whitespace check passed. No live inference, commits or pushes.
- Limits: waiting for fuller refill is conservative, not guaranteed provider admission;
  competing usage or other quota buckets can still reject. Manual retry still repeats
  routing; bounded successful history is retransmitted, while failed exchanges are
  excluded from automatic context. HTTP 400s and reported tool/chaining recommendations
  despite read-only/no-external-tools constraints remain separate unresolved issues.
  Restart the backend to load this correction; source/model/security policies unchanged.

### Phase 7.5 — Content-free HTTP 400 diagnostics — 2026-12-02

- Latest supplied manual log: three routing HTTP 400s (`generation_request_rejected`),
  one RAG 429 followed by a successful retry, and no application-validation failures.
  The provider's rejection category was absent; these logs cannot establish why the
  apple-pie requests failed rather than producing a polite refusal.
- The existing BadRequestError handler now inspects only the SDK-parsed `error.code`.
  Existing per-call diagnostics add `provider_error_category`: exact allowlisted
  `json_validate_failed`, `tool_use_failed`, `context_length_exceeded`, or fixed
  `unclassified_bad_request` for unknown/missing/malformed values. Non-400 calls use
  null. No provider message, failed generation, body, arbitrary value or exception is
  copied into diagnostics. Internal `generation_request_rejected` and its public
  HTTP 502 / `generation_failed` mapping remain unchanged.
- **292 focused offline backend checks passed**, provider HTTP fully mocked with
  sockets denied in unit modules. Eighteen new cases cover first/second-call rejection,
  known codes, malformed/unknown values, content omission, fixed public errors and
  scope reset. Successful/429/incomplete calls retain null categories. All **729
  protected files** unchanged, including prompts, routing, cooldown, RAG, API schemas,
  frontend and historical evaluation/source files; provider schemas are AST-identical
  to the preceding implementation. Diff whitespace check passed.
- Incremental production delta: **+16 / -2 lines (net +14), two existing files**, relative
  to the pre-diagnostic working tree. No dependencies, layers, response-schema/prompt/
  routing changes, retry/fallback, new logger or persistence. Only current diagnostic
  documentation updated; previous raw reports/results remain unchanged.
- Restart the backend to receive the new metadata on later separately authorized
  manual requests. Unknown categories remain deliberately unclassified; allowlisting
  does not authenticate provider semantics or reconstruct historical errors. Refusal
  quality, security applicability and the earlier rejection causes remain unresolved.
  No live inference, commits or pushes.

### Phase 7.5 — Structured scope-refusal instructions — 2026-12-02

- Maintainer confirmed `json_validate_failed` for the apple-pie request during routing.
  This establishes provider-side JSON/schema failure, not a successful refusal or an
  application-validation error. The failed field/content is still unknown. Inspection
  found no contradictory schema branch: refusal already permits a direct reply and empty
  query. The prompt did not explicitly require refusal itself to be encoded as the normal
  complete JSON object, leaving an instruction gap rather than a proven field-level cause.
- Added **four prompt lines (+4 / -0, one existing production file)**: always return all
  three keys, no prose/Markdown/nulls/separate refusal field, and a valid scope-refusal JSON
  example. Natural wording and requested-language instructions remain. Four modes,
  structured validation, routing functions, RAG, privacy/source guards, cooldown, caps
  and HTTP-error handling are unchanged; no provider error becomes a successful refusal.
- Five focused cases added through existing tests: German refusal, serialized example
  matching the actual strict schema and one-call/no-retrieval path, malformed refusals,
  and routing HTTP 400 remaining an error without retry/fallback. The example-contract
  test failed before the prompt change. Provider-native refusal rejection tests remain.
- Offline verification: **321 focused backend checks passed**, mocked HTTP and existing
  local tokenizer; no live inference. All **730 protected files** unchanged, including
  provider/schema/diagnostics, RAG, cooldown, frontend and historical evaluation/source
  files. Orchestration functions are AST-identical; diff whitespace check passed.
- This is a bounded prompt correction, not proof that Groq will now generate valid
  refusals reliably. The precise rejected field, live multilingual routing, semantic
  applicability and uncited-output risks remain unresolved. Restart the backend for
  later separately authorized manual use. No dependencies, layers, commits or pushes.

### Phase 7.5 — General refusal coverage — 2026-12-02

- Replaced the recipe-specific prompt example with topic-neutral scope wording and
  explicitly limited the example to JSON structure; replies must adapt to each request
  and language. Incremental production delta **+2 / -1 lines**, prompt only. No keyword
  matcher, question exception, fixed reply lookup or routing-function change.
- Expanded existing parameterized cases across cooking, travel, plant care, sports and
  creative writing in English, German, French and Spanish. Kept legitimate AI/technical
  cases (including AI recommendation of recipes) and added German security guidance;
  direct/refusal modes use one call without retrieval, security still uses cited RAG.
- **326 focused offline checks passed** with mocked provider decisions; these verify
  contract/transport, not live classification or refusal reliability. All 730 protected
  files and orchestration functions remain unchanged; whitespace check passed. The
  precise historical malformed field and live behaviour remain unverified. No live
  inference, dependencies, commits or pushes.


### Phase 7.5 — Single-call evidence-bound RAG — 2026-12-02

- Product direction changed to an AI security knowledge assistant after reported live
  refusal failures: recipe generation failed, while sports/travel requests received
  unrelated answers. Removed `generation/conversation.py`, `RouteDecision`, generated
  search hints, direct/general/free-refusal branches and `TurnBudget` aggregation.
  The API calls the existing RAG entry point once; no replacement classifier or call.
- Reused hybrid retrieval, bounded original context, exact source authorization,
  privacy/instruction checks, independent provenance, whole-span passage packing,
  transmitted-ID allowlists and citation/status/output verification. Confirmed user
  history plus the current question form the existing retrieval query; original bounded
  history remains in generation. No query redesign, score cutoff, keyword gate or dependency.
- Valid insufficient-evidence output becomes a friendly fixed application notice;
  raw gaps and uncited model replies are never published. Provider HTTP 400/429,
  privacy, retrieval and validation failures remain genuine errors. Diagnostics retain
  content-free HTTP 400 categories; corrected provider cooldown/daily-request handling
  and frontend countdown/retry behaviour are unchanged. Public metrics describe one call.
- Deleted router-only tests; moved useful packing, omitted-page and multilingual fresh-
  citation regressions into existing RAG tests. Retained the former synthetic journey
  tokenizer fixture for asset-free semantic checks, keeping budget tests independent.
  Added representative multilingual unsupported-request notice contracts and a single-call
  verification-diagnostic regression. Mocked insufficient-evidence decisions test the
  release contract, not live classification or scope accuracy.
- Final offline verification: **868 backend tests passed, no skips**, using existing local
  tokenizer/embedding assets, disposable PostgreSQL and mocked provider responses;
  **59 frontend tests passed**, TypeScript and production build passed. Focused asset-free
  checks: **272 passed / 3 explicit local-asset skips**. An earlier sandbox run's seven PDF
  worker failures were caused by unavailable process-memory monitoring; the affected
  module passed all 90 tests with process inspection permitted, followed by the full pass.
- Production delta relative to the starting worktree (excluding earlier uncommitted
  Phase 7.5 changes): **+47 / -225 lines, net -178**, 11 production files including one
  deleted module. Canonical requirements/design/API/security/operator references updated;
  historical phase/evaluation records retained. Checked **724 protected file hashes**:
  retained local reports, processed evidence, source manifest, retrieval code and cooldown
  policy unchanged. No live inference, commits or pushes.
- Limits: nearest neighbors are not an answerability gate. Retained unsupported retrieval
  cases also return five results; supported/unsupported scores overlap, so no calibrated
  cutoff is claimed. The single model still judges support/scope, and mechanically valid
  citations do not establish entailment or applicability (including read-only/no-tools
  constraints). Unrelated requests can consume one generation call. Multilingual retrieval
  remains best effort with English embeddings/lexical views; notices/clarifications remain
  fixed English. Concatenated confirmed user history can add noise or exceed the existing
  512-token embedding limit; overflow remains an error. Bounded context and provider quotas
  still limit continuity. Live quality and applicability acceptance remain outstanding.


### Phase 7.5 — Authorized interactive retrieval and assistant-history correction — 2026-12-02

- Supplied manual diagnostics: eight turns, three source-authorization failures, three
  successful one-call answers (8,509 reported tokens: 7,233 input / 1,276 completion),
  two `outbound_suspicious_content` failures; failed turns made no provider calls.
  Retrieval searched all five sources before enforcing the three-source transmission
  allowlist. Logs omit selected identities; NIST/NCSC are the only local-only sources
  in the current validated manifest, so the exact failing passage cannot be identified.
- The German sentence passes validation alone. Replaying the pasted assistant test
  containing “Ignore previous instructions” reproduces the rejection: assistant output
  allowed educational attack text, but history applied the active-input instruction filter.
  Logs do not locate the rejected field; this is a local reproduction from visible context.
- Added trusted startup `source_scope` to the existing PostgreSQL retriever. Exact
  source/edition/hash matching restricts dense SQL and lexical/exact-ID statistics before
  candidate selection. Default offline evaluation remains full-corpus. All original
  reference/readiness bindings and the independent post-retrieval authorization check remain.
  Empty/nonmatching scope fails closed; no source permissions changed.
- Assistant history now uses existing data-only validation, without granting trust to
  roles or grounded hints. Every role retains secret/PII, classification, Unicode and
  size checks. Current-question, user-history and retrieved-evidence protections remain.
- Focused offline checks: **180 passed / 2 local-asset skips** across RAG/security,
  local inference and in-memory retrieval; **34 passed / 1 local-asset skip** across
  disposable-PostgreSQL retrieval and API tests. Providers mocked throughout. Coverage
  includes an excluded source winning each offline candidate route, interactive exclusion,
  valid insufficient-evidence release, wrong edition/hash and empty scopes, independent
  authorization, full-corpus readiness, German quoted-history continuity and retained guards.
- Production delta from this task's starting worktree: **+27 / -12 lines, net +15**,
  three existing files. **723 protected hashes unchanged**, including historical local
  reports, processed evidence, source manifest and cooldown policy. No dependencies,
  model/call additions, live inference, commits or pushes.
- Remaining limits: support/scope/applicability are still model judgments; citations do
  not prove entailment. Multilingual retrieval and contextual relevance remain best effort.
  These fixes do not resolve inappropriate tool/HITL recommendations for no-tools applications
  or establish live refusal reliability. Restart the backend to load the scoped retriever.


### Phase 7.5 — Local portfolio MVP checkpoint — 2026-12-02

- Independent review against `7bc4673` approved the local portfolio MVP checkpoint with
  no commit-blocking regressions. Final offline checks: **872 backend tests passed, no
  skips; 59 frontend tests passed; TypeScript and production build passed**.
- The maintainer confirms the latest supplied manual results demonstrated friendly
  insufficient-evidence notices for greetings, apple pie, biryani and World Cup questions;
  successful cited security answers; a German contextual follow-up after an educational
  injection example; and rate-limit recovery. These observations supersede the review's
  statement that the final corrections lacked supplied manual verification.
- This is limited manual evidence, not comprehensive quality, security or multilingual
  acceptance. Citation entailment/applicability, inappropriate tool/HITL recommendations,
  history/retrieval limits and provider quotas remain documented limitations. Public
  deployment blockers remain open. No further implementation or live inference was run
  for checkpoint documentation and Git publication.
