# Controlled private local inference

The user authorized private interactive processing on 2026-11-29: nonsensitive
questions and selected excerpts from the three exact reviewed OWASP PDFs, using
the previously confirmed Global ZDR Groq organization. Implementation passed final local MVP review. The user reported three successful
manual live smoke tests; the final review made no additional provider requests. Inference is **disabled by
default**. This authorization is not public deployment, corpus redistribution,
training/fine-tuning or permission to send sensitive information.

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
may be omitted and combined token limits may reject long contexts. All included
history is untrusted and privacy-checked; prior answers are not source evidence.
Keep previous turns nonsensitive as well. Readiness reports the startup opt-in,
not available quota, provider reachability, answer correctness or source clearance
for every possible retrieved result.

To disable: set `LOCAL_LIVE_INFERENCE_ENABLED="false"` (or remove the setting), stop
and restart the backend, then check the connection again. Changing a file or
clearing the chat does not change the running backend's policy/session.

## Admission and failures

- At most one active RAG operation, no work queue and no automatic retries, repair,
  fallback or additional model calls. Client cancellation does not release the
  server's slot before actual work finishes.
- At least **65 seconds between dispatch attempts**, enforced by a monotonic clock
  immediately after actual serialized-request budget validation. Privacy, source,
  provenance or budget rejection before dispatch consumes no attempt. HTTP errors,
  disconnects, timeouts and rejected provider answers consume an attempt once
  dispatched; the allowance is not refunded.
- **20 attempts per backend process/session.** Exhaustion returns HTTP 429
  `generation_session_exhausted`. A deliberate backend restart starts a new local
  session, but does not reset Groq's organization quotas; review usage before
  starting another session. Clearing/reloading the frontend resets no limits.
- Longer numeric `Retry-After` and insufficient-remaining-token/request reset
  headers extend the cooldown. Unusable quota data or a 429 without usable reset
  information pauses the session until operator review/restart. No polling,
  sleeping request queue or automatic retry occurs. `generation_rate_limited`
  returns HTTP 429 with a sanitized numeric `Retry-After` when a deadline is known.
  The UI shows the wait and requires an explicit manual retry.
- Keep the existing maximum reservations: **5,500 input**, **2,048 completion**,
  **7,548 total tokens**, and **65,536 serialized bytes**, with pinned tokenizer,
  schema/overhead charge, framing allowance and provider-usage checks. No evidence
  truncation, neighbor replacement or budget increases. Twenty maximum reservations
  total 150,960 tokens, but this is not a daily quota guarantee: other sessions,
  clients, organizations' actual limits and provider counting can differ.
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
