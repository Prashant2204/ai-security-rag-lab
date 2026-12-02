# Controlled private local inference

The user authorized private interactive processing on 2026-11-29: nonsensitive
questions and selected excerpts from the three exact reviewed OWASP PDFs, using
the previously confirmed Global ZDR Groq organization. Implementation passed final local MVP review. The user reported three successful
manual live smoke tests; the final review made no additional provider requests. Inference is **disabled by
default**. This authorization is not public deployment, corpus redistribution,
training/fine-tuning or permission to send sensitive information.

The Phase 7.1 NCSC/NIST corpus expansion authorizes local processing only. Neither
new source is in the private provider allowlist. Interactive retrieval excludes them
before candidate selection; offline evaluation retains them. The independent outbound
authorization check still fails closed. Importing or restarting grants no source permissions. No live inference was performed for this pilot.

## Enable and restart for manual testing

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
selects the fixed reviewed tuples below; requests cannot add sources or policy.

Stop existing backend and Vite processes with Ctrl+C, then start from the repository
root in separate terminals. Do not use reload mode, multiple workers, public binds,
tunnels or a public reverse proxy.

Database:

```sh
docker compose --env-file backend/.env up -d --wait db
```

Backend:

```sh
cd backend
# Let the reviewed backend .env values take effect; preserve the existing key.
unset LOCAL_LIVE_INFERENCE_ENABLED GROQ_MODEL GROQ_MAX_COMPLETION_TOKENS
.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 1 --limit-concurrency 8 --no-access-log --no-proxy-headers
```

Frontend:

```sh
cd frontend
npm run dev
```

Open [the local interface](http://127.0.0.1:5173), reload the tab and select
**Check connection** if needed. Expect **Local resources ready** and **Local live
inference is enabled**. Neither startup nor readiness invokes Groq. Submit only
nonsensitive questions, one at a time. Phase 6.3 includes bounded recent user/assistant
text from this tab with follow-ups; clear/reload removes it. Older/oversized messages
may be omitted, with counts shown; per-request token/body sizing can still reject long contexts. All included
history is untrusted and privacy-checked; prior answers are not source evidence.
Keep previous turns nonsensitive as well. Readiness reports the startup opt-in,
not available quota, provider reachability, answer correctness or source clearance
for every possible retrieved result.

To disable: set `LOCAL_LIVE_INFERENCE_ENABLED="false"` (or remove the setting), stop
and restart the backend, then check the connection again. Changing a file or
clearing the chat does not change the running backend's policy/session.

## Admission and failures

Interactive use relies on the maintainer-confirmed Groq organization limits:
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
an earlier Groq rejection. `Retry-After` is returned only when known. Local worker/body
capacity uses **503 `service_busy`**, input/body sizing uses **422/413**, and timeouts
use **504/408**. None is presented as Groq quota exhaustion. The SDK still has zero
retries; cancellation retains the single active worker until actual work ends.

### Content-free development diagnostics

Restart the backend after code changes. In its normal Uvicorn INFO terminal output,
look for **`development_inference`** after each question finishes or fails. No extra
flag, endpoint, provider call or log file is added. Each record contains:

- Call index/purpose (`rag_generation`), whether
  HTTP dispatch occurred, provider status/allowlisted finish reason and stage duration in milliseconds.
- Validated provider prompt/completion/total counts, optional reasoning/cache counts,
  and per-turn totals. Missing/invalid/unreported counts remain null, never zero.
  Reasoning is included in completion, not added to total a second time.
- Only allowlisted quota headers, parsed as numbers: limit/remaining/reset for requests
  and tokens plus Retry-After. Reset/retry durations are seconds; absent fields are
  omitted and malformed values are null. No raw header strings or request IDs.
- Failed call index, last call index, fixed failure code and existing private citation/
  answer rejection codes. Output failures use `output_sensitive_data`,
  `output_unsafe_unicode`, `output_invalid_text`, `output_instruction_disclosure` or
  `output_validation_internal_error` in `answer_failure_reason`; no field/value is retained. A provider 200 followed by application rejection is distinct
  from a failed model call. A cached cooldown block has no provider status and dispatch
  false. Timing includes preflight/SDK parsing; it is not server compute time.
- HTTP 400 adds a per-call `provider_error_category`: exact `json_validate_failed`,
  `tool_use_failed` or `context_length_exceeded`, otherwise `unclassified_bad_request`.
  Other calls retain null. Only the SDK's parsed `error.code` is inspected; messages,
  failed generations, raw bodies and arbitrary codes are never copied into diagnostics.
  This field does not change public errors or retries and cannot diagnose older logs.

No prompt, question/history, passage, generated/rejected response, reasoning text,
credential, personal data or raw exception is logged. Metadata is scoped to the worker
turn; logging failure cannot change the answer/security outcome. The app creates no
log files; operator terminal capture may retain these numeric records. Existing raw
trusted evaluation observation is separate and is never connected to this logger.

[Groq documents](https://console.groq.com/docs/rate-limits) request headers as **RPD**,
token headers as **TPM**. They do not expose every bucket (e.g. RPM/TPD remaining).
Unknown usage on a rejected/transport-failed call cannot establish actual token cost.
A completed worker record is not proof the caller received it after an API timeout.

A confirmed numeric Retry-After now displays a live countdown and disables send/retry
until expiry, including after clearing chat. Expiry sends nothing automatically. No
usable timing means no invented delay. Backend monotonic cooldown remains authoritative
across tabs/reloads. Retry is a new retrieval and single-call RAG turn, spending additional
quota. No resume/cache was added.

### Usage restriction audit — current interactive policy

| Restriction | Previous | Current | Classification / reason |
| --- | --- | --- | --- |
| Interactive lifetime limit | 20 provider calls / restart required | Removed | Arbitrary application limit, not Groq quota |
| Local rolling token ledger | 7,548 reserved tokens / 65 seconds, reconciled on success | Removed, including receipts/refunds | Duplicated and incomplete organization quota enforcement |
| Cooldowns | Low successful-response balances and synthetic window could block; unknown data could stop process | Only actual 429-derived bounded cooldown | Groq restriction; no invented wait or restart |
| TPM safety deduction | 452 tokens below confirmed 8,000 | Removed | Arbitrary quota headroom |
| Schema/framing accounting | One token/overhead byte plus 1,024 framing per call | Tokenize messages and overhead; no fabricated framing charge | Sizing estimate, not guaranteed provider count or rate ledger |
| Per-call input/total sizing | 5,500 input / 7,548 total reserved | At most 8,000 estimated input + requested completion | Avoid predictably oversized single requests under confirmed TPM; not a model context-window claim |
| Combined two-call quota | 7,548 tokens, 64 KiB, configured shared completion | Removed | Single request sizing; no aggregate turn accounting or local minute/day admission |
| Model calls per turn | At most two | One evidence call | Router/general/free-refusal paths removed; no repair/agent loop |
| Completion | Configured 1–2,048, evidence capped at 1,024; draft 256/review 128 | Configured 1–2,048 for the single evidence call | Resource/output bounds, not Groq maximum output; small structured-stage caps limit cost |
| Question | 4,096 code points | 8,192 code points | Bounded input/privacy processing, twofold increase |
| History | Two exchanges / four turns, 1,500 each / 3,000 total code points | Ten exchanges / 20 turns, 8,192 each / 12,000 total | Bounded recent memory and repeated transmission cost, no conversation-lifetime limit |
| Conversation | Historical generated draft/review, then fixed codes | Removed uncited channel | [Evidence-bound output](SECURITY_AND_EVALUATION.md#evidence-bound-output--phase-75) |
| HTTP question body | 8 KiB | 64 KiB | Pre-parse allocation/UTF-8 bound, including malicious lengths/streaming |
| Provider request/response | 64 KiB each | Retained per call | Bounded serialization/output/privacy work; schema drift independently checked |
| Concurrent operations / intake | One active operation, four body handlers; Uvicorn eight connections | Retained; local busy is 503 | Protect local embedding/DB/memory and avoid duplicate dispatch; not rate quota |
| Deadlines | Body 5s, connect 5s, model 45s, whole question 65s, readiness 12s | Retained | Bound hung work and connections, not an artificial cooldown |
| Frontend duplicate sends/retry | Disable duplicate sends; explicit retry only | Retained | Avoid accidental charges and repeated operations; no automatic polling/wait/retry |
| Embedding query | 512 BGE tokens incl. instruction, concise 512-character generated search hint | Retained | Existing embedding model capacity and bounded query; not question length |
| Privacy/source/citation/local access | Fail closed before transmission/release | Retained | Security, independent of usage quota |

Per-call input sizing is **8,000 minus requested completion**, not 8,000 input plus
completion. Actual hidden prompt framing can differ; valid provider usage above the
estimate is recorded, not rejected as an invalid answer. Invalid/inconsistent usage
and completion exceeding the requested cap still reject. Missing usage stays unknown,
never zero. Original `generation.budget` field names remain for API compatibility;
interactive values are estimates, not worst-case quota reservations. Both calls count
as real requests/tokens; a complete turn can use up to 16,000 estimated tokens across
two separate requests and can hit actual shared Groq quota on its second request.
No guarantee of uninterrupted conversation or increased organization quota is implied.

Controlled evaluation remains explicitly separate: default trusted Python evaluation
sessions retain their historical 65-second pacing, 20-attempt authorized scope and
5,500/7,548 byte-charged/framing budgets. They are never selected by HTTP input or
interactive startup. Frozen benchmark, labels, raw artifacts and past measurements
are not recalculated. These evaluation safeguards are not interactive session limits.

- HTTP 403 `local_access_only` rejects non-loopback peers, unexpected Host/Origin
  headers and browser cross-site requests before body processing. Allowed browser
  origins/hosts use HTTP loopback (`127.0.0.1`, `localhost`, `[::1]`) on ports 5173,
  4173 or 8000. Forwarded headers do not grant access; run Uvicorn with
  `--no-proxy-headers`. There is no authentication or hostile-local-process sandbox.

## Exact source and license scope

Startup enables only these immutable `(source_id, edition, PDF SHA-256)` tuples:

| Source ID | Edition | Original PDF SHA-256 |
| --- | --- | --- |
| `owasp-llm-top10` | `2025` | `eee39216f0e6750fe08f11d17beb1b7e132557db3ed87dcd389cd3d035c4a4c1` |
| `owasp-aisvs` | `1.01` | `4fe4d0189e2603f29fb0edfb4889aca9636134398abf1aa57b587fb630fcce43` |
| `owasp-agentic-top10` | `2026` | `a2db94cd00b08e0b3a5e5b619afe024bdbcd74503111085705e4f3dd886fcb5c` |

The default source policy stays empty. New editions, changed PDFs and metadata
approval flags cannot authorize themselves. Existing privacy/instruction heuristics,
two narrowly pinned reviewed-passage exceptions, lossless top-five evidence,
independent original-reference provenance checks, passage-ID citation verification
and all-or-nothing safe output remain authoritative. Some legitimate questions or
source examples may still be blocked. Detectors are heuristic: do not submit
sensitive data even if it might pass a check. Citation provenance does not establish
semantic support or compliance.

Retain the [Phase 3 license/attribution review](PHASE_3_5_EVALUATION_PLAN.md), original
source notices and [source inventory](../data/sources.json). LLM 2025 credits OWASP
GenAI Security Project and contributors; AISVS 1.01 credits The AISVS Project and
its supplied 2025–2026 copyright; Agentic 2026 credits OWASP GenAI Security Project —
Agentic Security Initiative and contributors. The selected prose is under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Changes are selection,
PDF extraction, normalization and chunking; model answers are not OWASP-authored
and no endorsement is implied. Supplied license/warranty notices remain intact.

The Agentic PDF's attribution guidance names a different asset; the existing ledger
identifies the actual Agentic document and retains that ambiguity. Interactive
private processing extends the previously scoped permission; it does not resolve
that ambiguity for public excerpts. No full-PDF upload, separately licensed assets,
new source downloads, corpus publication or broad public transcript sharing is
approved by this private-inference scope. The maintainer separately approved the
two response screenshots on 2026-11-30 under their [asset-specific license and
attribution notices](TECHNICAL_REFERENCE.md#screenshot-publication-notices); that
exception does not grant wider corpus/transcript redistribution.
External processing and the previously recorded location/prompt-cache caveats
remain accepted within this private scope; Global ZDR is operator-confirmed, not
independently authenticated by the app. See the dated Phase 3 review for evidence.

## Offline regression checks

Use the existing backend environment and already acquired local tokenizer:

```sh
cd backend
RUN_LOCAL_GENERATION_TESTS=1 .venv/bin/python -m pytest tests/test_local_inference.py tests/test_generation_provider.py tests/test_generation_budget.py tests/test_health.py tests/test_api_boundary.py -q
```

`tests/test_api.py` uses the existing disposable-PostgreSQL wrapper in
[DATABASE_SETUP.md](DATABASE_SETUP.md), including opted-in startup with synthetic
sources and mocked HTTP only. No test enables the ignored local environment file.
Frontend checks remain `npm test`, `npm run typecheck` and `npm run build` from
`frontend/`. The question-sending `npm run test:integration` script is only for
**disabled** inference; it verifies readiness's disabled status before proceeding.
Do not run it in an enabled session. Live smoke testing remains an operator action.


Phase 7.5 uses one evidence-bound call after hybrid retrieval; no initial router or
uncited answer channel. [Pipeline](SYSTEM_DESIGN.md#question-answering-pipeline) and
[release contract](SECURITY_AND_EVALUATION.md#evidence-bound-output--phase-75) are authoritative.
Healthy resources, startup opt-in and existing source policy remain required.
Restart the backend after changes; no new live acceptance is claimed.

Security follow-ups and translations are instructed to use fresh evidence/current citations;
semantic relevance and source entailment remain unproven. Generated claims may use the requested
language; citation excerpts remain original text. Successful context survives temporary failures with earlier
application facts explicitly marked unconfirmed. Failed input is never automatically replayed;
current/later restatements take precedence, successful explicit retry resolves its failed
chain, and reset/reload clears context. These hints never grant source permission or relax
privacy. Incomplete model output has a specific safe error; no settings/retry policy changed.

Existing controlled evaluators call the preserved single-call RAG/provider interfaces.
New controlled runs still require explicit scope/quota approval; historical results and
conservative evaluator sizing/pacing are not recalculated by interactive changes.
There is no automatic sleep, retry, repair or inference-enabled fallback in the API.


### Operational checkpoint — 2026-12-01

Keep Groq / `openai/gpt-oss-120b` and the organization limits above. Successful responses
usually finish within a few seconds; frequent waits are associated with provider token
limits and substantial two-call consumption. The [checkpoint record](PROGRESS.md#phase-65-checkpoint-2026-12-01)
owns measured totals and unresolved multilingual/quality incidents. Continue local
development with current controls; no provider exploration, inference optimization or
additional restrictions are initiated. Public-deployment blockers remain in the security document.
