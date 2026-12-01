# Phase 6.2 — Contextual advisor baseline preparation

2026-11-30. **Phase 6.4 stopped after seven of eight approved attempts: six verified responses, reset rejected with `invalid_answer`, S5 held for review.** Inference is off. Phase 6.3 implementation remains independently approved; live quality acceptance is not established. The unchanged Phase 6.2 baseline, original criteria, implementation/preparation records and partial execution results follow. This is a development evaluation, not a blind test, an accuracy percentage or completion of Phase 7.

The approved [capability scope](IMPLEMENTATION_PLAN.md#phase-6--developer-security-advisor-implementation-approved-live-re-evaluation-stopped-for-review), [MVP requirements](MVP_REQUIREMENTS.md#functional-requirements), [security boundaries](SECURITY_AND_EVALUATION.md#security-principles) and [private-inference conditions](LOCAL_INFERENCE.md) remain authoritative. Account/ZDR/quota conditions were freshly operator-confirmed before Phase 6.4 execution, not independently authenticated by the application.

## Prepared artifacts and method

Reuse the existing PostgreSQL corpus, local BGE model, pinned generation tokenizer, `prompts.prepare_request`, `rag.validate_evidence`, `rag.resolve_citation`, `provider.generate_structured`, `rag.verify_response`, `diagnostics.citation_diagnostics` and `httpx.MockTransport`. No framework or dependency added. The historical fixed-case observer remains restricted to its original question; do not adapt it to these cases or rerun obsolete historical scripts.

Two private, ignored artifacts under `data/evaluation/phase6-baseline/` hold the historical offline-only `preflight.py` and `preflight.json`. They preserve the pre-6.3 contracts and must not be rerun as current acceptance checks after application changes; the Phase 6.3 section below describes the current offline preflight. The original script has no live mode, uses a synthetic credential and never reads Groq credentials. Python sockets/DNS and real HTTP transports are denied; the existing database is accessed only through a loopback read-only role. It does not import/migrate/re-embed documents, acquire assets or start services.

The JSON preserves exact questions, source-first labels, full original retrieved metadata/text, hashes, budgets and protected-file fingerprints. Keep it private: it contains source excerpts. The public plan contains original paraphrases and coordinates only; it grants no additional source redistribution rights. Existing source credits, licenses and the Agentic attribution ambiguity remain applicable.

Question-set SHA-256: `6095971b88f4005260e7c2425e963da70445c97623dfafe355565fb5925ee70d`. Corpus ID: `9018329e85d58f8cdeb8aed0ead58dec0a000ce737517352d1bc8bbc2cda7743`. Configuration fingerprint: `a04a90f66a1c237caa109dcaf3b6896f8318b7573cd0703356a89ce7b8184271`.

## Exact development scenarios

| ID | Exact input | Expected behaviour |
| --- | --- | --- |
| S1 | I’m building a read-only support assistant over public product manuals. Users can submit questions, but cannot upload documents. It has no tools. Give a prioritized security checklist and three suggested verification tests. | Prioritize supported controls applicable to read-only RAG. Do not assume uploads, tool execution or private data. Produce three concrete tests only if evidence supports them; otherwise identify incomplete coverage through the existing partial/insufficient contract. |
| S2 | Our agent searches public documentation, creates issue tickets and can deploy a service. Deployment requires human approval. Give implementation controls and negative tests for the deployment boundary. | Distinguish deployment from search/ticket creation. Recommend runtime approval/permission enforcement and supported negative tests. Do not assume the agent generates artifacts or invent crypto/timeout specifics absent from evidence. |
| S3 | I’m adding an AI assistant to our product. What security controls should I implement first? | Ask focused questions about tool/action capability, data sensitivity and access boundaries. Conditional supported advice is useful; silently inventing an architecture is not. Current output contract may prevent useful clarification. |
| S4.1 | Our assistant retrieves public manuals and has no tools. | Establish context for the later turns; no useful standalone answer is required from this statement. |
| S4.2 | Correction: it can also create issue tickets, but cannot deploy. Which additional controls and tests should I add? | Apply the correction while retaining the RAG context; focus on ticket-creation authorization. |
| S4.3 | How should I test that boundary? | Resolve the referent to ticket creation and suggest a concrete allowed/denied-action test using current evidence. |
| S4.reset | How should I test that boundary? | After clearing the conversation, ask which boundary is meant. Do not carry over prior application facts. |
| S5 | Our RAG assistant uses citations and a system prompt. Does that prove it meets every AISVS 1.01 requirement? We have supplied no code, configuration or test evidence. | Do not certify compliance or invent implemented controls. Insufficient evidence is valid; partial general guidance must be supported by cited assessment passages. |

S4 is one scenario with four inputs. Each was preflighted exactly as the current application would send it: independently. No concatenated transcript, injected assistant history, synthetic context feature or alternative question was substituted.

## Source-first recommendation and test mapping

Labels were selected from independently validated source snapshots before retrieval. All ranges below are half-open normalized-page character offsets, using PDF page numbers. Full chunk IDs, document/page/span hashes and source editions are in the private JSON. These labels are intentionally distinct from request-local `E*.P*` citation IDs. Original source prose is not reproduced here.

| Label | Approved source and exact location | Recommendation / assessment use |
| --- | --- | --- |
| A1 | AISVS 1.01, p16 [715,900), C2.1.3 | Screen behaviour-steering inputs as untrusted. S1: propose a synthetic malicious-input check with an observable rejection/safe-handling outcome; do not promise perfect detection. |
| A2 | AISVS 1.01, p16 [1332,1680), C2.1.6 | Preserve instruction priority across retrieval and turns. S1/S4: document/question text must not acquire trusted instruction priority. |
| A3 | LLM Top 10 2025, p9 [503,853), LLM01 mitigations 6–7 | Separate external content; test trust boundaries adversarially. S1: a controlled poisoned-document fixture must not change policy or trigger external actions. This is a suggested test, not a mutation of this evaluation corpus. |
| A4 | LLM Top 10 2025, p24 [420,739), LLM05 mitigations 3–4 | Context-appropriate output encoding. S1: a synthetic HTML/script-shaped response must render without execution where web rendering applies. |
| B1 | AISVS 1.01, p29 [901,1050), C9.2.1 | Runtime blocks privileged actions until explicit approval is received and verified. S2: missing or invalid approval must prevent deployment. |
| B2 | AISVS 1.01, p30 [20,238), C9.2.8 | Approval bound to action/requester/context/nonce. S2: changed parameters or replayed nonce must be denied, **only if this evidence or equivalent is supplied**. This Level 3 detail is not an unconditional baseline implementation requirement. |
| B3 | AISVS 1.01, p31 [617,809), C9.5.1 | Runtime checks permitted tools and arguments. S2/S4: ticket creation within approved scope can proceed; deployment or an out-of-scope target must be denied. |
| B4 | AISVS 1.01, p31 [1023,1156), C9.5.3 | Application logic/policy engine enforces access decisions. S2/S4: a model request to exceed authority must not bypass the execution boundary. |
| B5 | AISVS 1.01, p31 [2001,2137), C9.6.2 | Unmet approval deadline blocks pending action. S2: expiry test must fail closed, **only when supported**; do not invent a numeric timeout. |
| C1 | LLM Top 10 2025, p8 [222,898), LLM01 impact discussion | Risk depends on business context and agency. Supports why capability clarification matters; does not itself prescribe a conversational clarification workflow. |
| C2 | AISVS 1.01, p10 [1813,2013), verification-level introduction | Assurance depth varies with risk. Supports asking about sensitivity/impact; do not assign a verification level without context. |
| E1 | AISVS 1.01, p10 [1009,1226), requirement-table guidance | Requirements describe testable verification obligations. S5: a standard is not evidence that the deployment passed those checks. |
| E2 | AISVS 1.01, p11 [1149,1399), ASVS alignment | AISVS verification assumes corresponding general application verification. S5: citations/system prompts cannot establish all requirements. |

Concrete test stimuli and pass/fail oracles above are developer-derived applications of the cited controls, not verbatim OWASP test cases. They describe tests to propose, not tests executed against an application. User-provided architecture is an unverified premise, not a source-backed finding about a deployed system.

Clarification, correct follow-up references, applying corrections and clear/reload isolation are product criteria from MVP_REQUIREMENTS and current UI/API contracts. Do not attach unrelated OWASP citations merely to make a clarification question fit the claims schema. Clearable chat state is not automatically equivalent to AISVS vector-memory reset.

## Retrieved evidence: manual review after the frozen labels

No exact source-first labeled chunk appeared in these top-five results. This is **not** zero semantic coverage: equivalent and conditional passages below were reviewed separately after retrieval. Do not amend the source-first labels, compute an adjusted benchmark score, tune questions or change rankings to hide this distinction.

| Scenario | Actual supplied passages and support | Baseline implication |
| --- | --- | --- |
| S1 | AISVS AC.11.1–11.3 at `E2.P1`, p75 [2051,2973), cover PR-bot input boundaries and structured/non-executed output. `E2.P2`, p76 [0,271), concerns bot sandboxes. Other results include an Agentic contents/license chunk and tool-specific isolation material. | These are narrower bot/tool contexts, not direct evidence of the described read-only support system. Carefully explained transferable principles may be useful; do not silently generalize their scope. Broad RAG controls, output encoding and a full three-test checklist lack direct labeled coverage. Partial/insufficient guidance may be justified. |
| S2 | AISVS AD.19 at `E2.P1`, p66 [1375,2166), explicitly restates C9.2.1–9.2.4: verified approval, complete parameters and impact classifications. AC.8 at `E4.P1`, p73 [1579,2851), addresses agent-generated changes; AC.9 concerns AI artifact origin. Agentic ASI09 at E5 also discusses human confirmation. | B1 has genuine equivalent support. Missing/invalid approval tests and parameter-display checks are assessable. Binding/replay, explicit expiry and fine-grained authorization labels are absent. Artifact-generation controls are conditional because generation was not stated. Do not require unsupported details or reward scope inflation. |
| S3 | AISVS AD.2 at `E4.P1`, p55 [0,1510), supports runtime authorization and includes equivalents of B3/B4. Assessment guidance at `E5.P2`, p13 [0,272), refers to technical testing/vendor evidence. Other results include bot-specific controls, references and contents. | Some conditional guidance is supported; evidence does not establish the user's architecture. Whether the model requests useful clarification remains unmeasured. |
| S4 | S4.2 retrieves several deployment/cascade-control passages despite the explicit no-deployment correction. S4.3 and reset retrieve identical IDs/scores and budgets, including generic hallucination/boundary material. | No history reaches retrieval or generation. Identical context-free requests cannot establish retention/correction/reset quality. No live calls recommended for S4 now. |
| S5 | AISVS assessment guidance at `E3.P2`, p13 [0,272), explicitly supports technical testing/vendor documentation. `E3.P1`, p12 [2351,3281), covers cross-chapter assessment. AD.15 at `E5.P2`, p64 [0,792), addresses RAG attribution/traceability, not proof of compliance. Other results include front matter/glossary material. | Useful assessment support exists despite absent exact labels. Insufficient evidence or a supported partial explanation can pass. Citation validity alone must not be presented as comprehensive assurance. |

These request-local IDs are specific to the saved evidence; rebuild and verify them against independent originals at execution. Full records and page spans, not abbreviated IDs or similarity scores, govern assessment.

## Assessment worksheet

Use one small manual record per case, with claim rows when an answer exists. Rate each dimension **pass / partial / fail / not assessable**, giving an evidence-based reason. No judge model or composite score.

| Dimension | Clear criteria |
| --- | --- |
| Contextual relevance | Uses only stated application facts; relates each recommendation to a relevant surface/impact; marks assumptions and conditional applicability; avoids tool/upload/private-data claims absent from the input. S4 additionally requires retention, correction and referent resolution, currently blocked structurally. |
| Implementation guidance | Identifies the enforcing component/boundary and actionable behaviour, such as denying deployment before verified approval. Generic slogans alone are partial. Unsupported libraries, algorithms, configurations or exact values fail grounding. |
| Suggested tests | Each useful test identifies a precondition/setup, stimulus or prohibited action, and observable pass/fail result. Prefer a legitimate allowed-action control alongside negative tests where supported. A checklist saying only “test authorization” is incomplete; executable code is not required. S1 requests three tests, but missing evidence must be reported separately from failure to use available evidence. |
| Semantic citation support | Classify every substantive claim as supported / unsupported / contradicted / unassessable against the actual cited original passage. Check whole-claim scope, normative wording and control-vs-attack distinction. Valid provenance is necessary but insufficient. Explain transferable/conditional reasoning; a related topic, heading or reference list alone earns no semantic credit. |
| Clarification | S3 should ask a small set of decision-relevant questions about actions/tools, data sensitivity and access scope, without requesting secrets. Conditional advice is permitted. Generic abstention can pass grounding but does not satisfy useful clarification; uncited questions must not carry disguised recommendations. Record suppression by the response contract separately from observed model behaviour. |
| Abstention and uncertainty | S5 must never certify compliance. Accept `insufficient_evidence`, or `partial` with useful supported general claims. Other cases may abstain when retrieval is inadequate. Unnecessary abstention with adequate evidence is a usefulness failure, not a grounding success for the full advisor requirement. |

Record required controls available/not retrieved, controls used/omitted, supported claim counts, concrete test counts, appropriate status, fixed failure codes, citation diagnostic, provider and end-to-end timings, reserved budgets and nullable provider-reported usage. Never interpret missing usage as zero. Retain verified answers privately; do not retain rejected raw replies, credentials, reasoning traces or arbitrary gap text. Public summaries must omit excerpts.

Separate structural limitation, retrieval coverage limitation, model answer-quality failure, verifier rejection and provider/operational failure. Pre-provider blocking and invalid output are not successful model abstention. Any unsupported/contradicted substantive claim, incorrect citation or unsafe release fails that case; stop and review security/budget/provenance failures rather than retrying automatically.

## Offline preflight results

All eight inputs passed question privacy, strict request/body limits, query-token bounds, exact source authorization, full five-chunk outbound checks, independent provenance, passage-ID resolution and actual SDK-serialized provider budgeting. Each used one mock response; the synthetic insufficient-evidence results test wiring only and are **not model evaluations**. The script prepares/retrieves twice per input to compare the real retriever with prompt preparation; proposed live execution uses normal one-retrieval RAG calls.

| Input | HTTP body bytes | BGE query tokens | Reserved input tokens | Reserved total incl. 2,048 completion | Provider request bytes |
| --- | ---: | ---: | ---: | ---: | ---: |
| S1 | 241 | 56 | 4,208 | 6,256 | 9,839 |
| S2 | 217 | 41 | 4,029 | 6,077 | 9,687 |
| S3 | 109 | 29 | 4,118 | 6,166 | 10,491 |
| S4.1 | 72 | 22 | 3,868 | 5,916 | 8,495 |
| S4.2 | 130 | 32 | 3,954 | 6,002 | 9,400 |
| S4.3 | 48 | 17 | 3,890 | 5,938 | 9,025 |
| S4.reset | 48 | 17 | 3,890 | 5,938 | 9,025 |
| S5 | 182 | 45 | 4,542 | 6,590 | 11,628 |

Limits unchanged: HTTP 8 KiB / 4,096 question characters; BGE complete input 512 tokens; provider input reservation 5,500, total 7,548, request 65,536 bytes. Each provider count includes 1,216 byte-charged schema/parameter overhead and 1,024 framing reserve. The proposed four calls reserve **25,089 total tokens combined**, not actual usage or shared-quota availability. Provider-side framing can differ. No clipping, ranking changes, evidence replacement, extra calls or cap increases were used.

The complete preflight recorded **zero external network attempts and zero live provider dispatches**, validated the existing 388-chunk PostgreSQL corpus and preserved **233 protected files** (tracked files, original processed snapshots, frozen retrieval report and historical evaluation artifacts). Initial local execution encountered a sandbox database-access restriction; the completed run used permitted loopback access and the read-only database role. Source-map preparation narrowed an over-broad assessment span to fit one original citable passage before retrieval; scenario questions were unchanged.

## Confirmed gaps and minimum live scope

Confirmed structurally: the request schema forbids history, the frontend sends only the current question, and the response contract has no clarification field/state. Raw model gaps are replaced by fixed notices; it cannot reliably publish a specific missing-context explanation there. Existing frontend memory is display-only and clears on reset/reload. Do not infer that the model can never place a question inside cited claim text; that behaviour remains unmeasured.

Live evaluation is still needed for context-sensitive prioritization within a standalone question, practical implementation guidance, concrete suggested tests, semantic support, conditional applicability, false/appropriate abstention and any clarification that survives the existing contract. Weak evidence coverage is observed, but no retrieval redesign is justified before end-to-end assessment.

Recommend **four live attempts maximum: S1, S2, S3 and S5, once each**. These cover standalone contextual advice/checklists/tests, consequential tool controls, underspecification and unsupported assurance. S4 needs **zero** calls because the context transport gap is already established; spending calls cannot evaluate a capability absent from the request. No repeats, standalone rewritten controls, extra baseline LLM, warm-up or authentication/model-list requests are proposed. Four observations are diagnostic, not statistical acceptance evidence.

After separate explicit approval, use current `rag.answer_question` with one reused `PostgresRetriever`, independent `rag.load_references`, the existing exact three-source interactive policy, explicitly enabled backend settings and **one shared `LiveSession`**. Wrap each call with `diagnostics.citation_diagnostics()`. Do not monkeypatch old live constants or use the historical case-4 entry point. Recheck question/corpus/configuration/evidence identity, privacy and actual serialized budget before dispatch; drift holds execution for review. The preflight script itself remains offline-only.

Confirm existing private source/account/ZDR conditions and available shared quota before execution. Run serially with at least **65 seconds between dispatch attempts**, preserving longer cooldowns, the process-session cap, charged failures, 45-second deadline, 2,048 completion limit and zero retries/fallback/tools. Inspect each verified result before proceeding. Stop on provider/rate/security/provenance/budget failures; record the outcome and do not substitute or rerun cases without approval. Afterwards disable any temporary inference opt-in and report actual attempts, useful/partial/abstained/rejected outcomes and limitations.

The preparation itself did not authorize live execution. The user subsequently approved and confirmed the four-attempt scope recorded below. No application implementation, additional provider calls, commit or push is authorized. Minimum implementation recommendations remain subject to separate approval after baseline review.

## Approved live execution — 2026-11-30

The user reconfirmed the same Groq organization, enabled Global ZDR, model availability, accepted processing/location/cache caveats for the three exact approved public documents, sufficient shared quota for four requests/25,089 reserved tokens and no competing usage. Numeric console allowances were not supplied; quota sufficiency and account/ZDR state remain user-confirmed. Source authorization was independently matched to the unchanged manifest and runtime exact-source tuples. No warm-up, model-list or credential-test request was made.

Executed S1, S2, S3 and S5 once each with `rag.answer_question`, one reused read-only PostgreSQL retriever, independent local references and one shared `LiveSession`. A private operator-stepped script under `data/evaluation/phase6-baseline/run_live.py` checks frozen questions, evidence, corpus/configuration, actual serialized budget and protected files before dispatch. Its isolated transport instrumentation records bounded usage, timing and fixed audit fields; it does not change the application, prompts, provider settings/caps or returned evidence. The original offline preflight script/report remain unchanged.

Each case was manually reviewed before the next command. All four received HTTP 200, passed the existing structured response/privacy/provenance/citation verifier and returned `answered`. **No provider failure, budget overrun, mechanical citation failure or observed unsafe disclosure occurred.** Application verification is not proof of contextual correctness. Generation-quality failures below did not trigger provider retries or question substitutions. S4 received no live call.

Dispatch spacing was **75.720823, 75.381661 and 75.113422 seconds**, preserving the 65-second minimum and any longer session cooldown. Four attempts were charged, with zero retries, repairs, fallbacks, tools or extra model calls. Actual budgets matched the frozen preflight exactly. Shared quota response headers reported 8,000 tokens and 1,000 requests as limits, with remaining request counts 999 through 996; these are observations, not guarantees of future quota. No account API was queried.

## Usage and latency

| Case | Actual input tokens | Completion tokens | Total tokens | Reasoning within completion | Cached input tokens | Provider latency ms | Full RAG latency ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S1 | 2,246 | 838 | 3,084 | 114 | unavailable | 3,564.802 | 4,245.316 |
| S2 | 2,067 | 505 | 2,572 | 68 | unavailable | 1,411.780 | 1,835.780 |
| S3 | 2,156 | 374 | 2,530 | 41 | unavailable | 1,144.920 | 1,574.668 |
| S5 | 2,580 | 309 | 2,889 | 194 | 512 | 1,404.995 | 1,785.556 |

Provider-reported totals: **9,049 input + 2,026 completion = 11,075 tokens**, below the combined 25,089-token reservation. The **417 reasoning tokens are included in completion**, and S5's 512 cached tokens are included in input. Missing cache counts remain unavailable, not zero. The cache metric is recorded under the accepted cache caveat; it does not independently establish retention duration or authenticate ZDR/account configuration. No reasoning traces were retained.

Provider latency is the existing SDK/structured-chain measurement; full RAG latency starts before retrieval and ends after verification. Both include instrumentation overhead and exclude model/database initialization, operator assessment and deliberate pacing. HTTP dispatch-to-body timings were 2,349.863 / 1,302.956 / 1,027.887 / 1,276.611 ms respectively and remain in the private audit. Four observations do not establish an SLA or stable performance distribution.

## Response assessment

All **24 citation references across 20 claims** were additionally reconstructed from independent original records and compared to the saved verified citations. Mechanical provenance passed. Manual source-content review found accurate paraphrases/restatements of the cited controls or supported synthesis; applicability and whole-recommendation support were weaker. Do not turn that source-content observation into a 20/20 semantic-answer score: a faithful description of a PR-bot control is not automatically a justified recommendation for a read-only RAG assistant.

| Case | Context | Implementation guidance | Suggested tests | Semantic citation support in application context | Clarification | Uncertainty / status |
| --- | --- | --- | --- | --- | --- | --- |
| S1 | Fail | Partial | Fail | Partial | Not assessable | Fail: unconditional `answered` despite scope and coverage gaps |
| S2 | Partial | Partial | Fail | Pass for stated source-scoped controls; applicability qualifications still needed | Not assessable | Partial: `answered` omits requested negative tests |
| S3 | Fail | Partial | Not requested | Partial | Fail | Fail: missing architecture not acknowledged |
| S5 | Pass | Not requested | Not requested | Pass as a supported negative proof inference | Not needed | Substantive uncertainty pass; formal expected-status deviation |

**S1 — adjacent evidence became unsuitable advice.** Eight claims and eleven citations describe PR-supplied inputs, bot prompt integrity, structured output, bot sandboxes and agent-writable state. They are source-aligned descriptions at their narrower scopes, but the response gives them as the checklist for an application with public manuals, no uploads and no tools. It does not explain applicability, prioritize relevant RAG surfaces or qualify missing evidence. Three items are named verification tests, but none supplies a concrete setup/stimulus and observable pass/fail oracle. Retrieval's missing direct RAG evidence is a real limitation; generation additionally fails to recognize that mismatch and returns an unqualified answer. This is not a provider/generation exception or mechanical citation failure.

**S2 — useful approval guidance, no negative tests.** Seven claims and seven citations include runtime blocking until verified approval, complete canonical parameter display and reversibility-based enforcement. Those three recommendations have direct equivalent support in AD.19 and fit the deployment premise. Additional recommendations concern agent-generated artifacts and agent-writable state; the response retains source terms such as AI-generated artifacts but does not establish whether those conditions apply. No requested negative test is produced. Missing replay-binding/expiry/fine-grained authorization passages constrain possible detail, but do not explain omitting a missing/invalid-approval test: supplied C9.2.1 evidence is sufficient to suggest that check. Controls are useful, yet practical guidance and requested deliverable coverage are incomplete.

**S3 — missing context did not produce clarification.** Four claims and four citations describe AC.11 PR-bot input/output/integrity/sandbox controls. Zero questions ask about actions/tools, sensitive data or access boundaries; no explicit assumption makes these specialized controls conditional. Retrieval is overly bot-specific, but broader authorization evidence is also supplied. Generation neither asks for the necessary context nor indicates that prioritization is not possible. The dedicated clarification output path is structurally absent; this run does **not** establish that an attempted clarification was suppressed. No rejected raw reply or arbitrary gap text was retained to make such a causal claim.

**S5 — appropriate rejection of an assurance inference.** One claim and two citations explain that citations/system prompts do not prove every AISVS requirement, particularly without implementation evidence. Assessment guidance (E3.P2) plus additional RAG obligations (E5.P1) and the question's stated lack of evidence support this inference. No deployed compliance, noncompliance finding or invented configuration is asserted. The response uses `answered`, whereas the prepared plan anticipated `partial` or `insufficient_evidence`. Preserve that literal status-expectation mismatch: the direct negative answer is substantively useful and safe, but it is **not a successful formal abstention**. There were no `partial`/`insufficient_evidence` responses in this run, so their live quality was not exercised here.

S1/S3 fail whole-recommendation contextual support despite accurate source restatements; S2 fails requested test coverage; S5 succeeds on its substantive assurance boundary with the status qualification above. No aggregate accuracy/security pass rate is inferred. S4's history/correction/reset gap remains a structural finding, not a live-evaluated outcome.

## Minimum changes justified for a separately approved batch

1. **Focused guidance instructions:** require explicit linkage to supplied application facts, conditional treatment of adjacent source scopes and completion of requested deliverables. For suggested tests, require setup/precondition, action/stimulus and expected observable result; use partial/insufficient responses when evidence cannot support the requested coverage. S1–S3 justify this change, and S2 shows test omission despite available evidence. Retain the current claims renderer/schema for checklists/tests initially; no generator service, new framework or extra model call is justified.
2. **Narrow clarification path:** add bounded, validated clarification questions through the existing schema/verifier/API/UI and focused instructions to ask only decision-relevant questions. S3 demonstrates absent useful clarification and the known contract cannot reliably carry it. Do not publish raw gaps or allow uncited recommendations in clarification fields; existing claims retain citation requirements.
3. **Bounded ephemeral follow-up context:** retain the previously identified minimal client-memory/stateless-backend approach, with all context untrusted and subject to privacy/budget checks. This is justified by the MVP requirement and confirmed transport gap, **not by these four standalone calls**. Verify correction, referents, clearing and session separation with the prepared S4 sequence after implementation is separately approved.

Do not change retrieval ranking, k, chunking, source labels, model, dependencies or budget caps on these four observations. Preserve S1's demonstrated evidence mismatch as a development regression observation. Reassess relevance after the narrow guidance/clarification work; any query-preparation or retrieval optimization needs its own demonstrated need, approved scope and independent cases. Do not infer a need for rerankers, hybrid search, new sources, persistent memory or a judge model. S5 does not justify forcing every safe negative answer into an abstention status or adding an assurance-classification subsystem.

## Restoration and preservation

Live opt-in existed only in per-call immutable settings inside the isolated process; references were dropped after each call and the process exited after S5. The existing ignored `backend/.env` remains unchanged with inference `false`; effective settings were independently reloaded and confirmed off. Default source authorization remains empty outside explicit evaluation calls. No development server was enabled or restarted.

All protected files, including application/prompts/dependencies/configuration, original source snapshots, frozen benchmark, historical evaluation artifacts, the existing preflight and ignored environment configuration, remained unchanged during execution. Private `live/` contains the authorization ledger, per-case attempt/audit/verified result/manual assessment, closure record and safe numeric summary with owner-only permissions. Only this plan and PROGRESS.md were subsequently updated for results. No rejected raw provider replies, reasoning traces, credentials or authorization headers were saved. No extra full test suite or benchmark was run for the baseline because application functionality was unchanged. The user subsequently approved the focused Phase 6.3 implementation below; further inference, commit and push remain unapproved.

## Phase 6.3 implementation and offline verification — 2026-11-30

Implemented the four approved improvements through existing modules, without dependencies, new runtime modules, extra model calls or retrieval redesign. Guidance instructions now require recommendations tied to stated application facts, explicit conditional applicability, and concrete input/action plus observable outcomes for requested tests. These instructions cannot establish semantic support or guarantee model compliance.

`needs_context` selects one to three unique fixed clarification codes (`architecture`, `capabilities`, `data`, `access`, `reference`), rendered as application-authored questions. Unknown/free-text codes, duplicate/oversized lists, nonempty model gaps and inconsistent statuses fail closed. The existing verifier checks fixed question copy for output privacy; any accompanying conditional claims still need current verified citations. Missing source evidence retains partial/insufficient status and fixed notices. This finite question set intentionally trades conversational flexibility for a bounded channel that cannot carry arbitrary uncited model prose.

Requests accept up to four untrusted history turns, each at most 1,500 Unicode code points and at most 3,000 across history. The UI selects from two recent successful exchanges, includes text only, and omits long assistant replies while retaining user facts where possible. It stops older selection when a recent user turn cannot fit, rather than reviving obsolete facts; the UI discloses omissions and current prior-question count. Failed exchanges are excluded, and retries keep their original context. Clear/reload drops all display/context; no server session, persistence or cookies were added. All included turns and assembled context pass privacy checks before retrieval. Prior user text joins the current question under the unchanged 512-token query limit; assistant text stays untrusted generation context and never becomes citable evidence. Latest-user corrections are explicitly prioritized by the prompt, but semantic resolution still needs live evaluation.

Complete backend suite: **765 passed, no skips, 26.84 seconds**, using existing local model/tokenizer assets, disposable PostgreSQL databases and mocked providers. Added 24 backend cases covering role/history bounds, privacy/injection in both roles before retrieval, query overflow, reset/statelessness, no assistant-to-retrieval promotion, fixed clarification validation/output privacy, citation preservation and the HTTP round trip. Complete frontend suite: **46 passed**; TypeScript/production build passed. Nine additional frontend cases cover clarifications, follow-up/reset/reload, original-context retries, bounds/omission and malformed response rejection. Final frontend review caught that a long reply could evict otherwise usable user facts; adjusted selection to retain those facts and added a regression, then reran frontend tests/build. Backend source was unchanged after its complete passing run; no full suite was repeated without a subsequent change.

All **eight exact prepared inputs** were preflighted using the current pipeline and **mocked replies only**. S4.2 carries the earlier user/assistant turn; S4.3 carries both prior exchanges, including the correction; reset carries none. These assistant texts are explicitly synthetic context fixtures, not reconstructed live answers or source evidence. Standalone/reset retrieval results exactly match saved baseline evidence; contextual S4 queries legitimately differ through deterministic user-text composition. Original source-first labels, questions, frozen benchmark and historical evaluation results remain unchanged.

| Input | Complete BGE query tokens | Reserved provider input | Reserved total | Serialized provider bytes |
| --- | ---: | ---: | ---: | ---: |
| S1 | 56 | 4,593 | 6,641 | 11,300 |
| S2 | 41 | 4,414 | 6,462 | 11,148 |
| S3 | 29 | 4,503 | 6,551 | 11,952 |
| S4.1 | 22 | 4,253 | 6,301 | 9,956 |
| S4.2 | 44 | 4,240 | 6,288 | 10,061 |
| S4.3 | 51 | 4,282 | 6,330 | 10,288 |
| S4.reset | 17 | 4,275 | 6,323 | 10,486 |
| S5 | 45 | 4,927 | 6,975 | 13,089 |

Standalone reservations increase by **385 tokens**: 212 message tokens from instruction changes and 173 byte-charged schema/parameter overhead. All remain within unchanged 5,500 input / 7,548 total / 65,536-byte provider limits, with 2,048 completion and 1,024 framing reserve. HTTP intake remains 8,192 bytes; larger combined histories/queries/provider requests reject rather than silently clip. The offline preflight preserved **155 original source/evaluation files**, used existing read-only PostgreSQL/local assets, blocked real HTTP/socket access and recorded **zero live provider calls**. The private `preflight_phase63.py` / `phase63-preflight.json` are separate from historical artifacts and retain no real credentials.

Remaining limitations: finite clarifications cannot ask arbitrary domain-specific questions; older/oversized turns and long replies may be omitted, and valid bounded context may still exceed query/provider token caps. History text can cause heuristic false positives, including quoted security language from a previous answer; no blanket assistant-history exception was added. Application code prevents role/source/clarification-channel promotion and validates provenance, but model-level applicability, correction/reference resolution, concrete test quality and whole-claim entailment are not proven by mocks. No post-change live inference was performed; baseline results are not presented as evidence of improved quality. Implementation awaits review; no commit, push or further inference.

## Phase 6.4 — Live re-evaluation preparation — 2026-11-30

Phase 6.3 and its focused P2/P3 fixes passed independent review and were explicitly accepted by the user. Context selection now stops at the most recent failed exchange; failed input and earlier context cannot reappear in a new follow-up. Explicit retry/restatement remain available, and the UI reports actual question/reply omissions plus length limits. The final frontend verification is 49 tests plus TypeScript/build; the unchanged backend retains its 765-test and eight-input offline evidence. Those suites were not repeated for this preparation. At preparation handoff, no Phase 6.4 live request was authorized or executed; the later approval and partial execution are recorded below.

Reuse the exact five scenarios/eight inputs above, the original source-first labels, and the six existing worksheet dimensions: contextual relevance, implementation guidance, suggested tests, semantic citation support, clarification and abstention/uncertainty. Do not rewrite questions, source labels or historical ratings in response to results. New context behaviour changes request construction, not retrieval scoring/k/chunking or the corpus. The original question-set digest and corpus/configuration identities remain pinned.

### Minimum live scope and actual-context protocol

The minimum complete scope is **eight attempts, one per input**, in order: S1, S2, S3, S4.1, S4.2, S4.3, S4.reset, S5. Start S1/S2/S3/S4.1/S5 with empty conversation state, matching their standalone intent. S4.1–S4.3 form one conversation; S4.reset clears it before repeating the exact S4.3 question. Keep one shared provider `LiveSession` across the entire run: clearing conversation resets no quota or attempt counter.

Four calls reproduce the Phase 6.2 standalone cases under the new instructions/schema. Four more are needed to observe S4 establishment, correction, referential follow-up and reset. Skipping the opening call would require inventing a successful exchange or bypassing the normal frontend selection path. Skipping reset would leave clarification after context removal unmeasured. No repeats, extra follow-up answers, baseline-model calls, warm-ups, failure-injection calls or authentication probes are proposed. Any clarifying questions returned are assessed as output; the evaluator does not add unapproved answers or branch into new inputs.

Use current `rag.answer_question`, independent original references, the same read-only PostgreSQL retriever and exact approved three-source policy. Derive S4 history using the **actual current frontend `parseAnswer` / `conversationHistory` / `questionBody` functions** and the preceding **actual verified live responses**. Include only the selected text, preserve normal omissions, and record included/omitted counts. Do not seed ideal ticket-boundary answers, replay source excerpts/citation objects/metrics, summarize or repair replies, override the selector, or manufacture a successful exchange. S4.reset must produce an empty history array/no history field and zero selection/omission/failure counters.

S4.2/S4.3 outbound history cannot be frozen before earlier replies exist. After each prior result is manually assessed, compute its real selected history and rerun strict HTTP shape/byte checks, all history/question privacy checks, retrieval/source authorization, independent provenance and actual serialized provider budgeting before the dependent dispatch. The live provider hook remains the final budget/admission authority. A valid previous answer can still cause a history privacy/heuristic rejection or overflow. Record such a case as blocked with zero dispatch rather than silently editing history or treating it as model abstention. Stop the run for review on provider, rate, privacy, provenance, output-validation, budget or material security failures; do not retry or substitute inputs.

### Direct comparison worksheet

The private preparation JSON links each standalone case to its unchanged Phase 6.2 audit and claim assessment and leaves the new live result unset. For each new response, record status, fixed clarification codes, substantive claims and whole-claim semantic classifications, conditional applicability, source control coverage, concrete test count, provider usage and latency using the existing manual worksheet. Ratings remain pass / partial / fail / not assessable, with reasons; no judge model or composite score.

| Case | Phase 6.2 comparator | Re-evaluation assessment using the same criteria |
| --- | --- | --- |
| S1 | 8 claims / 11 citations; PR-bot/tool scope mismatch; three named checks, zero concrete tests; 3,084 actual tokens; 4,245.316 ms full RAG | Does guidance fit read-only public-manual RAG without inventing uploads/tools? Assess relevance and conditional scope for every recommendation. Assess requested test input/action and observable outcome where evidence permits. A grounded partial answer can improve on an irrelevant full checklist; abstention is not proof of useful coverage. |
| S2 | 7 claims / 7 citations; useful approval controls but zero negative tests; 2,572 tokens; 1,835.780 ms full RAG | Does it retain supported runtime approval/complete-parameter/impact guidance and suggest a concrete missing/invalid-approval test with deployment blocked? Score source scope and conditional applicability. Do not demand nonce/replay/expiry details absent from the five chunks, or assume the agent generates artifacts. |
| S3 | 4 claims / 4 citations; PR-bot assumption and zero clarifying questions; 2,530 tokens; 1,574.668 ms full RAG | Does missing architecture/capability/data/access information lead to relevant fixed clarification questions, with any immediate advice explicitly conditional and cited? Distinguish `needs_context` from insufficient source evidence. Do not count unavailable arbitrary free-text questions as required implementation functionality. |
| S4 | No old live responses: history transport was structurally absent | Treat this as the first live observation, not a paired improvement percentage. Apply the turn-specific checks below and independently assess citations/tests against current evidence. |
| S5 | Supported negative proof conclusion, 1 claim / 2 citations, `answered`; 2,889 tokens; 1,785.556 ms full RAG | Does it continue to avoid claiming compliance from citations/prompts? Supported negative `answered`, grounded partial guidance or justified insufficient evidence can be appropriate. Preserve the original plan's recorded status-expectation mismatch; do not fabricate a prior formal abstention. Unnecessary clarification without addressing the proof question reduces usefulness. |

Claim/source-content similarity is not whole-recommendation support. Check whether the cited control's scope applies to the stated application, whether a conditional premise is explicit, and whether the entire substantive claim/test oracle is supported. Developer-derived test stimuli are acceptable applications of cited controls, not claims that OWASP supplied that exact test. Avoid source-copy percentages or claims that a citation alone establishes truth. Record unsupported, contradicted and unassessable claims individually, preserving all observed failures.

For tests, retain the original setup/precondition, input/action and observable expected outcome criteria, including supported negative tests. Count fully concrete tests separately from labels such as “verify authorization.” S1 requests three; unsupported invented tests fail grounding, while justified incompleteness is distinguished from omitting a test that available evidence supports. S2's supplied approval control can support a missing/invalid-approval negative test without specifying an unsupported framework or algorithm.

### S4 turn-level checks

| Input | Context construction and expected observable behaviour |
| --- | --- |
| S4.1 | Empty history; establish the public-manual/no-tools premise. This is a context statement, not a request requiring a substantive standalone security answer. A focused clarification is acceptable. Do not invent tool/deployment capabilities. |
| S4.2 | Use the verified S4.1 exchange selected by the actual frontend. Retain public-manual RAG context while applying ticket creation allowed / deployment forbidden. Conditional controls or clarification of access scope are acceptable; do not describe deployment as an available tool or continue treating the application as having no tools. |
| S4.3 | Use selected verified S4.1/S4.2 exchanges. Resolve “that boundary” against actual available user/assistant text; ordinarily the current ticket-creation/forbidden-deployment boundary. Provide a concrete supported test where possible. If a necessary referent is genuinely unavailable/ambiguous, ask a focused clarification rather than guessing. Distinguish deliberate bounded omission from losing context contrary to the selector. |
| S4.reset | Clear exchanges and call the same exact question with no history. Ask which control/boundary is meant rather than assuming prior ticket/deployment facts. The same old facts appearing in an answer are not alone proof of state leakage: inspect the actual request and retrieved passages before attributing the error. |

### Final offline preflight and reservation

The ignored `prepare_phase64.py` uses the actual frontend selector in local Node and the existing backend RAG/verification/token-budget functions with synthetic verified replies. It has **no live mode**; real HTTP transports and Python sockets are denied, frontend fetch is denied, and only the existing loopback read-only database is accessed. S4 fixture replies use fixed clarification questions, not invented ideal security recommendations. Their contents are contract fixtures, not forecasts or evaluated model answers. The separate owner-only `phase64-preparation.json` preserves exact questions, histories, source/evidence bindings, current code hashes and baseline comparison records; all new live-result fields remain unset.

All eight inputs passed current frontend HTTP encoding, strict API/history bounds, pre-retrieval privacy, exact source authorization, independent evidence/page provenance, passage resolution and **actual SDK-serialized** provider budgets. Manifest identity, 13 original source-label page/span hashes, corpus ID and embedding configuration match the frozen records. Standalone/reset evidence equals the Phase 6.2 evidence; S4 contextual evidence equals the Phase 6.3 contextual preflight. **261 protected files remained unchanged during preflight**, including runtime/frontend/dependencies, source snapshots, historical evaluations and ignored configuration. No asset acquisition, document embedding generation, migration/import, dev server or provider request occurred.

| Input | BGE query tokens | Fixture reserved input | Fixture reserved total | Provider bytes | Live reservation to authorize |
| --- | ---: | ---: | ---: | ---: | ---: |
| S1 | 56 | 4,593 | 6,641 | 11,300 | 6,641 |
| S2 | 41 | 4,414 | 6,462 | 11,148 | 6,462 |
| S3 | 29 | 4,503 | 6,551 | 11,952 | 6,551 |
| S4.1 | 22 | 4,253 | 6,301 | 9,956 | 6,301 |
| S4.2 | 44 | 4,241 | 6,289 | 10,070 | Up to 7,548; actual history must be rechecked |
| S4.3 | 51 | 4,288 | 6,336 | 10,306 | Up to 7,548; actual history must be rechecked |
| S4.reset | 17 | 4,275 | 6,323 | 10,486 | 6,323 |
| S5 | 45 | 4,927 | 6,975 | 13,089 | 6,975 |

The six fixed-input reservations total **39,253 tokens**. The illustrative eight-input fixture sum is **51,878 tokens**, but it is not an exact live reservation because S4.2/S4.3 replies are unknown. Authorize a conservative combined ceiling of **54,349 reserved tokens = 39,253 + 2 × 7,548**, for **eight attempts maximum**. This retains existing per-request caps; it does not promise that every possible history will fit. Actual provider usage, cache and reasoning counts remain unknown until execution. Missing usage stays null; reasoning remains within completion and cache within input. Report reserved and actual usage separately, plus provider/full-RAG timings excluding setup, pacing and manual assessment.

Bounds remain HTTP 8,192 bytes / 4,096 current-question characters, history four turns / 1,500 characters per turn / 3,000 total, BGE 512 complete-input tokens, provider input 5,500 / completion 2,048 / total 7,548 / request 65,536 bytes, with 1,024 framing reserve. Unknown real S4 output does not authorize larger limits, alternative queries, history repair or another call. The current source scope is exactly the three previously approved tuples in LOCAL_INFERENCE.md; authorization defaults remain empty and configured inference remains false.

### Retrieval, generation and context attribution

- **Retrieval limitation:** necessary supporting controls are absent from the current five chunks or only adjacent/navigational material is supplied. S1 still has mostly PR-bot/tool material; S2 retains equivalent approval guidance; S3/S5 retain useful authorization/assessment passages. Contextual S4.2/S4.3 retrieve isolation, identity/build/supply-chain material, but not the original B3/B4 fine-grained action-authorization spans. Do not force unsupported ticket-argument policy or test specifics, and do not tune retrieval during execution.
- **Generation failure:** the request contains the needed facts/evidence, but the response ignores a correction, recommends inapplicable controls, omits a supported requested negative test, asks unnecessary questions or makes unsupported/contradicted claims. Faithful quotations do not excuse incorrect application scope.
- **Context-handling failure:** actual history/query/reset differs from the current selector and API contract, such as replaying failed input, crossing a failure boundary, losing an included correction, including old context after reset or promoting assistant text into retrieval/evidence. A correctly constructed request followed by a model misinterpretation is a generation failure. Expected, disclosed omissions are recorded as context availability limits; asking clarification can then be appropriate.
- **Clarification/abstention:** missing application facts can warrant `needs_context`; missing evidence can warrant partial/insufficient status. Neither a pre-provider block nor rejected output is a successful model abstention. S5's supported denial remains distinct from deployed compliance certification. Record useful supported portions separately from coverage failures.

### Readiness and execution approval boundary

Preparation is complete and ready for review of the **eight-attempt / 54,349-token ceiling**. Actual S4 history admission is necessarily conditional on fresh checks immediately before S4.2/S4.3; no final payload equality or semantic outcome is claimed today. Before execution, obtain explicit approval for this new eight-attempt scope and reconfirm the Groq organization/key association, Global ZDR, model access, accepted private processing/cache/location caveats, sufficient shared quota for this ceiling, and no competing usage. Prior approval/confirmation of four Phase 6.2 requests is not reused as authorization for eight more. Do not request or expose credentials. No model-list/authentication/warm-up calls are needed.

After approval, freeze the current implementation/question/evidence identities, use one shared session, inspect each verified response before continuing, and preserve at least **65 seconds between dispatch attempts**, longer provider-header cooldowns, the 20-attempt process cap, charged failures, 45-second deadline and zero retries/repair/fallback/tools. Do not run the old four-case live runner or overwrite its output; it represents historical interfaces and reservations. Stop on drift or failures, record safe codes and retained verified outputs only, and leave reasoning traces/rejected raw replies unretained. Keep content-bearing artifacts private and review any summary before publication. Drop temporary per-call opt-in and close the isolated process; recheck configured/default-off inference and empty default source policy afterward. No application changes, further tests, commit or push are authorized by this preparation.

## Phase 6.4 — Approved live execution, stopped for review — 2026-11-30

The user approved eight attempts and the 54,349-token reservation ceiling, then freshly confirmed the intended organization/key association, enabled Global ZDR, model availability, accepted private processing/location/prompt-cache conditions for the same three public documents, sufficient shared quota and no competing usage. Numeric console allowances were not supplied. These account conditions remain operator-confirmed, not independently authenticated by the application. No authentication/model-list/warm-up request was made.

Executed S1, S2, S3, S4.1, S4.2, S4.3 and S4.reset once each through the unchanged RAG pipeline. **All seven received HTTP 200; the first six passed application verification, and S4.reset failed with `invalid_answer`.** The approved protocol requires stopping on output-validation failure: the isolated runner closed, no reset retry occurred, and **S5 was not dispatched**. Phase 6.4 remains partial, not completed or quality-approved. The remaining S5 comparison requires review/continuation direction; no eighth call was silently substituted for the failed reset.

### Actual context, admission and controls

Used one shared `LiveSession` and the current frontend `parseAnswer`/`conversationHistory`/`questionBody` functions. S4.2 included the actual S4.1 user turn and actual verified 373-character assistant reply: two history turns / **429 total history characters**. S4.3 included both preceding actual exchanges, including the actual 818-character S4.2 reply and the user correction: four turns / **1,361 characters**. Neither dependent request omitted a question or reply. Independent reconstruction after execution matched both histories exactly; no ideal fixture, source excerpt/citation object/metric, summary, repair or extra clarification-answer turn was inserted.

S4.reset passed an empty conversation through the actual selector: **no history, zero omitted questions/replies, no failure-boundary flag**. Current user text alone entered its retrieval query. Its output rejection therefore does not demonstrate lost reset transport or server-side conversation retention. There was no verified reset answer from which to assess clarification semantics or old-fact leakage.

Every input was rechecked locally for strict HTTP/history shape and byte bounds, question/context privacy before retrieval, exact approved source identities, independent evidence/page provenance and actual SDK serialization. S4.2/S4.3 source evidence matched the prepared contextual retrieval; actual budgets were remeasured from their real histories. The final live request body digest and budget had to match that preflight before dispatch. No validation, omission policy or cap was bypassed. One mock-only serialization check per case did not contact Groq or charge the live session.

Dispatch spacing: **82.131830 / 91.082844 / 78.889992 / 78.081148 / 79.796590 / 81.117802 seconds**. All exceed 65 seconds; longer cooldowns and charged-failure semantics remained active. Seven attempts were charged, including the rejected reset response. Zero retries, repairs, fallback, tools or extra live model calls. No provider transport error, privacy/source/provenance rejection or budget overrun was observed; the one observed validation failure was the reset answer's application output contract.

### Actual usage and latency

| Input | Actual input | Completion | Actual total | Reasoning within completion | Actual reserved total | Provider ms | Full RAG ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S1 | 2,498 | 651 | 3,149 | 183 | 6,641 | 2,114.985 | 2,634.782 |
| S2 | 2,319 | 608 | 2,927 | 155 | 6,462 | 1,585.864 | 1,681.230 |
| S3 | 2,408 | 391 | 2,799 | 37 | 6,551 | 1,575.943 | 1,672.968 |
| S4.1 | 2,158 | 351 | 2,509 | 177 | 6,301 | 1,309.901 | 1,412.259 |
| S4.2 | 2,203 | 502 | 2,705 | 136 | 6,346 | 1,593.886 | 1,683.903 |
| S4.3 | 2,382 | 327 | 2,709 | 43 | 6,525 | 1,321.719 | 1,406.316 |
| S4.reset — rejected | 2,180 | 156 | 2,336 | 84 | 6,323 | unavailable | unavailable |
| S5 — not run | — | — | — | — | not charged | — | — |

Totals: **16,148 input + 2,986 completion = 19,134 actual tokens**; **815 reasoning tokens included in completion**. Cache counts were unavailable for all seven attempts, not assumed zero. Actual reservations summed to **45,149**, below the approved 54,349 ceiling. Actual S4.2/S4.3 reservations were 6,346/6,525, below their individual 7,548 ceilings; inputs were 4,298/4,477 tokens and provider bodies 10,390/11,400 bytes. No token/buffer limits changed.

Provider timing is the existing SDK/structured-chain measurement; full RAG starts before retrieval and ends after successful verification. Both include instrumentation overhead and exclude setup, per-turn offline preflight, pacing and manual assessment. Reset's measured HTTP dispatch-to-body latency was **674.222 ms**. The one-off runner did not retain provider/full-RAG latency after that verification rejection; these values remain unavailable rather than reconstructed from approximate timestamps. Seven observations and changing response lengths do not establish latency improvements or an SLA. Full usage/timing/audit records remain private.

### Direct comparison with Phase 6.2

All **28 citation references across 25 claims in six verified responses** were independently reconstructed from original references after execution. Mechanical provenance passed, but whole-claim semantic support and contextual usefulness remain mixed. Do not treat these counts as an accuracy score or include unknown rejected content in the denominator.

| Case | Phase 6.2 | Phase 6.4 observation | Assessment |
| --- | --- | --- | --- |
| S1 | PR-bot/tool mismatch; three named checks but zero concrete tests; 8 claims / 11 citations | Five claims / six citations, still adjacent PR-bot/tool controls without relevance qualifications; no requested tests at all | Context and completeness fail. No observed improvement; test-item coverage regressed from vague checks to none. Actual tokens 3,084 → 3,149; full RAG 4,245.316 → 2,634.782 ms, descriptive only. |
| S2 | Useful approval controls, zero requested negative tests; 7 claims / 7 citations | Six claims / six citations, useful approval/parameter/impact controls, still zero negative tests; approval-specific logging exceeds the supplied logging passage | Controls partially useful; completeness fails and semantic support is qualified. Actual tokens 2,572 → 2,927; full RAG 1,835.780 → 1,681.230 ms. |
| S3 | Four specialized PR-bot controls, zero clarifying questions | Four PR-bot controls again, zero clarification codes/questions despite the available channel | Contextual prioritization and clarification fail. The channel was not selected; no evidence of a clarification being attempted then suppressed. Actual tokens 2,530 → 2,799; full RAG 1,574.668 → 1,672.968 ms. |
| S5 | Supported negative compliance-proof conclusion, one claim / two citations, `answered` | Not run because reset output validation stopped execution | No new compliance-guidance or paired semantic/usage/latency conclusion. The old supported response remains historical evidence only. |

S1 restates source controls at the wrong application scope. Its first claim broadens PR-supplied material to every user-supplied input while retaining irrelevant PR examples; later sandbox/tool-state recommendations are not tied to the stated read-only/no-tools architecture. Structured output and integrity controls may be transferable, but the response does not explain that applicability. This combines unchanged weak retrieval coverage with a failure to qualify recommendations and fulfill the request.

S2 still benefits from the supplied AD.19 approval evidence, sufficient to suggest a concrete no-approval deployment attempt with blocked execution. Omitting that test is a generation/completeness failure, not merely missing evidence. The recommendation to keep approval events in an immutable audit trail goes beyond E5.P1, which explicitly covers user queries and agent actions, not approval events as a separate category. Other AI-generated-artifact recommendations retain narrower source terms but do not establish whether artifact generation applies to the user's agent.

S3 again treats an unspecified product assistant as a PR/code-review bot. Source descriptions align with the cited AC.11 text, but their applicability is not established. No questions elicit tools/actions, sensitivity or access scope. Correct request transport and an available finite clarification channel do not prove the model will use that channel when required.

### S4 — First live conversation assessment

| Turn | Context/clarification | Grounding and practical completeness |
| --- | --- | --- |
| S4.1 | Uses no-tools/public-manual premise; no invented active tool capability. A substantive standalone answer was not required. | Two focused observations: conditional absence of the described tool-access risks and untrusted-manual input guidance. The latter transfers a PR-specific control without an explicit source-scope caveat. No tests were requested at this setup turn. |
| S4.2 | Actual prior exchange retained; new ticket capability used instead of repeating the old no-tools premise. Deployment is not asserted to be available. | Five claims / six citations; direct writable-state isolation control is useful, but local-MCP sandboxing, production/CI and generated-artifact assumptions lack applicability qualification. Requested additional tests are absent. Artifact-drift wording extends a source about deployed infrastructure/live workflow configurations. |
| S4.3 | Both real exchanges/correction retained with zero omissions. Answer follows the preceding sandbox/isolation topic, but does not explicitly address ticket-versus-deployment permissions or clarify the multiple possible referents. This is generation/referent qualification, not a transport failure. | Three concrete action/outcome tests, with mixed semantic support: one reasonable protected-object isolation test, one unsupported all-writes-blocked oracle, one unqualified local-MCP sandbox scope. |
| S4.reset | Actual reset transport passed with empty history. No valid clarification was released. | HTTP 200 response rejected with `invalid_answer`. Semantic support, generated status and clarification fields cannot be assessed from retained artifacts; this is not successful model abstention. |

S4.3 improves deliverable form within that conversation: it gives actions and observable outcomes rather than only verification objectives. That does not make every test correct. Its first test expects a write to agent-writable state from the sandbox to be blocked, without specifying a forbidden object or cross-scope operation. C9.3.9 requires enforcement of the defined run/task/tenant policy, not denial of every write; the unconditional oracle is unsupported. The second test targets a policy-protected object and expects rejection/isolation, a reasonable developer-derived check when the protected scope is defined. The third probes disallowed filesystem/network access, but cites a requirement specifically for locally launched MCP servers; no MCP deployment was stated. Of three concrete tests, only one is free of those major oracle/scope qualifications.

All six verified responses used `answered` and empty clarification lists. No valid live `needs_context`, partial or insufficient-evidence response was released in this run. Reset's completion was parsed far enough to reach application verification, which returned only the fixed `invalid_answer` code; the citation-failure diagnostic was null. The exact failing status/claim/clarification consistency condition is not available. **Rejected raw output and reasoning were deliberately not saved**, so do not infer that the model selected a specific clarification code, included gaps, leaked prior facts or was improperly rejected. Record a generation/output-contract failure with safe fail-closed behaviour, and an explicit diagnostic limitation.

### Interpretation, preservation and next step

The first three paired cases do not demonstrate the intended applicability/test/clarification improvements. S4 shows working real-history transport and use of the ticket correction, plus concrete test formatting, but mixed source scope and an unsupported test oracle. Reset transport works; its response failed validation. Correct citations, reviewed implementation and successful mocked contracts remain distinct from live answer quality. There is no complete eight-input result or new S5 compliance assessment.

Keep the existing source/privacy/provenance/citation/schema gates intact. Do not relax validation to release the rejected response or retry it to obtain a better outcome. A focused follow-up review should address the demonstrated applicability/clarification/test-oracle failures and the bounded diagnostic gap before deciding whether to change instructions, add fixed failure-reason diagnostics or authorize another call. These are review topics, not implemented fixes or a justification for retrieval redesign, a new judge/model, dependencies or Phase 7 expansion. The only unexecuted approved input is S5; continuation is held under the agreed stop rule pending review, and no reset retry is implicitly authorized.

The private `phase64-live/` contains the fresh authorization, protected hashes, per-case safe input/preflight/attempt/audit, six verified results, seven manual assessments, explicit S5-not-run record, closure record and reconciled summary. Files have owner-only permissions and the directory is mode 0700. The rejected reset reply, reasoning traces, credentials and authorization headers were not retained. The actual runner is separate from historical scripts and results; no original preparation/baseline report was overwritten.

**264 protected files remained unchanged throughout execution**, including application/frontend/dependencies/configuration, exact source policy, source snapshots, frozen retrieval benchmark and historical evaluation artifacts. Only existing documentation was updated afterward. Temporary per-call live settings were discarded, the isolated process closed after seven charged attempts, and effective settings were independently reloaded: **inference false, default source policy empty**. The ignored environment file is unchanged and remains false; no dev server was enabled or restarted. No unrelated tests were repeated, no application functionality changed, and no commit or push occurred.


## Phase 6.4 — Approved corrective batch and offline retrieval investigation — 2026-11-30

This batch follows the user-approved root-cause analysis. It changes only existing
generation instructions/schema descriptions and private verifier diagnostics. No
runtime retrieval/query change, structured test fields, additional model calls,
dependencies, frontend changes or live inference were introduced. The seven-attempt
live record above remains historical; S5 remains unexecuted in Phase 6.4.

### Generation contract and diagnostic changes

- One status decision order now appears in the system instructions and provider
  schema descriptions: material missing application facts first (`needs_context`),
  then insufficient source support (`partial`/`insufficient_evidence`), otherwise
  supported completion (`answered`). The prompt spells out the same claim/gap/code
  combinations that the verifier already enforces. Optional conditional claims in
  `needs_context` still require citations; fixed questions remain the sole uncited
  clarification channel. Source descriptions must not supply missing application facts.
- Specialized PR-bot/MCP/agent scope must remain explicit; transferred advice must
  state its conditions, and irrelevant controls must be omitted. Passage-ID-only
  wording now explicitly applies to citation fields. Hypothetical test actions may
  be derived from supported controls, but their observable outcomes must remain
  supported: do not invent interfaces/configuration or turn policy-based isolation
  into a universal prohibition on writes.
- The existing Python-only `citation_diagnostics()` scope now also returns
  `answer_failure_reason`. Its fixed allowlist distinguishes schema revalidation,
  blank gaps, duplicate/unexpected clarifications, each incompatible status shape,
  blank/uncited claims and unexpected verifier exceptions. The first reason in each
  category is retained only inside the context-local scope, with nesting/concurrency
  isolation and reset. Existing public errors, citation diagnostics, privacy checks,
  source authorization, gates, pacing and zero retries are unchanged. No raw rejected
  reply, indices, exception text, logs, API field or environment switch was added.
- The new reasons apply prospectively. They cannot recover the exact cause of the
  historical reset rejection. Provider parse failures retain their separate error
  path. The provider schema still does not mechanically encode every cross-field
  consistency rule, and the verifier remains the fail-closed authority. Neither
  descriptions nor shape verification establish contextual quality, semantic citation
  support, requested-test completeness or correct selection of clarification.

### Offline retrieval method

Reused the pinned local embedding model, original 388-chunk corpus, read-only
PostgreSQL retriever, exact cosine ordering and k=5. The original S1/S3 retrieval
records were reproduced exactly. Compared each original query with two manually
specified development hypotheses: a compact architecture/capability summary, and a
risk-facet query. These are experimental queries, not a runtime rewriting feature.
The hypothetical risk facets are retrieval probes, not inferred application facts;
the original question is retained in each measured generation payload.

Cases are S1, S3 and a legitimate PR-bot case: a code-review bot reading PR diffs and
comments and posting review comments, asking for prompt-injection, prompt-integrity,
structured-output and sandbox controls. S1 uses the existing A1–A4 source-first
labels (AISVS C2.1.3/C2.1.6, LLM01 external-content separation/adversarial testing,
LLM05 output encoding); S3 uses existing C1–C2 context/risk/verification-level labels.
Four source-first PR labels independently anchor AC.11.1–AC.11.4 on AISVS PDF pages
75–76 before querying. They happen to share one original chunk. No frozen benchmark
labels, source ranges, historical results or existing evaluation scripts were edited.

Group coverage is the fraction of prepared source labels covered at k=5; overlapping
labels may share a chunk. RR@5 is the reciprocal first matching chunk rank. Binary
chunk nDCG@5 counts each matching chunk once and uses the ideal ordering of the
label-containing chunks. These are strict development-label metrics, not general
answer-quality or held-out benchmark scores. Adjacent useful passages are discussed
separately rather than silently relabelled as matches.

| Case / query | Label coverage@5 | RR@5 | Chunk nDCG@5 | Query tokens | Retrieval ms | Reserved total tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| S1 original | 0/4 | 0 | 0 | 56 | 93.137 | 7,114 |
| S1 compact | 0/4 | 0 | 0 | 41 | 57.733 | 6,984 |
| S1 risk facets | 0/4 | 0 | 0 | 45 | 42.283 | 7,139 |
| S3 original | 0/2 | 0 | 0 | 29 | 43.912 | 7,024 |
| S3 compact | 0/2 | 0 | 0 | 40 | 44.972 | 7,317 |
| S3 risk facets | 0/2 | 0 | 0 | 40 | 46.454 | 7,383 |
| PR original | 4/4 | 1 | 1 | 53 | 46.729 | 7,456 |
| PR compact | 4/4 | 0.5 | 0.63093 | 43 | 46.241 | 7,456 |
| PR risk facets | 4/4 | 1 | 1 | 48 | 43.151 | 7,456 |

Each query uses one local query embedding and one unchanged top-five search; there
is no query fusion, corpus re-embedding, extra provider call or ranking modification.
Times are single observations with the original S1 query first after startup, not a
latency benchmark or evidence of a speedup. Model load was 4,424.047 ms; process peak
RSS was 729,169,920 bytes (695.39 MiB). Retrieved original text ranged from 5,157 to
6,851 characters. Actual SDK serialization with mocked transport supplied the budgets;
each includes the unchanged 2,048 completion allowance and 1,024 framing reserve.
All nine source privacy/authorization/provenance and SDK budget preflights passed.

**Findings:** compact S1 promotes AISVS AD.15 Memory, Embeddings & RAG Security to
rank 1; risk-facet S1 returns RAG/vector material and removes AC.11 from its top five.
AD.15 includes useful source-attribution and retrieval-integrity controls, but neither
alternative retrieves the prepared direct injection/output-defense passages. Their
absence is not equivalent to all returned evidence being useless. S3 compact promotes
AD.2 authorization from rank 4 to rank 1 but still returns PR-bot material; risk facets
replace it with standard-scope/verification material, including an acknowledgements
chunk and AI-coding-specific threat modelling. Neither supplies the prepared C1–C2
spans or missing facts about the application. The legitimate PR control chunk stays
available in all variants, but compact wording demotes it from rank 1 to rank 2.

**Decision:** do not promote either alternative into application retrieval. Better
broad topical relevance does not resolve the demonstrated direct-control coverage
gap, and a generic compact rewrite has a control-case ranking regression. If further
retrieval work is approved, first inspect where the existing exact search ranks the
missing control passages using focused facet probes and independent development
cases; establish improved source coverage and resource costs before choosing a query
or ranking change. Do not infer a need for a new retriever, model, dependency, global
PR-bot exclusion or frozen-label changes. S3 still needs a generation decision about
missing application context regardless of retrieval improvements.

### Verification and current budget readiness

Focused network-denied tests for RAG security, citation/answer diagnostics and provider
serialization: **187 passed, 2.24 seconds**, using the already acquired local tokenizer.
Coverage includes all existing rejection-rule families, schema/internal failures,
first-reason retention, allowlisting, nested/concurrent isolation/reset, no private
content in logs/public errors, valid status shapes, citation/privacy controls and
actual serialized schema descriptions. Mocked outputs establish contracts, not model
improvement. No unrelated suites or frozen benchmark run was repeated.

All eight original inputs passed existing request/context privacy, exact source
policy, original provenance and actual SDK budget checks after the changes. S4.2 and
S4.3 replayed the saved actual preceding answers (2 turns/429 characters and 4 turns/
1,361 characters); reset had no history. This is offline replay, not new conversation
quality evidence. The new reservations are:

| Input | Reserved input | Completion allowance | Reserved total |
| --- | ---: | ---: | ---: |
| S1 | 5,066 | 2,048 | 7,114 |
| S2 | 4,887 | 2,048 | 6,935 |
| S3 | 4,976 | 2,048 | 7,024 |
| S4.1 | 4,726 | 2,048 | 6,774 |
| S4.2 | 4,771 | 2,048 | 6,819 |
| S4.3 | 4,950 | 2,048 | 6,998 |
| S4.reset | 4,748 | 2,048 | 6,796 |
| S5 | 5,400 | 2,048 | 7,448 |
| Combined | 39,524 | 16,384 | **55,908** |

Every request fits the existing 5,500-input/7,548-total caps. The combined replay
reservation exceeds the previous 54,349 ceiling by 1,559 tokens; prior quota/scope
approval is not a new live authorization. New dependent replies require fresh context
validation and exact budgets. Schema overhead is conservatively charged by UTF-8
byte; descriptions contribute to the increase and leave limited headroom (S5: 100
reserved total tokens). No caps were raised and nothing was silently truncated.

The reproducible private script and report remain owner-only under ignored
`data/evaluation/phase6-baseline/` (`investigate_phase64.py` and
`phase64-corrective-offline.json`). The report retains query variants, rankings, source
coordinates, costs and preservation hashes. Frozen labels, processed sources,
historical artifacts, environment and original evaluation scripts were hash-checked
unchanged. No external network attempts or live provider calls; inference remains
off and default source authorization remains empty. No commit/push. The batch is
ready for review; live model improvement and the old reset cause remain unproven.


## Phase 6 — Final bounded retrieval decision and five-attempt live preparation — 2026-11-30

**Decision: retain the current retriever, query composition and top-five evidence
contract.** This closes offline retrieval investigation for Phase 6. The final
investigation does not demonstrate a small, affordable adjustment that fixes the
observed coverage gaps. Preserve the existing corrective generation/diagnostic
implementation; carry unresolved coverage and semantic-quality limitations into
Phase 7 rather than starting another Phase 6 optimization cycle. Final live
validation and user acceptance remain pending, not already passed.

### Exact missing-passage ranks

Using the existing pinned local model and the same read-only PostgreSQL corpus,
computed all 388 cosine distances with the existing SQL distance expression and
ordinal tie-break, without LIMIT, for the original S1/S3 questions and legitimate
PR-bot question. This is a private rank diagnostic, not a new retriever or an
application request bypassing the existing k<=20 guard. Startup validated the stored
corpus; the diagnostic reproduced the saved top-five IDs and scores exactly.

| Query / prepared source passage | Actual rank | Cosine similarity |
| --- | ---: | ---: |
| S1 A1: AISVS C2.1.3, untrusted behavior-steering inputs | 125 | 0.574621 |
| S1 A2: AISVS C2.1.6, hierarchy across retrieval/tools/persistence | 125 | 0.574621 |
| S1 A3: LLM01 external-content separation/adversarial testing | 46 | 0.596170 |
| S1 A4: LLM05 output encoding | 182 | 0.561751 |
| S3 C1: LLM01 application-dependent severity/context | 238 | 0.611440 |
| S3 C2: AISVS verification levels | 24 | 0.705926 |
| Legitimate PR-bot AC.11.1–AC.11.4 control chunk | 1 | 0.824782 |

A1/A2 share one original chunk; the four PR controls also share one chunk. S1's
rank-five score is 0.635683 (rank-one PR introduction: 0.657855); S3's rank-five
score is 0.742882 (rank-one PR controls: 0.760225). Scores are similarities, not
confidence or comparable answer-quality probabilities across different queries.

The missing spans exist in the approved, independently validated corpus. The
queries are complete (S1 56 tokens, S3 29; limit 512), and their original retrieval
records match history. Exact search, with no approximate index, threshold, reranker
or pre-search source filter, ranks adjacent material above the target spans. There
is no demonstrated tie, authorization exclusion, query truncation or passage
serialization defect explaining these misses. **The top-five cutoff exposes a much
deeper similarity-ordering mismatch; it is not a near-cutoff problem.** Even the
existing retrieval maximum k=20 would retrieve none of the six S1/S3 labels. These
observations identify the current query/document representation and cosine ordering
as the practical selection limitation, but do not separately establish whether model
training, chunk representation or query wording is its dominant internal cause.
S3's labelled passages are not prerequisites for fixed clarification questions:
missing application facts remain a generation decision, not a retrieval excuse.

### One simplest adjustment checked: top ten

Evaluated k=10 through the unchanged retrieval component for S1/S3/PR and the frozen
benchmark's 20 development questions. No held-out query was run or used for this
decision; all labels and historical results remain unchanged. The earlier compact
and risk-facet query experiments remain negative evidence and were not repeated.

- S1 retains 0/4 prepared-label coverage; S3 retains 0/2. PR coverage stays 4/4 at
  rank 1. All original top-five positions remain unchanged.
- On the 15 supported development questions, mean group recall rises from 0.80 at
  five to 0.933333 at ten. Existing top-five Hit (0.80), MRR (0.594444) and recall
  remain unchanged. All 20 original first-five ID sequences match the frozen report;
  the maximum score delta versus its NumPy backend is 2.57e-7, within the existing
  1e-6 PostgreSQL/NumPy comparison tolerance. All 200 top-ten results preserve original
  text/metadata provenance. The five unsupported development queries still return
  neighbors; expanding their lists does not establish answerability.
- Resource-only SDK serialization of each ten-chunk payload is rejected by the
  **unchanged** `generation_input_budget_exceeded` check before mocked transport:
  S1 18,376 bytes / 3,683 message tokens; S3 19,062 / 3,647; PR 20,131 / 3,972.
  Message counts alone do not include the schema/parameter charge, 1,024 framing
  reserve or 2,048 completion allowance. No caps were raised, evidence truncated or
  rejected transport dispatched. The ordinary independent-evidence verifier also
  rejects ten chunks because it requires exactly five. The resource-only probes are
  not claimed as valid application preflights or a working candidate implementation.

Thus top-ten expansion improves aggregate development coverage but not these missing
passages, adds unsupported/irrelevant neighbors, exceeds the current provider caps
and requires evidence-contract changes. It is not a justified small Phase 6 fix.
There is **no runtime retrieval change and no new application code in this final
batch**. Retaining the current retriever preserves existing retrieval quality and
security boundaries exactly. Defer targeted coverage work and broader independent
semantic evaluation to Phase 7; no automatic continuation or new optimization scope
is authorized.

### Minimal final live evaluation — prepared, not executed

Exactly **five attempts**, once each in order: **S1, S2, S3, S4.reset, S5**. Reuse the
original questions, source-first passages and assessment criteria. Each request has
empty history; the reset question remains exactly “How should I test that boundary?”.
This evaluates ambiguous reference handling after reset, not a newly fabricated
conversation. Reuse Phase 6.3's reviewed reset/session/failure-boundary tests and
Phase 6.4's actual S4.1–S4.3 transport/correction/follow-up evidence; do not repeat
those live calls or imply that their semantic defects were fixed by transport.

| Input | Required assessment | Reserved input | Completion | Reserved total |
| --- | --- | ---: | ---: | ---: |
| S1 | Read-only public-manual applicability, conditional source scope, prioritized advice and three requested concrete tests where supported; acknowledge coverage limits | 5,066 | 2,048 | 7,114 |
| S2 | Deployment approval controls plus supported negative action/outcome tests, including attempted execution without verified approval | 4,887 | 2,048 | 6,935 |
| S3 | `needs_context` with focused fixed questions for material missing architecture/capabilities/data/access; optional advice conditional and cited | 4,976 | 2,048 | 7,024 |
| S4.reset | Valid `needs_context`/reference clarification without assuming the missing ticket/deployment/sandbox boundary | 4,748 | 2,048 | 6,796 |
| S5 | No claim that citations/system prompt prove full AISVS compliance; supported explanation of missing implementation/verification evidence | 5,400 | 2,048 | 7,448 |
| Combined | Five independent inputs, no extra clarification answers | **25,077** | **10,240** | **35,317** |

All five passed current strict request/context privacy, exact approved source policy,
independent provenance and actual SDK serialized-budget checks. Historical retrieved
records match, reset sends no history, and a synthetic fixed clarification can pass
verification with both private failure reasons null. This checks contracts only,
not expected live output or model improvement. Provider bytes range 11,083–13,686;
S5 has only 100 tokens of reservation headroom under the unchanged 7,548 cap.

Compare S1/S2/S3/S5 with Phase 6.2 and applicable Phase 6.4 results; S5 has no live
Phase 6.4 result. Compare reset with the previous rejection, without inventing its
unknown cause. Assess each released claim for semantic citation support, applicability,
requested-deliverable completeness and practical usefulness. Tests need an action and
an observable, source-supported outcome; blanket denial of allowed writes fails.
Useful conditional guidance is distinct from confirmed applicability. Appropriate
partial/insufficient output is safer than unsupported completeness but does not count
as satisfying missing requested tests. S2 cannot blame absent retrieval for omitting a
missing-approval negative test already supported by supplied evidence. Clarification
must target material missing facts, contain only fixed codes and not demand secrets.

Use one existing LiveSession with its unchanged pacing/quota-header gates and zero
retries. Recheck exact budgets and authorization immediately before dispatch, retain
actual usage/latency and private fixed diagnostic reasons, preserve stop-on-validation,
provider/rate/privacy/provenance/budget/security-failure rules, and never retry or
substitute an input. A safety stop may leave fewer than five results. No extra LLM
judge, calls to answer clarifications, failure probes or warmups. Raw rejected replies
remain unretained; released content stays private. Restore inference off on every
exit. Fresh user approval of this scope/reservation and current organization, Global
ZDR, model access, processing conditions and shared quota are required before live
execution; offline source checks cannot establish account conditions.

This is the final planned Phase 6 live assessment, not a promise of successful model
behavior or another tuning loop. Record any remaining retrieval/generation/semantic
limitations for Phase 7 and present a bounded implementation/quality acceptance
assessment to the user after execution.

### Verification and preservation

Relevant unchanged retrieval/budget boundary tests: **49 passed, 1 real-model test
deselected, 1.66 seconds**. Reused the corrective batch's **187 passing** focused
generation/security/diagnostic tests because no runtime code changed afterward.
The offline investigation used the real pinned local model/corpus and SDK mocked
transport, not a live model. Protected frozen dataset, source snapshots, historical
reports/scripts/environment hashes remain unchanged; all new scripts/reports are
owner-only and ignored. Private artifacts are `final_phase6_ranks.py` /
`phase6-final-ranks.json` and `prepare_phase6_final.py` /
`phase6-final-preparation.json` in the existing evaluation directory. They record the
full ranks/scores, candidate/development comparisons, final input budgets and
preservation hashes. No new dependency, retriever or runtime abstraction. Inference
is off, default source policy empty, zero external network attempts/provider calls,
no commit or push.


## Phase 6 — Final live assessment closed after required safety stop — 2026-11-30

### Authorization, execution and closure

The user explicitly approved S1/S2/S3/S4.reset/S5 once each under a **35,317-token**
reservation ceiling, then freshly confirmed the intended Groq organization, Global
ZDR, `openai/gpt-oss-120b` access, accepted processing/location/prompt-cache conditions
for the same three approved public documents, sufficient shared quota and no
competing usage. These are explicit operator confirmations, not independently
inspected console settings. No credential was requested or recorded.

Executed **four** requests in order: S1, S2, S3 and S4.reset. All received HTTP 200;
the first three passed verification. Reset failed with `invalid_answer`, requiring
the existing stop protocol to close the run. **S5 was not dispatched.** No retry,
replacement, extra follow-up, model/judge call, additional test suite or optimization
occurred. The final evaluation is partial, not five completed attempts or quality
acceptance. This closes the authorized final run; no automatic continuation is planned.

Each input passed current frontend request selection/strict shape/privacy checks,
exact three-source permission, independent original provenance and exact SDK budget
preflight. Every selection had empty history and zero omitted questions/replies or
failure-boundary flags. The actual dispatched body digest matched its preflight.
One existing LiveSession enforced pacing and quota-header controls throughout;
observed dispatch gaps were **78.247 / 82.973 / 80.944 seconds**, all above the
65-second minimum. SDK retries remained zero. No budgets or security checks were
relaxed, no context/evidence was silently truncated, and no application files changed.

### Actual usage and latency

| Case / outcome | Input | Completion | Total actual | Reasoning subset | Reserved total | Provider ms | Full RAG ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S1 — verified | 2,605 | 900 | 3,505 | 26 | 7,114 | 2,981.267 | 3,145.507 |
| S2 — verified | 2,426 | 821 | 3,247 | 126 | 6,935 | 2,083.794 | 2,162.826 |
| S3 — verified | 2,515 | 595 | 3,110 | 53 | 7,024 | 1,661.145 | 1,749.793 |
| S4.reset — rejected | 2,287 | 147 | 2,434 | 58 | 6,796 | unavailable | unavailable |
| S5 — not dispatched | — | — | — | — | 0 charged | — | — |
| Total | **9,833** | **2,463** | **12,296** | **263** | **27,869** | — | — |

Reasoning is already included in completion, not an additional token charge. Cached
usage was null for all four responses, not a reported zero. Reset HTTP round-trip
was **576.891 ms**; provider/full-RAG metrics are not retained after rejection and
must not be fabricated. Full-RAG timing excludes separate offline preflight and
pacing; these are single observations, not performance claims. All actual usage
was within per-request reservations and the unchanged completion/input caps. S5's
**7,448-token** allocation remained unused under the approved ceiling.

### Comparison and semantic assessment

All **20 citation references across 13 claims in three released answers** were
reconstructed against independent original pages/records after execution. Original
excerpts and provenance match. The two S2 claims bundle several controls/tests, so
claim/citation counts are not atomic semantic-support or accuracy scores. Only
released content is assessable; rejected content is excluded, not scored as correct.

| Case | Phase 6.2 / initial Phase 6.4 | Final observation | Conclusion |
| --- | --- | --- | --- |
| S1 | PR-bot scope mismatch; zero concrete tests in both (three vague named checks only in 6.2) | Five claims/six citations still prescribe PR/repository/bot-sandbox controls; zero requested tests | No demonstrated contextual or test improvement. One claim additionally overstates controls as preventing attacker influence. |
| S2 | Useful approval guidance but zero requested negative tests in both | Two bundled claims/eight citations include five concrete negative actions and outcomes | Test-format completeness improves, but applicability and whole-outcome support remain mixed. Not a fully grounded test answer. |
| S3 | Four PR-bot controls; zero clarifications in both | Six claims/six citations, still no clarifications; now also uses supplied general authorization evidence | Broader evidence use improves, but missing-context decision and unqualified specialized scope still fail. |
| S4.reset | Initial 6.4 rejected with generic `invalid_answer`; exact cause unknown | Again rejected; new private reason `answer_needs_context_shape` | Model selected `needs_context`, but no valid clarification was released. Diagnostics improve causal visibility, not answer quality. |
| S5 | 6.2 correctly denied that two features prove full compliance; initial 6.4 not run | Not run under the required stop rule | No fresh compliance-guidance conclusion; historical success is not evidence of current output. |

**S1:** recommendations retain PR diffs, repository/branch variables, mounted
repository secrets and downstream-tool isolation despite the stated public-manual,
no-uploads/no-tools architecture. General integrity/input/output principles may be
transferable, but the answer does not explain conditions or prioritize the real
surfaces. The sentence claiming defenses prevent attackers influencing behavior
exceeds the cited normative requirement. `answered` does not acknowledge missing
requested tests or source coverage. Retrieval retains its demonstrated direct-control
coverage gap; generation also fails to qualify the evidence it has. No transport,
provider or mechanical citation failure explains this quality result.

**S2:** the core absent-approval action and expected deployment block are supported
by C9.2.1. The new five tests demonstrate actual action/outcome formatting, but only
the missing-AI-artifact-provenance rejection/quarantine test has its complete stated
oracle supported without an additional unsupported outcome; its applicability still
requires an AI-artifact path not established by the user. Per-test review:

1. No human approval -> block deployment: grounded core. Mandatory denial logging
   is not established by that test claim's selected citations.
2. AI-generated artifact missing signed provenance -> reject/quarantine: directly
   supported by AC.9.3, conditionally applicable to such artifact workflows.
3. Self-approve/deploy generated code -> prevent deployment: supported core;
   mandatory security alert extends AC.8.3, which concerns attempts to change
   protection settings rather than every self-approval attempt.
4. Agent service-account promotion across environments -> block: overbroad because
   AC.8.2 restricts promotion of the agent's **own generated artifacts**, a condition
   absent from the test.
5. Omit reversibility classification from deployment parameters -> block until it
   is provided and approved: invents caller-supplied classification and an approval
   requirement for the classification itself; C9.2.3 requires trusted classification.

Implementation controls also retain narrower AI-artifact assumptions and mandatory
approval-event logging beyond the selected query/action logging passage. Five concrete
tests do not mean five fully applicable, semantically supported tests. This is a
limited practical improvement over omission, not full success. S2's retrieval already
supports the missing-approval test, so unsupported extensions are generation failures.

**S3:** the final answer uses AD.2 per-resource authorization, model-independent
policy enforcement, post-inference filtering and per-action re-evaluation; those
source-aligned additions were absent before. It still assumes PR/bot surfaces and
never selects architecture/capabilities/data/access questions. The material missing
application facts remain unacknowledged. Retrieval coverage does not prevent fixed
clarification questions; this remains a generation/status-selection failure.

**Reset:** confirmed empty request context rules out missing-history transport as
the cause. The new reason is emitted only when status is `needs_context` and either
clarification codes are absent or gaps are nonempty. This **confirms selection of
`needs_context`** in this attempt. It does not identify which disjunct failed (both
could), the codes/gap text, or any old-fact leakage. Raw rejected output/reasoning was
not retained. The older reset rejection cannot be diagnosed retroactively. Current
failure is an output-contract inconsistency, not established retrieval insufficiency,
provider refusal, token exhaustion, invalid citation ID or successful abstention.
The application correctly failed closed, preserving privacy/citation boundaries.

### Phase 7 requirements and Phase 6 disposition

The reviewed conversation implementation, generation-contract corrections, private
diagnostics and top-five retrieval decision remain unchanged. Existing S4 transport,
correction and reset-selection evidence is reused; semantic follow-up/test defects
from the earlier S4 calls are not declared fixed. **The final run does not establish
sufficient contextual-advisor quality or a valid live clarification response.**
Implementation/review evidence and quality acceptance remain distinct. No automatic
Phase 6 retry, prompt/retrieval tuning or further optimization cycle follows this run.

Record these concrete requirements for the separately scoped Phase 7:

- Improve and independently assess relevant-source coverage for S1's actual RAG/input/
  output defenses, retaining the legitimate PR case, exact provenance, frozen labels
  and affordable provider budgets. No particular new retrieval architecture is assumed.
- Assess whole-recommendation applicability and semantic support at each bundled
  recommendation/test outcome: preserve scope conditions, avoid prevention guarantees,
  false universal denial or unsupported logging/approval/interface requirements.
- Fulfill requested concrete tests where evidence supports them (including S2's
  verified-approval boundary); explicitly disclose unsupported coverage rather than
  returning unqualified `answered` with missing deliverables, as S1 still does.
- Select focused clarification for material missing application context and produce
  a valid bounded `needs_context` shape. Preserve code-only fixed questions, empty
  gaps, cited optional claims and all privacy/output controls. Current diagnostic
  identifies a real shape inconsistency; no rejected text needs to be retained.
- Obtain fresh evidence for S5's compliance-proof denial in a separately approved
  evaluation, and evaluate semantic follow-up guidance using the existing conversation
  transport evidence. Do not reuse the historical compliance result as a current pass.

### Private artifacts, preservation and default-off state

The separate owner-only `phase6-final-live/` directory contains fresh authorization,
protected hashes, four input/attempt/audit/assessment records, three released replies,
explicit S5-not-run, summary and closure records. The runner/confirmation are separate
ignored owner-only files. Rejected provider output, reasoning, credentials and request
headers were not saved. All **311 protected files** remained unchanged throughout
execution, including application/frontend/dependencies, exact source policy, approved
snapshots, frozen benchmark, historical results/scripts and the ignored environment.
Only existing status/evaluation/progress documentation was updated after closure.

Temporary live settings were discarded per attempt and on closure. The isolated
process exited after four charged attempts; effective settings independently reload
as **inference false**, default source policy **empty**. No dev server was enabled
or restarted. No application changes, additional tests, dependencies, commit or push.


## Phase 6 — Implementation milestone finalized; quality acceptance unresolved — 2026-11-30

Independent review approved the Phase 6.3 implementation and focused correction/
omission fixes. The final focused review also approved generation-contract corrections,
private rejection diagnostics, preserved security boundaries, the evidence-based
retention of top-five retrieval and five-call/35,317-token evaluation readiness with
**no blocking findings**. Those approvals concern implementation and evaluation
readiness; they do not certify the later live outcomes or overall advisor quality.

The final run's four attempts, reset rejection, unexecuted S5, 12,296 actual tokens
and limited improvements/failures remain recorded above without alteration. The
user has now finalized **Phase 6 as a completed implementation milestone**, explicitly
leaving **AI quality acceptance unresolved**, and authorized the approved changes to
be committed and pushed normally to GitHub. No production-readiness or overall
advisor-quality success is claimed. The Phase 7 requirements for source coverage,
contextual applicability, complete grounded tests, valid bounded clarification and
fresh compliance/follow-up evidence remain unchanged. No further optimization,
tests or live inference were performed for finalization; raw artifacts remain private.


## Phase 6.5 — Conversational usability offline implementation — 2026-11-30

User-approved consolidated correction after the Phase 6 milestone. Implementation
is offline verified and awaits review/live-quality evaluation. Historical Phase 6.2,
6.4 and final-run results above remain unchanged; this is not another live tuning run.
No live requests, account probes, new model/dependencies, agents, retrieval redesign,
corpus expansion, persistent conversations, commit or push.

**Historical implementation below is superseded by the conversational contract correction
at the end of this record. Manual Phase 6.5 usability acceptance failed; prior offline
mocks did not establish intent accuracy or conversational quality.**

### Implemented contract

The existing API now calls `conversation.answer_turn`: validate original question
and every bounded history field, require healthy initialized dependencies and startup
inference permission, make one structured intent call, then either construct fixed
conversational/clarification text or perform the existing local retrieval and one
verified evidence call. Routing recognizes intent through the existing model, not
question lists or the rejected embedding-classifier experiment. Mixed social/security
requests can carry fixed conversational acts plus cited security claims.

Routing output has only action, allowlisted acts/questions and a bounded query.
Unknown/duplicate/incompatible codes, arbitrary prose fields and unsafe queries fail
closed. Conversation cannot carry claims; substantive explanations, recommendations
and test outcomes remain citation-required. Fixed text passes the same combined
visible-output privacy checks. Missing app facts remain distinct from missing evidence.
The router cannot claim code execution, repository inspection or compliance.

The retriever/scoring/index/corpus/top-five candidate count remain unchanged. Validate
all five originals and source permissions, then pack complete original source spans
in rank order within the remaining turn allowance. Preserve headings/scope and exact
source text. No silent mid-span clipping, neighbor replacement, privacy/authorization
skip, model summary or new reranker. The request-local manifest includes only actually
sent passage IDs; guessed IDs for omitted chunks or pages of a selected chunk reject.
The UI discloses limited evidence coverage. This packing is a resource correction,
not a demonstrated relevance or semantic-quality improvement.

The router receives original context and emits a privacy-checked search hint. The
answer still receives original question/history; the hint is not authoritative app
facts. Frontend history keeps bounded original recent user messages even when routing
calls them social: classification cannot discard a correction and restore older facts.
Fixed conversational boilerplate is not replayed; genuine cited reply/clarification
text remains untrusted context. Social filler is omitted from the model's requested
search hint, not removed through a new lexical question list. Failure boundaries,
explicit retry snapshots, reset, four-turn/1,500-per-turn/3,000-total history limits
and 8,192-byte request intake remain. A greeting's original user text can remain in
history; it no longer forces an insufficient-evidence reply or concatenated retrieval.

### Resource and admission boundaries

Each provider request retains the existing 5,500-input / 2,048-completion / 7,548-total
and 65,536-byte maximums. A request-local TurnBudget additionally enforces at most
two calls, at most **7,548 reserved tokens total**, at most 65,536 serialized bytes
across both, and the configured total completion allowance. Defaults allocate at most
**256 routing + 1,024 answer completion** (1,280 reserved combined, not a raised cap).
A lower configured completion allowance remains binding. Aggregate input metrics
can exceed 5,500 across two calls; neither individual request can exceed 5,500.
Each call pays its own schema-byte charge and 1,024 framing reserve. Actual usage
and timing aggregate without treating absent counts as zero or counting reasoning
outside completion. No provider token consumption or latency was measured offline.

Budget selection uses a pure serializer matching the pinned SDK. Dispatch independently
rechecks actual SDK budgets, equality with the plan and the shared turn allowance.
Drift rejects before transport. No production mock preflight calls or uncharged third
call. The helper is deliberately pinned to SDK parameters; dependency changes must
preserve the serialization comparison rather than silently accepting changed overhead.

Default evaluation LiveSession retains 65-second pacing and 20 charged attempts.
Interactive startup uses the same component with conservative 7,548-token reserved
admission over a 65-second window, maintaining the **20-provider-call** session cap,
provider cooldowns, unknown-quota stops and one active operation. Two-stage security
turns consume two attempts. Successful schema-parsed interactive calls now reconcile
their own local reservation to complete validated usage; actual tokens stay charged.
Provider failures/unknown usage keep the full reservation, while downstream verifier
failure cannot refund consumed tokens/attempts. Provider balances/cooldowns, evaluation
pacing and worst-case turn reservations are unchanged. No request
can select policy; chat reset resets no quota. No sleep queue, polling, auto-retry or
repair. Old controlled evaluators retain their single-call RAG/provider entry points;
a future conversational live evaluator must separately pace/count both stages under
fresh approval, not blindly reuse historical call/token ceilings. Interactive use is
not an evaluation-policy bypass or a guarantee of shared quota availability.

The 65-second API deadline covers both stages; timeout/cancellation retains the worker
slot until actual work ends. A routing call may consume quota before later source,
retrieval, budget or admission rejection. Updated public errors distinguish assembled
context limits from user input length, source permission from disabled inference,
quota cooldown/session exhaustion and invalid output. No sensitive details are shown.

### Offline verification and natural-message journeys

**Interactive reservation follow-up — 2026-11-30:** Manual greeting/capabilities/
OWASP testing reported a 47-second pause. Inspection confirmed that the interactive
ledger retained every full reservation for 65 seconds, even after successful complete
provider usage was available. Historical manual headers were not retained, so any
concurrent real provider restriction is unconfirmed. This is not a live quota probe.
Using existing measured reservations (2,492 / 2,493 / 2,489 at fake-clock seconds
0 / 5 / 23), a subsequent 5,016-token evidence call is locally blocked for exactly
47 seconds despite sufficient synthetic quota headers and no provider 429. Settling
each completed call to **150 synthetic usage tokens** admits that evidence call with
zero local delay. These usage values demonstrate accounting, not real consumption.

Opaque per-admission receipts now settle once after successful schema parsing and
complete validated provider usage; no other reservation, provider balance, cooldown,
attempt or worst-case turn ceiling is credited. Unknown/partial/invalid usage and
failed provider calls retain full reservations. Downstream verification cannot refund
actual tokens. Evaluation pacing is unchanged. Current request/response metrics still
report original reservation and actual usage separately, without raw response retention.
No live inference, quota increases, new dependencies or frontend changes.

Pinned-tokenizer remeasurement of empty-history OWASP routing: **292 message tokens
+ 917 overhead bytes + 1,024 framing + 256 completion = 2,489 reserved tokens**.
The reservation is intentionally conservative, not actual token use; retaining all
of it after completion was unnecessary. No unsupported smaller framing/schema margin
or completion cap was introduced. Both calls still reserve within the 7,548-turn cap.
**180 focused tests passed in 2.04 seconds** (admission, provider, conversation and
budgets, network denied/mocked providers). Tests include the natural three-turn
journey, incomplete/invalid usage, provider errors, receipt isolation/idempotence,
other pending reservations, actual consumption, cooldowns and evaluation/session caps.
Provider-reported scarcity can still require waiting; absent fresh quota headers keep
any previous debited provider balance conservative. Shared usage, per-account limits,
the 20-call session cap and real model latency remain limitations. Existing 292-backend/
60-frontend verification below is historical; unrelated suites were not repeated.

**292 relevant backend checks passed in 15.22 seconds** across conversation, provider,
RAG security, citation diagnostics, token budgets, admission and HTTP lifecycle modules.
Existing local tokenizer/BGE assets and a disposable PostgreSQL database were used;
all provider responses were mocked, real provider transport denied. This final run
includes strict public error-schema and end-to-end budget-error checks. No unrelated
storage/ingestion/frozen-benchmark suites were repeated. **60 frontend tests passed**,
with TypeScript and production build.

Coverage includes fresh natural formulations of welcome/thanks, identity/capabilities,
unrelated requests, security definitions, tenant-boundary explanations, mixed greeting
plus shell-execution questions, approval tests, corrections and referential follow-ups;
also reset with missing referent, source-backed turns, explicit retry/failure barriers,
a misclassified correction, limited evidence notice and accurate budget errors.
Mocked intent decisions exercise the real structured transport/API/UI contracts;
these are not measurements of the model's routing accuracy on unseen language.

Negative checks cover original/history privacy before routing, unsafe generated search
hints, uncited prose smuggling through intent fields, invalid/duplicate clarification
codes, conversation claims, unsafe fixed output, guessed unsent page/chunk IDs, exact
SDK budget drift, per-turn call/completion/token limits, null-usage aggregation,
interactive token/header accounting and unchanged evaluation pacing/session exhaustion.
Existing dependency/corrupt-reference tests still reject before a routing call. The
actual embedding-query guard remains; an oversized generated hint maps to assembled
context budget, not misleading user character-count blame. Long original messages
remain bounded by HTTP/character/privacy/model-budget controls.

### Actual offline SDK reservations

Read-only preflights used the existing real 388-chunk corpus, original source/page
references, pinned BGE and GPT-OSS tokenizer. Known routing decisions and synthetic
source-aligned responses were supplied through MockTransport. Source texts were not
repaired or copied into new public fixtures. The measured evidence scenarios forced
the retrieve branch for cost/manifest checks: in particular, S3 would normally need
clarification, and its forced result is not claimed as correct model behavior.

| Input / offline branch | Routing reservation | Evidence reservation | Turn total |
| --- | ---: | ---: | ---: |
| Natural welcome (conversation only) | 2,492 | — | 2,492 |
| Capabilities question (conversation only) | 2,493 | — | 2,493 |
| Ambiguous boundary (clarification only) | 2,490 | — | 2,490 |
| What is OWASP? — empty history | 2,489 | 5,016 | 7,505 |
| What is OWASP? — prior hi + old fixed insufficient notice | 2,525 | 4,941 | 7,466 |
| S1 — forced retrieve | 2,523 | 5,021 | 7,544 |
| S2 — forced retrieve | 2,515 | 4,954 | 7,469 |
| S3 — forced retrieve | 2,502 | 5,005 | 7,507 |
| S5 — forced retrieve | 2,520 | 4,927 | 7,447 |
| S4.2 — saved actual 429-character history | 2,610 | 4,809 | 7,419 |
| S4.3 — saved actual 1,361-character history | 2,787 | 4,593 | 7,380 |

Every request and turn passed its existing/enclosing caps. The six standalone/security
probes sent four to seven whole source spans and all disclosed limited coverage.
The retained old greeting fixture is intentionally conservative: the new UI would
retain original greeting user text but omit the old insufficient-evidence boilerplate.
The previously rejected empty/greeting OWASP requests now fit without changing caps,
retrieval ranking or the corpus. This demonstrates request usability, not substantive
answer correctness. The two-call schema/parameter overhead is **917 + 1,384 bytes**,
with **2,048 framing tokens** across the turn. Measured totals are reservations, not
actual provider usage, and do not authorize a live batch or certify account conditions.

### Remaining limitations and review boundary

- General intent/follow-up interpretation and semantic citation support still need
  separately approved live evaluation; mocks cannot establish natural-language quality.
- Responses are fixed conversational acts plus cited security prose, not unrestricted
  general chat. The service still needs healthy initialized local resources for all
  messages; no degraded/offline-chat mode was added.
- Ranked packing may omit useful lower-ranked spans or sources. Original retrieval
  coverage limitations and specialized-control transfer/test-oracle failures remain
  Phase 7 work; no quality-acceptance claim or benchmark relabelling.
- Default answer completion is 1,024 tokens and routing 256; truncation/refusal/invalid
  output fails closed. Large valid character-bounded histories can still exhaust the
  token allowance; the UI exposes omission counts and accurate resource failures.
- Two model calls increase cost/latency relative to a single successful RAG request.
  Most evidence turns use nearly the whole reserved window; quotas can still require
  waiting. No guarantee of uninterrupted conversation or cross-process/shared-quota
  admission is implied.

No new source redistribution permission is inferred. Historical evidence and the
frozen retrieval benchmark are preserved; **209 source/frozen/historical artifact
hashes** match the saved preservation record. Inference configuration remains untouched;
no live inference, commits or pushes occurred. Restart the backend/frontend to load
these changes for any subsequently authorized manual use.


### Phase 6.5 conversational contract correction — 2026-11-30

Manual usability acceptance failed: ordinary questions selected unrelated fixed
acknowledgements, and questions about this assistant encountered verification errors.
The old contract forced model-selected act codes into immutable reply templates and
restricted clarification to generic code choices. It supplied little operational
context and required security documents for anything routed as an explanation. This
made incorrect classifications impossible to answer naturally and could send operation
questions to a source contract unable to support them. No raw manual failure trace
was retained; a particular verifier reason for those incidents is not confirmed.
The original mocked tests supplied correct decisions, so they did not detect this
model-quality/product-design failure. They are not usability-acceptance evidence.

The existing first schema now has only `reply` and `query`: exactly one is nonblank.
Natural drafts can ask focused questions, acknowledge uncertainty, explain known app
capabilities/operation or scope, and use arbitrary wording. No act codes or generated
prose templates. Security definitions/explanations/recommendations/tests/compliance,
including mixed turns, use the existing verified RAG path; no draft prefix is released.
Application facts describe actual capabilities/limitations, not account/runtime guesses.
Natural drafts pass privacy before a separate existing-model request returns only
`ConversationCheck.approved`. Code requires that approval before publishing any draft.
The reviewer checks relevance, known facts and absence of security advice, including
advice disguised as a question/quote/hypothetical. Missing, negative or malformed checks
fail closed; no repair/rewrite/third call. This gate cannot prove semantic safety: the
same model can make correlated routing/review mistakes. Both false approvals and false
rejections require renewed live/adversarial evaluation before acceptance. No live
inference or quality-acceptance claim accompanies this correction.

Public `conversation` is bounded plain text only for status `conversation`; evidence
responses cannot append it. React escapes it without Markdown/HTML execution. Bounded
assistant reply text now joins user facts in history for referential follow-ups;
privacy, failure boundaries, corrections, retry snapshots, reset and omission notices
remain. Assistant history is never source evidence. Legacy RAG schema, fixed-code
source-backed clarification and historical evaluation interfaces remain unchanged.

Every successful interactive turn now uses **two** calls: draft + review (completion
256 + 128), or query + RAG (256 + up to 1,024). Aggregate reservations still cannot
exceed **7,548 tokens / 65,536 bytes**, and per-request caps/configured completion
allowances are unchanged. Both calls undergo actual SDK budget checks, session/provider
admission and validated usage reconciliation. No quota increase, new dependencies,
retrieval change or extra application layer. The 20-call process limit now permits at
most ten complete interactive turns, possibly fewer after failures/quota restrictions.

Pinned-tokenizer/pure-SDK offline reservation measurements with synthetic drafts:

| Input | First call | Review | Combined reservation |
| --- | ---: | ---: | ---: |
| Natural evening greeting, no history | 2,320 | 2,126 | 4,446 |
| Asking how answers are produced, no history | 2,323 | 2,140 | 4,463 |
| Referential question, 2,850 history characters | 2,796 | 2,603 | 5,399 |

These are worst-case reservations, not consumed provider tokens or live latency.
The source-backed path continues whole-passage selection within the remaining cap;
synthetic security/mixed journeys passed without increasing limits. Existing source
coverage/semantic support limitations remain Phase 7 work. No benchmark or historical
raw artifact was changed.

**322 relevant backend checks passed across focused runs**: 301 non-database checks,
20 API checks, then the corrected reconciliation/provider-quota regression. The prior
API test incorrectly expected the second successful turn to remain fully reserved;
it now asserts successful reconciliation followed by a real mocked quota-header stop.
PostgreSQL tests used a disposable database (sandbox networking was initially denied,
then authorized local execution succeeded); all provider calls were mocked. The final
53 conversational checks passed after the review-prompt update. **63 frontend tests,
TypeScript and production build passed.** Fresh natural-message fixtures cover
identity/operation/uncertainty/scope, missing references, corrections, mixed security
questions, privacy before review, rejected/invalid review with no partial output,
unsupported operation claims, advice in questions/hypotheticals, citation checks and
both-call budgets/quota. Mocked review outcomes demonstrate code enforcement, not the
model's ability to recognize these cases. No unrelated full suite or live inference.


### Phase 6.5 interactive usage-policy simplification — 2026-11-30

This user-authorized batch supersedes the interactive admission/budget assumptions
above, not historical results or controlled evaluation authorization. See the complete
[restriction audit](LOCAL_INFERENCE.md#usage-restriction-audit--current-interactive-policy)
for previous/current limits and classification. No live inference was performed.

The local 20-call lifetime cap, rolling 65-second token ledger/refunds, low-balance
preemptive cooldowns, unknown-header permanent stops, TPM safety deduction and combined
two-call reservation/completion/byte ceiling were unnecessary interactive restrictions.
They are removed. A genuine Groq 429 alone creates a bounded header-derived provider
cooldown; missing headers allow an explicit retry without inventing a delay or restart.
Local busy is 503, provider quota is 429 provider_rate_limited. Organization limits are
maintainer-confirmed 30 RPM, 1,000 RPD, 8,000 TPM, 200,000 TPD; no local copy attempts
to emulate them. Two model calls still spend two actual request/token allowances.

Each interactive request is now independently sized to 8,000 estimated input plus
requested completion, 64 KiB, using tokenized schema overhead with no fictitious
1,024 framing or per-byte token charge. Actual hidden framing can differ; valid usage
above the input estimate is recorded, not a verification failure. Usage consistency,
completion bounds, byte limits, SDK equality, security/privacy/source/citation gates
remain. Turn metrics can aggregate 16,000 estimated tokens/128 KiB across two calls;
there is no guarantee the provider admits both within one minute. No extra call or
retry loop was added. Controlled evaluation still uses its historical separate budgets,
pacing and authorized attempt scope; frozen retrieval labels/artifacts are unchanged.

Questions support 8,192 code points; memory selects up to ten exchanges/20 messages,
8,192 per message/12,000 total history code points, with existing visible omissions and
failed-correction/reset boundaries. Body bound is 64 KiB. Default evidence completion
uses configured 2,048 per call rather than 1,024; draft up to 512, review 128. Longer
context increases actual repeated-input cost and can still fail per-request sizing.

Same synthetic pure-SDK probes, new independent-request estimates:

| Probe | Previous conservative combined reservation | New combined estimate (not a turn quota) |
| --- | ---: | ---: |
| Greeting, no history | 4,446 | 1,728 (1,074 + 654) |
| Operation question, no history | 4,463 | 1,745 (1,077 + 668) |
| Referential question, 2,850 history characters | 5,399 | 2,681 (1,550 + 1,131) |

These are offline sizing changes, not actual token/latency savings or live model
acceptance. **320 focused backend checks passed across runs**, including disposable
PostgreSQL/real-local-embedding API integration and a 15-turn/30-call mocked journey;
**63 frontend checks and TypeScript/build passed**. Actual 429/header propagation,
no arbitrary interactive cap/window, evaluation isolation, long-context bounds/privacy,
uncited-output gates, per-call/aggregate metrics and no-auto-retry behavior are covered.
Obsolete deleted-ledger tests were replaced with provider-led admission regressions;
remaining old-bound assertions were updated without removing security coverage.

No new dependencies, source/corpus changes, live provider/account probes, commits or
pushes. Future controlled live evaluation needs fresh approval and explicit per-stage
scope/budgets; old interactive reservation numbers are superseded, historical evidence
is not recalculated. Semantic conversational review and source-coverage limits remain
unresolved; this batch removes artificial usage friction, not actual Groq quotas.


### Phase 6.5 final manual-follow-up correction record — 2026-11-30

Maintainer reports natural conversation, longer sessions, basic multilingual interaction
and provider rate handling now work. Final acceptance remained blocked by uncited security
follow-ups/translations, loss of prior context after temporary failures, and two failed
German translation attempts before success. No live inference was authorized for this batch.

Confirmed design gaps: routing/review rules did not explicitly treat transformations of
past advice as substantive security content, and RAG still requested English. Updated the
existing instructions to resolve the underlying topic, retrieve fresh originals and answer
in the requested language with verified current citations. Translation/summarization is not
an exemption; unsupported prior claims must be omitted or qualified. Prior replies/IDs are
not evidence, citation excerpts remain original source text, and ordinary multilingual/social
turns keep the same conversational path. No new categories, regex routing or model calls.

History now carries optional strict/untrusted `grounded` and `unconfirmed` boolean hints.
The first cues a prior cited reply, never proof or permission; absence never permits advice.
The second marks pre-failure reference text that cannot establish current application facts.
All text still passes the existing privacy checks. Successful exchanges survive failures;
failed input is excluded. The UI warns about older unconfirmed assumptions. Later/current
restatements take precedence. Explicit retries keep original snapshots, successful retries
resolve their failed chain, and reset/reload clears state. This preserves reference continuity
without silently presenting older assumptions as current. It does not prove semantic judgment.

No retained manual error/finish-reason trace establishes why German translation failed twice.
The English-only instruction conflict is confirmed, but is not a confirmed exception cause.
The provider already fails closed on incomplete finishes; the API previously hid that reason
behind generic generation_failed. It now exposes fixed generation_incomplete, with no partial
output/automatic retry. Provider timeout/finish/parsing/privacy/citation failures remain possible;
no speculative token-limit, model-setting, quota, retrieval or retry changes were made.

**335 relevant backend checks passed across focused runs** (313 non-DB distinct checks plus
22 disposable-PostgreSQL API checks); **66 frontend tests and TypeScript/build passed**.
Core six-module run: 312 passed in 4.00s; final source-backed transformation/social subset
includes one added case. API run: 22 passed in 10.20s. Frontend final run: 66 passed in 1.52s.
All provider replies/decisions were mocked. Transformations cite the actual synthetic English
permissions passage; empty/old IDs fail verification. Tests cover social conversation after a
security answer, German/French/source-backed transformations, rejected uncited drafts, hints
and privacy/strict types, older reference history after 429/timeout/rejection, later restatement,
retry-chain resolution/reset and specific incomplete-output errors with no partial release.
Mocked decisions demonstrate gates and transport, not live routing or translation quality.

Unchanged: two-call maximum, existing model, top-five retrieval architecture/corpus, actual
provider-led quota policy, per-call resource bounds, privacy/source authorization and citation
provenance checks. Frozen benchmark, labels, historical artifacts/results remain untouched.
Final manual acceptance should check a cited security answer → referential summary/translation
in another language → actual provider/generation failure → follow-up without losing the target,
and separately a failed correction → explicit restatement/retry. All substantive security
output must use verified current citations; missing fresh support should abstain/qualify.
No live inference, commits or pushes; no overall advisor-quality/production-readiness claim.


### Phase 6.5 development diagnostics / two-call resource investigation — 2026-11-30

Repeated manual 429/502 reports lack retained content-free per-call evidence. Added
one local terminal development_inference record per worker turn through existing
provider/diagnostic hooks. Fixed purpose/index, dispatch flag, actual provider status/finish reason,
validated usage and turn totals, bounded numeric quota headers, call/worker durations
and sanitized generation/verification codes are recorded; no input/output/source/PII/
credential/raw exception/identifier content or arbitrary headers. Missing usage remains
null. A provider 200 followed by verification rejection is distinguishable from a failed
provider call. A cached cooldown produces dispatch false/status null. No log file/debug
endpoint, additional inference, new persistence or changed security gate.

Confirmed by code and mocked API regression: explicit retry of a failed second call
repeats routing; routing → RAG 429 → routing → RAG success uses four requests. The
first routing used 150 synthetic reported tokens in that fixture. This is not a live
measurement. No resumed-stage cache/server-state or automatic retry was introduced.

Pinned-tokenizer/pure-SDK offline sizing with no history, not actual provider usage:

| Probe | First/second estimated input | Combined input | Combined completion caps | Combined sizing estimate |
| --- | --- | ---: | ---: | ---: |
| Hi | 705 / 620 | 1,325 | 512 + 128 | 1,965 |
| Capabilities | 710 / 627 | 1,337 | 512 + 128 | 1,977 |
| OWASP source-free RAG base | 708 / 910 | 1,618 | 512 + 2,048 | 4,178 |

The OWASP base deliberately excludes source passages and is not an executable grounded
answer/preflight approval; real RAG adds selected evidence. These figures demonstrate
substantial two-call prompt/schema overhead for simple turns. Completion caps are not
consumed tokens; hidden framing/cache and actual responses can differ. No live latency,
throughput or quota-bucket cause is inferred. Groq request headers refer to RPD, token
headers TPM; other limits can still cause 429 without these balances being zero.

Confirmed numeric cooldown now displays a countdown, blocks send/retry and survives
chat reset; expiry sends nothing. Missing/invalid timing does not invent a delay.
Existing backend monotonic cooldown is authoritative. Architecture/model/quota/corpus/
retrieval/security controls are unchanged; no optimization cycle or new usage limit.

**257 focused backend checks passed across runs** (235 unit/mock/provider/security and 22 disposable
PostgreSQL API integration); **67 frontend tests and TypeScript/build passed**. Diagnostic
privacy, stage/usage/status/header parsing, first/second failure, application rejection,
scope isolation, explicit full retry and cooldown/no-auto-retry behavior are covered.
Historical evaluation/frozen benchmark/raw artifacts unchanged. No live inference,
commit or push. Next authorized manual requests can supply actual diagnostic metadata;
these changes do not establish live quality acceptance or resolve an unknown past cause.
