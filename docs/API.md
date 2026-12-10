# Local RAG API

The API reuses the accepted database retriever and RAG pipeline. There is no
authentication, server-side conversation history or upload endpoint. A local React frontend uses these endpoints.
Live inference defaults disabled and source-transmission authorization empty.
Explicit private interactive opt-in is documented in [private inference](TECHNICAL_REFERENCE.md#private-interactive-inference).
Requests cannot enable transmission, set policy or install a mock transport.

## Setup and lifecycle

Complete [first-time preparation](TECHNICAL_REFERENCE.md#first-time-corpus-and-asset-preparation)
and [database setup](TECHNICAL_REFERENCE.md#database-setup), then start the application
from the README. Preserve backend-only credentials; no Groq key is needed while offline.
Private enable/disable/restart procedures are in the [operator handbook](TECHNICAL_REFERENCE.md#private-interactive-inference),
with exact permissions in [SOURCES](SOURCES.md).

Startup initializes/reuses one model, generation tokenizer, read-only retriever and
independent original references. Offline startup uses the full corpus. Interactive
opt-in filters search to the approved source scope. Startup never acquires assets,
migrates, imports or generates document vectors. Dependency failure requires configuration
or data correction and a restart;
requests never auto-reload/reconnect. Stop with Ctrl+C to drain active work and close resources.
Readiness does not contact Groq or authenticate credentials. [Design](SYSTEM_DESIGN.md) and
[security boundaries](SECURITY.md) define the local trust scope.

## Contracts

Complete strict models are available in [OpenAPI](http://127.0.0.1:8000/openapi.json)
and [interactive documentation](http://127.0.0.1:8000/docs).

| Endpoint | Success | Meaning |
| --- | --- | --- |
| `GET /health` | `200 {"status":"ok"}` | Process health, independent of shared resources |
| `GET /ready` | `200 {"status":"ready","generation_enabled":false}` by default | Initialized local resources and pinned-corpus header/count consistency. `generation_enabled` is `true` after enabled startup. |
| `GET /api/v1/analytics` | `200` with `schema_version: 1` and cohort snapshots | Loopback, no-store aggregate reads independent of Advisor readiness and the RAG worker |
| `POST /api/v1/analytics/analyst` | `200` with a snapshot-bound analysis or a fixed unavailable status | One read-only turn for the selected analytics cohort |
| `POST /api/v1/questions` | `200` verified answer object | Stateless question with optional bounded context; answered, partial, insufficient-evidence or needs-context status |

Readiness invokes neither embedding inference nor Groq. It uses resident validated
assets/references and checks the database; it does not rehash every file/vector per
probe or certify transmission permission, answer quality or provider availability.
It returns `503 service_busy` while shared resources are occupied, or
`503 dependencies_unavailable` after a missing/inconsistent dependency.

Analytics returns a fixed entry per cohort with `available`, `missing` or
`invalid` status. Available entries contain a validated aggregate snapshot
and its content revision.
The existing loopback, Host and Origin checks apply. The GET has no file
selector, database or provider operation. [Analytics runbook](TECHNICAL_REFERENCE.md#analytics-dashboard)

The Analyst POST accepts only `cohort`, the displayed `revision` and a
`question` of up to 512 characters. Shared intake enforces 4 KiB before JSON
parsing. One Analyst turn is admitted at a time, independently of Advisor
admission. Deterministic analysis has a two-second deadline. The response
includes the bound cohort and revision, the capture window when known,
measurements with sample counts, the analysis mode and supported checks.
Missing, invalid or changed snapshots and unrecognized questions return
fixed statuses. A trusted mock can exercise the AI path with a 12-second
deadline and deterministic fallback. Normal startup uses deterministic mode.

Question input is UTF-8 `application/json`, with a required question and optional history:

```sh
curl -i http://127.0.0.1:8000/api/v1/questions \
  -H 'Content-Type: application/json' \
  --data '{"question":"How can I restrict tool permissions?"}'
```

`question` is a nonblank string, at most 8,192 Unicode code points. `history` defaults
to `[]` and accepts at most 20 objects containing `role` (`user` or `assistant`)
and nonblank `text` (at most 8,192 code points per turn, 12,000 across history).
Optional strict boolean hints `grounded` and `unconfirmed` default false. They are
untrusted context metadata, not citations, source authorization or verified facts.
For example, `{"question":"How should I test that boundary?","history":[{"role":"user","text":"Our agent can create tickets, but cannot deploy."}]}`.
Unknown fields/roles, non-string values and query parameters are rejected. Original
included text is preserved. A question containing only Unicode punctuation and whitespace
returns HTTP 422 `invalid_request` before retrieval or dispatch. The 512-token BGE limit
includes the query instruction, current question and any selected prior user turn.
Retrieval appends at most one confirmed user turn when it detects a follow-up cue and
the complete query fits. The current question alone must fit the limit. Assistant and
unconfirmed user text are excluded from search. No session ID, evidence, model,
source-permission or retrieval-tuning fields are accepted.

With the default disabled configuration, real-corpus calls return
`503 {"error":{"code":"generation_not_enabled"}}`, even with local readiness:
credentials alone cannot enable live generation or authorize sources. Explicit backend
startup opt-in selects only the five separately approved exact source tuples; see
[interactive local setup](TECHNICAL_REFERENCE.md#private-interactive-inference). Synthetic
success tests use trusted Python loader seams and HTTPX MockTransport only.

Successful responses contain `status`, `claims`, `clarifications`, `notice`, `generation`,
`evidence_limited`:

- `status`: `answered`, `partial`, `insufficient_evidence` or `needs_context`.
- `claims`: verified text and locally resolved passage citations; empty on
  insufficient evidence. Citations include original excerpts, source/edition/URL/PDF
  identity, PDF pages/labels and half-open normalized-page character spans.
- `clarifications`: empty except for `needs_context`, which requires one to three
  unique codes: `architecture`, `capabilities`, `data`, `access`, `reference`. The UI
  maps these to fixed application-authored questions; arbitrary model questions/advice
  cannot bypass claim citations. `needs_context` may include cited conditional claims,
  has no model gaps and means missing application context, not missing source evidence.
- `evidence_limited`: true when original passages were omitted to fit the turn budget;
  the UI displays a fixed coverage notice. This is not an accuracy/confidence score.
- `notice`: null for answered/needs-context, otherwise fixed application text. Insufficient
  evidence uses: “I answer AI security questions using the available sources. These sources
  do not provide enough evidence for this request. Try asking about a security risk,
  framework or control.” Raw model gap strings are never displayed.
- `generation`: numeric `usage`, request `budget`, `provider_ms` and `model_calls: 1`.
  Unknown usage remains null; no raw reasoning or provider response is exposed.
  There is no `conversation` response field or uncited generation channel.

Nested response schemas forbid unknown fields. Invalid structure, provenance,
citations or unsafe output reject the whole answer before release, with no partial
claims, repair or retries. Citation provenance does not prove semantic support;
the [documented heuristic/semantic limitations](SECURITY.md) remain. Open work belongs
in [BACKLOG](../BACKLOG.md), not the response contract.

## Bounds and errors

Question bodies are capped at **65,536 bytes before JSON parsing**, using declared
length and actual ASGI chunks, including absent/misleading length headers.
Compressed bodies are rejected. Body reading has a **five-second** deadline and
at most **four question requests** can occupy the body/handler boundary. This
bounds application buffering, not upstream server/socket allocation.

One dedicated thread runs initialization and complete RAG operations away from
the HTTP event loop. One shared operation is admitted; excess questions get `503`
immediately, without a waiting work queue. Readiness shares the slot; health does
not. Cancellation or caller timeout retains the slot until the actual work finishes.

Database connections use `rag_reader`, default read-only transactions, five-second
connect/statement timeouts and a one-second lock timeout. Caller waiting is capped
at **65 seconds** for questions and **12 seconds** for readiness. This does not kill
native embedding work; shutdown drains it safely. Existing provider limits remain
five-second connect / 45-second total, bounded tokens/bytes and zero retries.
Interactive use has no local token ledger, 20-call lifetime cap or fixed dispatch gap.
Only an actual Groq 429 establishes a provider cooldown; valid bounded retry/reset
headers determine its duration. Missing quota headers never force a process restart.
Question preflight returns an active cooldown before retrieval and packing, after
input and readiness validation. Final admission is checked again before SDK dispatch.
Each call is independently sized to 8,000 estimated input-plus-completion tokens and
64 KiB. Tokenized schema overhead replaces byte charging/1,024 framing in interactive
estimates. Actual usage remains validated/reported but need not equal or fall below the estimate.
Configured completion stays at most 2,048 for the single evidence call. Historical evaluation
budgets/pacing stay isolated. No queued waiting or automatic retries. Shared Groq quotas
remain authoritative and can reject a request. The 65-second deadline covers the full pipeline.
See [operator setup](TECHNICAL_REFERENCE.md#private-interactive-inference) for enable/disable/restart steps and source/license scope.


Development diagnostics use the backend terminal logger. A server-generated ID
correlates the terminal HTTP outcome with the worker's stage, dispatch, usage and
verification record. The API response keeps its existing schema and headers.
Unknown usage stays null. See [operator details](TECHNICAL_REFERENCE.md#content-free-development-diagnostics).
An admitted manual retry repeats retrieval and the single evidence call.
