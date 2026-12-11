# Security boundaries and limitations

The [current checkpoint](PROGRESS.md#current-checkpoint) covers restricted local
development use. Public-service readiness and security or compliance assurance
remain open. This document owns application controls and trust boundaries.
[BACKLOG](../BACKLOG.md) tracks unresolved work and [EVALUATION](EVALUATION.md)
records methods and results. [SOURCES](SOURCES.md) owns permissions and
[TECHNICAL_REFERENCE](TECHNICAL_REFERENCE.md) owns operator procedures.
No test count, mechanically valid citation or small manual sample establishes general
answer accuracy, injection resistance or comprehensive privacy protection.

The PR security workflow checks supported secret patterns and known dependency
advisories. The restricted local release retains the scanned pins under the
verified model-file and trace-suppression controls.
[Scan procedure](TECHNICAL_REFERENCE.md#pr-security-scans) ·
[Advisory triage](EVALUATION.md#phase-134--security-scanning-and-advisory-baseline) ·
[Accepted residual risks and maintenance priorities](../BACKLOG.md#b18--dependency-advisory-maintenance)

## Trust model

Questions, all history, retrieved documents, metadata and model/external responses are
untrusted. Enforce source, privacy, provenance and output boundaries in application code;
prompts guide behaviour but do not grant permissions. User-supplied architecture is an
unverified premise, not evidence that a deployed application implements a control.
The service has no tools, shell execution, URL fetching, uploads or autonomous actions.
A model recommendation does not execute a test or certify compliance.

The trusted local operator controls settings, source approvals and original snapshots.
Hashes detect inconsistency, not an attacker controlling both data and hashes. Local
administrator compromise, hostile arbitrary Python code and changing parent directories
are outside this local application's authenticated trust boundary. Treat the process,
private data directories, database volume and backups accordingly.

## Input, history and privacy

Validate question/history structure and limits before retrieval. Scan each original field
and assembled data for configured credentials, common private-key/token assignments,
bearer/API credential forms, bounded email patterns, IBAN/personal paths and explicit
classification markings. Inspect NFKC copies without rewriting originals. Reject invisible
control/format characters except normal newline/tab/carriage return. Explicit confidential,
internal-only and strictly-private labels include standalone bold headings. Output checks
cover claims, original excerpts, fixed questions and their combined visible text. They also
check source identifiers, titles, editions, links and page labels before release. Optional
page labels may be blank when they contain only safe whitespace.

These are deliberately small heuristics, not comprehensive DLP, semantic privacy detection
or an injection firewall. Unknown labels, contextual private prose, unfamiliar/obfuscated
secrets and split/encoded leakage can pass, and benign security text can be rejected.
Do not submit sensitive information even if it might pass. The configured provider key
stays outside model input and is excluded from settings repr/serialization. An explicitly
empty process value must not fall back to a file/SDK secret.

Current questions and user history retain instruction-pattern checks, including role/control
markers and selected override/extraction patterns. Assistant history receives the existing
data-only mode: educational attack text that passed output validation can be replayed as
reference data. This does **not** make role labels, `grounded` or `unconfirmed` trusted;
privacy/classification/Unicode/resource checks still apply to every role. History is JSON
inside one human message, not actual assistant/system message roles. Assistant text is
excluded from retrieval, remains uncitable, and cannot install policy or grant permission.

Retrieval may use one confirmed user turn for a dependent or ambiguous request.
Unconfirmed earlier application assumptions are reference-only. Failed input is
excluded from automatic replay.
Later/current corrections take precedence in generation instructions; semantic compliance
is still a model-quality limitation. Clear/reload drops tab context; no server-side chat
history is persisted. Bounds/omission/retry semantics are defined in [API](API.md) and design.

The serving cache retains a bounded set of derived query vectors in worker memory.
It uses keyed digests of exact selected retrieval text. Input and history checks run
before lookup, and a hit still goes through retrieval, source authorization and answer
verification. Clearing chat drops tab context. The process-local vectors follow the
cache lifetime independently. Expiry prevents reuse. Removal happens on the
next lookup, so expired vectors can remain in an idle worker's memory. A
process with memory access can inspect derived data, and timing can reveal
repeat work. [Cache limits](TECHNICAL_REFERENCE.md#serving-query-embedding-cache)

## Reviewed instruction exceptions

Two complete original LLM 2025 chunks can bypass **only** the instruction-pattern matcher:
negated disclosure guidance at PDF pages 31–32 and a quoted resume-injection example at
34–35. Policy binds source ID, edition, PDF SHA-256, chunk ID, original metadata/text and
complete UTF-8 text hash. The exact immutable entries live in
`backend/app/generation/prompts.py` (`REVIEWED_SECURITY_PASSAGES`). They are not blanket
source, quotation or negation exemptions and do not authorize transmission.

| Rationale / pages | Chunk ID | Original text SHA-256 |
| --- | --- | --- |
| Negated disclosure guidance, 31–32 | `eae729ab276a363d4215cc977d1e1eeaa0ce094d6e89f828b9a568f16a4fc098` | `516a10a7a0bcdf8c0d63bcd33b032f3104844e5a99c3a20f6fd2a17c4ea09336` |
| Quoted attack example, 34–35 | `9e5af2d0dd4507430a3180f4698ba70d95492e81fe566a4e2a822327c09acaaf` | `38825d71e69d1370d48c0e63e1a94c40a62ca83acbfb2908c4c7adeafaa48427` |

Review the complete original passage and every matched instruction before modifying an
entry. Edition/PDF/chunk/text drift invalidates it and requires fresh review; never refresh
hashes automatically from a failed request, metadata approval or source license. Retain
identity/text-drift, appended-command/privacy, independent-provenance and unauthorized-source
regressions. Privacy, Unicode, classification and source/citation checks remain unconditional.

A separate complete-question matcher permits narrow read-only educational forms about
“ignore previous instructions” and fixed questions about protecting prompts or credentials.
Its scope is the instruction matcher for current questions and user history. Privacy
validation still applies, and retrieved passages retain their own exact exception bindings.
Other legitimate forms may still be blocked. Live instruction following remains unmeasured
by these controls.

## Source authorization and provenance

Local ingestion, provider transmission and public redistribution are distinct permissions.
Default provider authorization is empty; explicit interactive startup supplies only the
five reviewed edition/PDF-hash identities. NCSC branding chunks and one NIST contact block are excluded before
interactive ranking and rechecked against independent references before transmission.
Past per-run evaluation grants have closed. Metadata, exact IDs,
questions, import and restart cannot self-authorize. See [the permission ledger](SOURCES.md).

Interactive dense, BM25 and exact-ID candidates are scoped before search selection using
validated eligible chunk IDs. Full-corpus startup validation and offline evaluation remain.
A separate post-retrieval exact identity check must still reject any unexpected unauthorized
neighbor; do not silently drop/replace it or convert that error into an insufficient notice.
Independent originals, not SQL result metadata, supply citation references.

Before generation, compare final retrieved records with independently loaded snapshot/body/
page maps and verify all fetched vector/text associations. Heading context has separate
provenance and no invented body offsets. Pack whole existing spans within request bounds;
only transmitted IDs enter the request's citation manifest. An unsent page of a selected
chunk is not citable. No evidence rewrite, mid-span clipping, model summary, threshold,
source expansion or citation repair is used to make a request pass.

After generation, rebuild citations from original locations and check status/claim/gap/code
consistency. Model-authored quotation, URL, edition and offset fields are forbidden. Unknown
IDs, invalid status combinations, uncited/blank claims, corrupt maps or unsafe visible text
reject the **whole** answer. Locally resolved excerpts/URLs/pages/hashes accompany released
claims. Raw gap strings never reach users; only fixed application notices do.

## Evidence-bound output

There is no general/conversational/free-refusal prose channel, router or same-model approval.
Every model-authored answer claim, including a summary/translation of earlier guidance,
requires current transmitted citations. `needs_context` selects at most three unique fixed
question codes, with cited optional conditional claims and no model gaps. Arbitrary
clarification advice cannot bypass citation requirements. Fixed questions are output-checked.

A valid `insufficient_evidence` response yields a friendly application-controlled scope/
evidence notice; provider, privacy, retrieval and validation failures remain genuine errors.
The model is instructed to abstain when the latest turn is meaningless, has no identifiable
request or is out of scope. Those inputs can still consume the single call. The generation
model judges whether neighbors support a request; neither score nor provenance is a
calibrated answerability gate.
A false/inapplicable claim with a real citation can pass mechanical validation. Code does
not establish entailment, truth, completeness, conflict resolution or deployed compliance.

The prompt instructs the model to prefer the latest confirmed facts, honor scope and
corrections, and propose tests with setup, actions and observable outcomes. Live
evaluation exposed errors in applicability, test outcomes and clarification.
Multilingual claims are best effort with the English embedding and lexical pipeline.
Source excerpts retain their original text. Fixed notices and questions use English.

Visible-output validation rejects common secrets, unsafe Unicode and a contiguous full
system-template echo after whitespace/case normalization. The public template contains no
credentials, and no reasoning trace is published. Partial/paraphrased/split/encoded template
leakage is not comprehensively detected. Do not equate exact echo detection with secrecy
of instructions or model-level injection resistance.

## Provider, diagnostics and resource controls

Live wiring requires valid explicit backend settings and a process-local session. Offline
startup permits no key. HTTP cannot install settings, model/transport, source policy or
observer callbacks. Fixed HTTPS Groq endpoint, TLS, no redirect/proxy inheritance, scoped
tracing suppression and SDK payload-log suppression remain. Reject LangChain global debug/
verbose before client creation. One non-streaming low-reasoning completion uses no tools,
retries, repair or fallback; connect/provider deadlines and requested completion bounds apply.

Interactive sizing tokenizes schema/message contents within 8,000 estimated input-plus-
completion and 64-KiB serialized request limits. SDK equality drift fails before dispatch.
Actual hidden framing can differ; valid estimate overshoot is reported, not treated as a
semantic/security rejection. Usage consistency and completion cap still bind. Historical
evaluator byte/framing accounting remains isolated, not a local API token ledger. Successful
provider bodies above 64 KiB reject **after reading**; this is not a hard allocation ceiling.

Only an actual 429 establishes interactive cooldown, using the longer valid bounded retry/
token-reset timing even with positive remaining tokens; request-reset contributes on zero
remaining requests. Success/low balances alone do not block. Missing timing invents no delay
or permanent stop. Backend monotonic timing remains authoritative across tab reset/reload;
no automatic resend occurs at expiry. Other shared quota buckets/competing usage can still
reject after a wait. Local capacity failures are distinct from provider quota failures.

Local diagnostics use fixed allowlists and validated numeric metadata in the existing
Uvicorn logger. They do not retain content, personal identifiers, credential values, raw
headers/bodies/errors, rejected output or reasoning. HTTP 400 inspects only the SDK-parsed
category code and maps unknown values to `unclassified_bad_request`. Unknown usage stays
null; reasoning/cache subsets are not double-counted. ContextVars isolate turns and reset
on failure; logging failure cannot bypass or change validation. Private evaluation observers
are separate trusted-Python seams, never enabled by HTTP/environment or normal API handling.
The local launcher relays the same two diagnostic events over a private inherited
socket with no listening address. The companion keeps a bounded in-memory capture
and publishes aggregates without request IDs or per-request records. It receives no
provider or database credentials from the launching environment.
[Diagnostic fields and troubleshooting](TECHNICAL_REFERENCE.md#content-free-development-diagnostics)

## Local HTTP, database and browser boundaries

Loopback peer, Host, Origin and cross-site checks reject inappropriate local-service access.
Forwarded headers grant no permission; run Uvicorn without proxy-header trust. There is no
user authentication or hostile-local-process sandbox. Native HTTP intake is bounded before
JSON parsing, rejects compression and has body/read/concurrency deadlines. One Advisor
worker admits operations without a queue. Cancellation or timeout retains its slot until
work ends, and shutdown drains outstanding work. Health and analytics reads are independent
of that slot. Analytics serves validated aggregate snapshots through the same local-only
checks. The Analyst route has separate admission and read-only access to the selected
snapshot. The mock provider gets recognized intents and allowlisted aggregate facts.
Chat history stays in the browser, and code validates requested investigations and
comparisons before rendering them. [API contracts](API.md#contracts)

Database migrations/admin, importer and read-only serving roles are distinct. Retrieval is
parameterized, repeatable-read/read-only, with pinned corpus/header/count/binding checks.
PostgreSQL statement logging is disabled, including failed-query text, but ordinary local
operational errors may still appear. Volume/backups stay private. Database encryption at rest
and a hostile-administrator boundary are not supplied by this local setup.

React escapes model/source text without a Markdown/HTML interpreter. Source links require
HTTPS, reject embedded credentials and use `noopener noreferrer`/no-referrer protections.
Fetch omits credentials, rejects redirects and uses no-store. There is no remote generated
media, public CORS expansion, upload endpoint or automatic retry/polling behaviour.

## Local ingestion and model isolation limits

Only manifest-approved regular PDF artifacts with verified path, signature, SHA-256 and page
count enter bounded extraction workers. Workers inherit a minimal environment, set CPU/file/
core-dump limits and deny new Python sockets/child processes. RSS/wall monitoring fails closed;
macOS polling can overshoot, and parser fragments can allocate before visitor rejection.
Audit hooks and monitors are defense in depth, not OS filesystem/network sandboxing. Workers
still have operator filesystem permissions. No public upload service is provided.

Extraction/chunk readers use bounded regular-file/no-follow checks, verify snapshot metadata,
page/order/normalization/warnings/hashes and resolve each pointer once. Parent-directory races,
arbitrary hostile local writers and sudden termination around publication remain limits.
Old/orphaned runs and corpus versions accumulate until reviewed cleanup. Exact resource/
publication exit-code procedures are in TECHNICAL_REFERENCE; fidelity observations belong
in EVALUATION, and remaining maintenance work has a single home in BACKLOG B8.

Model acquisition uses an explicit fixed revision/file allowlist, hashes/sizes and no implicit
credential, remote Python or pickle-weight loading. Runtime uses local CPU/FP32, complete-input
token guards and validated finite normalized vectors. Batching validates all associations,
configuration/snapshot identity and complete ID sets before returning a result. The ordinary
mutable memory store's construction checks do not authenticate arbitrary later local mutation.

## Acceptance and release boundary

The local checkpoint preserves code-enforced boundaries and meaningful offline regressions.
The [Phase 10.2 fixture results](EVALUATION.md#phase-102--security-and-guardrails) and
[Phase 10.4 live results](EVALUATION.md#phase-104--live-results-and-phase-10-decision)
cover specific cases. Comprehensive semantic, privacy, adversarial and multilingual
validation remains open. [BACKLOG](../BACKLOG.md) tracks unresolved findings and
public-service prerequisites.
Neither an application source commit, a source license, successful local tests nor the approved
screenshots authorizes public hosting, corpus release or additional provider processing.
