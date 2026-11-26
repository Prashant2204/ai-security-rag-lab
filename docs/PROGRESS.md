# Project Progress

## Current status

Phase 1.2 is complete and approved following successful independent re-review. Both medium findings are closed. Phase 1.3 has not started and awaits approval. The approved three-PDF corpus remains extracted; chunking, embeddings and LLM integration have not started. Public redistribution remains unapproved.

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

## Current milestone

Phase 1 — Document ingestion.

Status: Phase 1.2 complete and approved. Phase 1 remains in progress; Phase 1.3 is pending approval.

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

## Progress tracking

After each implementation task, record:

- Completed changes.
- Technical decisions.
- Test results.
- Limitations and unresolved issues.
- Next task.
