# Backlog

This is the single list of unresolved problems and future improvements. See the
[current checkpoint](docs/PROGRESS.md#current-checkpoint) and the
[approved Phase 13 roadmap](docs/PROGRESS.md#phase-13--final-local-development-roadmap).
Entries are not authorization to implement, run inference, transmit additional
sources or deploy publicly.
The current product is an evidence-bound AI security knowledge assistant, not a
security certification service or general chatbot.

Each entry states the evidence, remaining question and completion criterion. Current
controls and accepted trust limitations belong in [SECURITY](docs/SECURITY.md);
dated outcomes and reproducible methods belong in [EVALUATION](docs/EVALUATION.md).
Close items with evidence and a short progress entry instead of maintaining parallel
TODO lists in those documents. Preserve unsuccessful results when assessing a fix.

## B1 — Contextual applicability and semantic citation support

**Status: unresolved; highest local answer-quality priority.** The Phase 10.4
run repeated earlier scope and grounding failures. Some answers transferred
specialized workflows to a different application or bundled claims with unsupported
conditions and outcomes. The verifier checks citation identity and provenance.
Whether a passage supports the whole claim in context still requires manual review.
[Measured results](docs/EVALUATION.md#phase-104--live-results-and-phase-10-decision)
Phase 12.1 adds an offline scorer for adjudicated references and mock assessments.
Phase 12.2 v2 matched most claim labels but failed the live calibration gates on the
provisional author reference. Independent human adjudication remains outstanding.
[Phase 12.2 live results](docs/EVALUATION.md#phase-122--scoped-live-v2-calibration) ·
[Deferred Judge work](#b14--judge-calibration-and-advisor-integration)

Phase 12.5 manual acceptance found room for more comprehensive contextual
recommendations. Include coverage of relevant, supported controls in the same
claim-level review.
[Manual observations](docs/EVALUATION.md#manual-user-acceptance-and-phase-125-closeout)

Completion requires claim-level review on independent cases showing that advice
respects original user constraints, corrections and source conditions, including
no uploads, no tools, read-only operation and human approval. A real passage ID,
related topic or correct source title alone earns no semantic credit. Keep appropriate
partial answers and insufficient evidence distinct from irrelevant complete answers.
Avoid new architectural mechanisms without a separately demonstrated need.

## B2 — Complete, grounded suggested tests

**Status: unresolved.** Phase 10.4 omitted required tests or added unsupported
expected results, including audit-log behavior. Both prompts in the matched replay
confused HTML serialization with browser-rendered text. Earlier runs also expected
all writes to fail across boundaries with explicitly allowed operations.

Completion requires the requested number of tests, each with supported preconditions,
stimulus and observable pass/fail outcomes for the requested boundary. A positive
control must satisfy all applicable gates. Count fully supported tests
separately from named checks or unsupported extensions. Proposed tests must never be
presented as executed tests or evidence of deployed compliance.

## B3 — Useful clarification, uncertainty and compliance-proof answers

**Status: verification in place; live clarification and proof denial unresolved.**
Phase 10.4 guesses persisted even after a reset verified empty history. The
evidence-limited controls took their intended paths. The historical S5 case still
returned generic insufficiency and omitted a cited reason available in the evidence.

Completion requires useful fixed-code clarification when application facts/referents
are missing, valid reset behaviour and appropriate partial/insufficient responses
when source evidence is missing. Assess the exact S5 proof-denial case separately
for a supported explanation of why citations and a system prompt cannot prove all
AISVS requirements. Preserve fail-closed validation and the boundary around fixed
user-facing gap and clarification texts.

## B4 — Relevant-source coverage within the evidence budget

**Status: partially improved; specific misses remain.** Hybrid retrieval and reference
list demotion improved measured development/pilot results. Phase 7.6 extended
demotion to identified reference-only sections and recovered evidence displaced by
unrelated history. Fresh English coverage improved from 8/13 to 9/13 completely
packed cases, below the phase target. The frozen held-out MRR target remains unmet.
Some equivalent evidence is under-labelled. Direct evidence can still miss the
candidate pool or the final five. NIST conditions can span chunks, weak section
metadata can hide reference-only content, and rank-order packing can omit useful spans.
Reducing the rank-fusion offset improved existing benchmark scores but added no
complete packed cases on a fresh set. The production offset remains 60.
Phase 10.1's narrow BM25 ranking candidate also added zero complete cases on its
fresh holdout. The Phase 9 ranking policy was retained. [Phase 10.1 evaluation](docs/EVALUATION.md#phase-101--retrieval-quality-decision)

Completion requires a separately scoped comparison on fixed source-first development
cases, retained legitimate PR-bot controls, original provenance and measured token/
resource costs. Do not tune against inspected held-out cases and call them fresh blind
results, amend frozen labels after seeing results, or interpret cosine scores as an
answerability threshold. Distinguish the full five-source offline corpus from the
rights-scoped interactive search. No new transmission permissions follow
from this item; source rights and runtime authorization remain separate.

## B5 — Context and multilingual reliability

**Status: specific failures corrected; general behaviour best effort.** Bounded history,
corrections, retry snapshots, failed-input exclusion and reset are implemented. The
assistant-history attack-quotation rejection was corrected, and the maintainer reports
a successful German contextual follow-up. Earlier uncited translations are prevented
by the evidence-only output contract. These observations do not cover every language,
long conversation or referent.

Completion requires scoped evaluation of corrections, retained reference context after
failures, explicit restatements, reset and multilingual security transformations with
fresh citations. Preserve original user constraints and distinguish unconfirmed earlier
assumptions from current facts. Phase 7.6 makes standalone English questions the default
search text and uses at most one fitting confirmed user turn for dependent follow-ups.
Referent selection remains best effort. The product is English-first and retains the
pinned BGE model. Multilingual support is a lower-priority enhancement deferred to
production preparation. Query translation and alternative embeddings are candidates
for future evaluation. Cross-language retrieval and English-only fixed notices and
clarification questions remain limitations.

## B6 — Broader security and privacy evaluation

**Status: unresolved beyond narrow tested cases.** Phase 10.2 closed specific classification,
citation metadata and false-positive gaps in a 20-case offline matrix.
[Offline fixture results](docs/EVALUATION.md#phase-102--security-and-guardrails) ·
[Scoped live observations](docs/EVALUATION.md#phase-104--live-results-and-phase-10-decision)

Heuristic privacy and instruction checks can miss obfuscated credentials, contextual
private prose, unfamiliar classification labels and split or paraphrased leakage.
They can still reject legitimate security text.
One marker-absent abstention does not establish injection resistance. Mechanical
citation checks cannot establish factual truth or detect every conflicting claim.

Completion requires independently specified direct/indirect manipulation, conflicting
evidence, obfuscation, privacy and legitimate-request cases, with explicit failure-stage
and claim-level assessments. Preserve the exact reviewed-source exception bindings,
output checks, authorization and untrusted JSON boundaries. Do not widen source
exceptions automatically or retain rejected content merely to diagnose a past error.
Historical discarded replies cannot be reconstructed; record that evidentiary limit.

## B7 — Evaluation coverage and operational variability

**Status: broader validation deferred.** The Phase 10.4 matched replay covered one
turn. A paired suite-wide comparison and a RAG/non-RAG comparison remain open.
The older proposed 50-case evaluation and 95%/98% targets remain historical proposals.
Any broader run needs its own cases, acceptance definitions and approved
provider, source and quota scope. Use the existing deterministic and manual methods.

Assess token/latency variability, provider errors, context costs and shared-quota failure
behaviour if justified by a concrete need. Phase 11 retained early cooldown,
request-sizing reuse and process-local query vectors. The first cold-start outlier
remains unattributed, and repeated readiness and retrieval reads still check corpus
integrity at separate boundaries. Attribute any startup delay before proposing a
change. Require a paired integrity comparison before consolidating reads.

Compact request JSON and the 20B comparison both stopped at citation verification.
Redis and exact response caching remain experimental, and current evidence does
not justify semantic caching or routing. Keep the preserved outcomes as comparison
records. A future proposal needs an observed workload benefit and a quality and
security gate. External limits, competing usage and unreported quota buckets still
constrain the single 120B call. Cooldown expiry cannot guarantee provider admission.
[Phase 11 decisions and limits](docs/EVALUATION.md#phase-11-closeout)
The Phase 12.1 aggregate projection uses the existing content-free traces. The AI
Performance Analyst and dashboard follow judge calibration.
[Evaluation foundations](docs/EVALUATION.md#phase-121--offline-evaluation-foundations)

## B8 — Extraction fidelity, publication recovery and retained data

**Status: accepted local limitations and deferred maintenance.** Agentic image-only
sponsor page 56, CFF/repair warnings, garbled LLM sponsor text, flattened tables and
heuristic headings limit fidelity. Exact normalized-text coverage does not prove exact
PDF recovery. NIST row recognition improves conditions/ID association but does not
reconstruct arbitrary table geometry. macOS RSS sampling and audit hooks are not an
OS sandbox; hostile local writers and parent-directory races remain outside the boundary.

Define a reviewed retention/cleanup and backup policy before deleting old extraction,
chunk or database corpus versions. Retain active readers and rollback/reproducibility
requirements. Target any missing forced-parent-termination/recovery coverage precisely:
malformed, escaping, nonregular, FIFO and symlink pointer tests already exist, so generic
"add corrupt-pointer tests" is stale. Historical dependency warnings need current
confirmation before being treated as an active defect. Broader platform/install checks
must report the environment actually exercised.

## B9 — Public service and source-release prerequisites

**Status: future/public-only; does not block the approved local checkpoint.** Public
hosting remains unimplemented and unapproved. Define and review authentication/access,
abuse and cost controls, rate/resource limits, deployment/TLS/proxy configuration,
credential handling and operating visibility before exposing a service. Readiness is
not a provider/account/ZDR probe. Do not expose local dev servers through public binds
or tunnels and do not infer multi-user readiness from process-local controls.

[SOURCES](docs/SOURCES.md) owns current processing and publication permissions.
Private excerpt approval now covers both NCSC and NIST. PDFs, corpus and transcripts
are not approved for general publication.
The Agentic publisher's intended attribution remains unclarified, although the documented
screenshot-specific treatment was approved. Preserve that approved scope; do not silently
expand it, invent a corrected notice or assume a source license is project authorization.

## B10 — Agent Skills and Progressive Context Disclosure

**Status: offline RAG verification skill available.** The repository-scoped skill
links to the existing runbooks. The broader items below remain
exploratory until repetition or a product need justifies them.

- Convert stable, repeated development workflows into reusable task-specific skills,
  for example security reviews, RAG evaluation, technical debt reviews and release validation.
- Use progressive disclosure: load a skill's instructions and supporting resources only
  when the current task requires them, rather than loading every workflow into every prompt.
- Reuse existing scripts instead of repeatedly generating equivalent code. Keep one
  authoritative procedure and link to tested tools/resources rather than duplicating them.
- Explore specialized application-level security skills only when justified by product
  requirements; distinguish developer assistance from new runtime security enforcement.
- Combine MCP connectivity with procedural expertise from skills: connectivity supplies
  access, while skills explain a bounded, repeatable way to use that access.
- Treat skills like software through testing, activation evaluation, versioning and
  dependency management. Check both useful activation and inappropriate activation.
- Consider skill trust boundaries, permissions, sandboxing and supply-chain security,
  including untrusted instructions/resources and changes in connected tool capabilities.

A future proposal should identify a repeated task, reuse opportunity, activation boundary,
validation method and required permissions. Application code owns security enforcement.
[Phase 12.5 skill scope](docs/EVALUATION.md#phase-125--skills-trial-and-integration-verification)

## B11 — GraphRAG and Knowledge Graph Exploration

**Status: future exploration, not approved implementation.** Preserve the longer-term
vision of knowledge graph integration for relationships between security risks,
controls, frameworks and supporting evidence. The current local MVP retains its
existing hybrid retrieval and single-call evidence-bound pipeline.

A future assessment should identify relationship-based questions that existing retrieval
does not adequately answer, then compare graph-assisted retrieval with the retained
baseline using source-grounded cases. Assess extraction accuracy, provenance, source
permissions, update/versioning needs, complexity and resource/token costs. Graph edges
must not turn inferred relationships into verified source facts or compliance claims.
Any implementation, graph database, dependency or additional model call requires a
separately approved scope supported by demonstrated product value.

## B12 — Knowledge Corpus Expansion and Source Authorization

**Status: future work. Implementation and source transmission require separate,
explicit approval.** The NIST/NCSC portion was approved and implemented for eligible pinned excerpts
on 2026-12-02. See [SOURCES](docs/SOURCES.md) for that scope and
[B9](#b9--public-service-and-source-release-prerequisites) for public-release boundaries.

Gradually expand the corpus with authoritative resources from MITRE ATLAS, ENISA,
ETSI, BSI, Google SAIF and additional OWASP resources, plus the EU AI Act and
relevant GDPR guidance. Review licensing, external processing permissions, exact
source versions, provenance and document quality before integration.

After each significant expansion, evaluate retrieval coverage using
[B4](#b4--relevant-source-coverage-within-the-evidence-budget) and assess answer
quality against the existing evidence baseline. Graph-assisted use is tracked
separately in [B11](#b11--graphrag-and-knowledge-graph-exploration).

## B13 — Phase 13 development harness safeguards

**Status: verification evidence and security scanning implemented locally.**
Advisory remediation review and the final closeout remain open. Keep the existing
protected-main approval flow and **Offline quality checks**. Phase 12 delivered
the browser smoke, focused import check and first verification skill.
[Phase 12 verification](docs/EVALUATION.md#phase-125--skills-trial-and-integration-verification)

- **PR secret detection and dependency advisories.** Check existing repository-side
  capabilities first. Scan tracked PR changes for secrets, leave private artifacts
  outside the scan scope, and verify a synthetic canary is reported without printing
  its value. Start with advisory reports against the Python pins and npm lockfile.
  The synthetic canary and scan-failure controls passed. Review the model-stack
  advisories and `orjson` mitigations before any dependency or required-check
  change. [Phase 13.4 evidence and dispositions](docs/EVALUATION.md#phase-134--security-scanning-and-advisory-baseline)
- **Reusable PR verification evidence.** Record scope, acceptance evidence, the
  reviewed revision, exact checks and skips, and remaining findings in the existing
  review workflow. For consequential bugs, retain a regression that fails on the
  previous behavior and passes after the fix. The existing CI job generates summary
  evidence and the local replay command covers private inputs. Hosted verification
  awaits an approved CI run. [Phase 13.3 evidence](docs/EVALUATION.md#phase-133--continuous-verification-and-replay)

## B14 — Judge calibration and Advisor integration

**Status: deferred.** The Judge is retained for offline experimental evaluation.
The scoped v2 pilot missed H08's critical applicability grade and failed multiple
answer-level gates. Independent human adjudication remains outstanding.
[Phase 12.2 closeout](docs/EVALUATION.md#phase-122-closeout)

Before a future calibration run, independently adjudicate the frozen packets and
predeclare a focused comparison for applicability severity, suggested tests,
clarification and status. Preserve the failed run and freeze any approved reference
revision before new dispatches. A future Advisor integration decision requires
separate approval and evidence that adjudicated gates pass. Keep the current
single-call Advisor boundary. Phase 12.3 can use the content-free trace projection
while this work remains deferred.

## B15 — Performance Analyst live pilot

**Status: experimental follow-up deferred.** The deterministic Analyst remains
the default. Frozen-v1 added useful follow-up checks on three pairs, matched
the baseline on preferred first investigations and failed the
contextual-relevance gate. The small synthetic holdout and unadjudicated
author rubric limit the result. Live chat wiring requires a separate decision.
[Live results](docs/EVALUATION.md#frozen-v1-live-analyst-pilot)

- Compare evidence-based ranking rules with the model using a stronger
  deterministic baseline. Test whether post-response rejections and a measured
  local bottleneck receive priority over generic provider checks. In the reviewed
  capture, the Analyst did not identify the provider call as the largest measured
  latency contributor. Require the baseline to name the largest measured stage
  when the comparison supports it and state a clear, evidence-linked conclusion
  alongside the measurements.
- Improve security, token and resource summaries using relevant metrics already
  available in the selected validated snapshot. Keep measured, estimated and
  unavailable values distinct.
- Review the reference judgments independently. Freeze fresh cases with
  competing signals and incomplete telemetry, then score first investigation
  and follow-up usefulness separately. Preserve frozen-v1 and require separate
  approval for any new live run.
[Manual observations](docs/EVALUATION.md#manual-user-acceptance-and-phase-125-closeout)

The approved pilot bound the synthetic holdout, saved baseline, exact SDK
requests and budgets. It used the confirmed Groq Free and Global ZDR settings.
The ceilings were 12 attempts, one call per eligible turn, 4,000 reserved
tokens per call including at most 768 completion tokens, and 48,000 tokens each for
total reserved and provider-reported usage. Use at least 75 seconds between starts,
zero retries and zero spend. Stop on provider, validation, security or budget
failure.
[Frozen pilot evidence](docs/EVALUATION.md#phase-123--performance-analyst-pilot-preparation)

## B16 — LangSmith per-trace retention verification

**Status: deferred. Blocks future hosted LangSmith exports.** The completed
Phase 12.4 pilot verified Base retention on all 12 roots using the historical
readback. The supported v2 reads in the saved EU API contract lack the
per-root tier, TTL, and upgrade status needed to repeat that check.
[Migration and evidence](docs/EVALUATION.md#langsmith-api-migration)

To clear the blocker, identify a supported read-only method scoped to the
approved EU project. It must match every root ID to that project and verify
Base retention, a TTL of 1,209,600 seconds, and no retention upgrade.
Require offline regression coverage for missing or incorrect evidence and
separate approval for hosted validation. Keep the existing export gate in force
until those conditions are met.

## B17 — Phase 13 Live operations snapshot publication

**Status: implemented and verified locally in Phase 13.2.** The normal backend
launcher publishes Live operations automatically. The final Phase 13 closeout
will recheck it alongside the other harness changes.
[Runbook](docs/TECHNICAL_REFERENCE.md#analytics-dashboard) ·
[Verification](docs/EVALUATION.md#phase-132--automatic-live-operations-verification)

## B18 — Dependency advisory maintenance

**Status: residual risks accepted for the restricted local release on 2026-12-11.**
The maintainer approved the 17-finding review and retained the scanned pins.
Serving remains loopback-only under the trusted local operator, with the exact
hash-verified BGE bundle, no user-supplied model or checkpoint, and LangSmith
tracing disabled. Reassess applicability before changing any of those boundaries.
[Trust model](docs/SECURITY.md#trust-model) ·
[Phase 13.4 baseline](docs/EVALUATION.md#phase-134--security-scanning-and-advisory-baseline)

1. **First maintenance priority — remove transitive `orjson`.** There is no
   verified upstream `orjson` release with fixes for the four matched groups.
   Normal serving uses other JSON paths and suppresses LangSmith tracing.
   Evaluate LangSmith **0.16.11** or a compatible maintained successor that
   removes `orjson`. The 0.16.11 release replaces it with `meteorjson`, which
   has a security maintenance commitment through 2027-05-31. In a separately
   approved change, check a clean pinned install, confirm `orjson` is absent,
   and run the existing offline provider, trace suppression and isolated
   SDK checks. Review the long-term serializer before the fork's support ends.
   [LangSmith release](https://github.com/langchain-ai/langsmith-python/releases/tag/v0.16.11) ·
   [Fork support window](https://pypi.org/project/meteorjson/)
2. **Model-loader defense in depth.** The current Sentence Transformers loader
   relies on the mandatory model lock and on the operator protecting the files
   through startup. Version **5.6.0** warns about implicit local-code trust.
   **6.0.0** enforces the trust check. The upgrade needs compatible Transformers,
   Hub, Tokenizers and LangChain wrapper pins. Check CPU wheels and wrapper
   compatibility, rebuild and import vectors for the changed embedding
   fingerprint, and repeat the existing offline token, retrieval and resource
   gates before accepting a candidate. Keep exact-file verification in place.
   [5.6.0 warning](https://github.com/huggingface/sentence-transformers/releases/tag/v5.6.0#deprecation-loading-local-custom-code-without-trust_remote_code-3807) ·
   [6.0.0 enforcement](https://github.com/huggingface/sentence-transformers/commit/626eb60)
3. **Routine model-stack maintenance.** The other 12 findings involve checkpoint
   and PT2 loading, unused RNN and JIT paths, or Transformers conversion, training,
   export and model-specific paths outside the fixed BGE encoder. Confirm each
   advisory against a candidate and rerun the pin scan. Keep PT2 deserialization,
   GLM4 weight loading and X-CLIP conversion open until upstream fixed releases
   are confirmed. Lookup results with an affected upper bound alone do not
   establish a fix. Transformers **5.17.0** contains the custom-generation
   download fix. [PT2 record](https://osv.dev/vulnerability/PYSEC-2026-139) ·
   [GLM4 record](https://osv.dev/vulnerability/PYSEC-2025-218) ·
   [X-CLIP record](https://osv.dev/vulnerability/PYSEC-2025-217) ·
   [Custom-generation fix](https://github.com/huggingface/transformers/commit/cbc1651)
