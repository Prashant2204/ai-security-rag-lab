# Local RAG API

The API reuses the accepted database retriever and RAG pipeline. There is no
authentication, server-side conversation history or upload endpoint. Phase 5 adds a local React frontend.
Live inference defaults disabled and source-transmission authorization empty.
Explicit private interactive opt-in is documented in [LOCAL_INFERENCE.md](LOCAL_INFERENCE.md).
Requests cannot enable transmission, set policy or install a mock transport.

## Setup

Complete the ordered [corpus/model/tokenizer preparation](TECHNICAL_REFERENCE.md#first-time-corpus-and-asset-preparation)
and [database setup/import](DATABASE_SETUP.md) first. Preserve the ignored `backend/.env`, including
the reader password and backend-only settings. With inference disabled, `GROQ_API_KEY`
may be absent or empty. Enabling inference requires a nonempty, valid credential
configuration; this is a local syntax/configuration check, not authentication
against Groq or a check of provider availability, quota or account settings.

From the repository root:

```sh
docker compose --env-file backend/.env up -d --wait db
```

From `backend/`, with its virtual environment active:

```sh
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 1 --limit-concurrency 8 --no-access-log --no-proxy-headers
```

Use one process to avoid multiple model copies. Stop with Ctrl+C: active work drains
before the connection/executor close and application model references are released.
Stop Docker separately with `docker compose --env-file backend/.env stop db` from
the root; the volume remains intact. Public deployment is outside this milestone.

Startup validates and reuses one model, generation tokenizer, read-only retriever
and independently loaded citation references. It never downloads, migrates, imports
or generates document embeddings. Failed startup still permits process health once
the startup attempt completes. Dependency failure is sticky: correct configuration/
data and restart. Requests never trigger resource reload/reconnection. Reinitialize
explicitly to switch the pinned corpus or settings; avoid reload mode for measurements.

## Contracts

Complete strict models are available in [OpenAPI](http://127.0.0.1:8000/openapi.json)
and [interactive documentation](http://127.0.0.1:8000/docs).

| Endpoint | Success | Meaning |
| --- | --- | --- |
| `GET /health` | `200 {"status":"ok"}` | Process health, independent of shared resources |
| `GET /ready` | `200 {"status":"ready","generation_enabled":false}` | Initialized local resources and current pinned-corpus header/count consistency |
| `POST /api/v1/questions` | `200` verified answer object | Stateless question with optional bounded context; answered, partial, insufficient-evidence or needs-context status |

Readiness invokes neither embedding inference nor Groq. It uses resident validated
assets/references and checks the database; it does not rehash every file/vector per
probe or certify transmission permission, answer quality or provider availability.
It returns `503 service_busy` while shared resources are occupied, or
`503 dependencies_unavailable` after a missing/inconsistent dependency.

Question input is UTF-8 `application/json`, with a required question and optional history:

```sh
curl -i http://127.0.0.1:8000/api/v1/questions \
  -H 'Content-Type: application/json' \
  --data '{"question":"How can I restrict tool permissions?"}'
```

`question` is a nonblank string, at most 4,096 Unicode code points. `history` defaults
to `[]` and accepts at most four objects containing only `role` (`user` or `assistant`)
and nonblank `text` (at most 1,500 code points per turn, 3,000 across history).
For example, `{"question":"How should I test that boundary?","history":[{"role":"user","text":"Our agent can create tickets, but cannot deploy."}]}`.
Unknown fields/roles, non-string values and query parameters are rejected. Original
included text is preserved; it is not trimmed, redacted or truncated. The unchanged
512-token BGE limit includes its query instruction, prior user text and current
question. Prior assistant text is excluded from that search query. No session ID,
evidence, model, source-permission or retrieval-tuning fields are accepted.

With the default disabled configuration, real-corpus calls return
`503 {"error":{"code":"generation_not_enabled"}}`, even with local readiness:
credentials alone cannot enable live generation or authorize sources. Explicit backend
startup opt-in selects only the three separately approved exact source tuples; see
[interactive local setup](LOCAL_INFERENCE.md). Synthetic
success tests use trusted Python loader seams and HTTPX MockTransport only.

Successful responses contain `status`, `claims`, `clarifications`, `notice` and `generation`:

- `status`: `answered`, `partial`, `insufficient_evidence` or `needs_context`.
- `claims`: verified text and locally resolved passage citations; empty on
  insufficient evidence. Citations include original excerpts, source/edition/URL/PDF
  identity, PDF pages/labels and half-open normalized-page character spans.
- `clarifications`: empty except for `needs_context`, which requires one to three
  unique codes: `architecture`, `capabilities`, `data`, `access`, `reference`. The UI
  maps these to fixed application-authored questions; arbitrary model questions/advice
  cannot bypass claim citations. `needs_context` may include cited conditional claims,
  has no model gaps and means missing application context, not missing source evidence.
- `notice`: null for answered/needs-context, otherwise the existing fixed evidence notice.
- `generation`: strict numeric `usage`, request `budget` and `provider_ms` fields;
  unknown usage counts remain null. No raw reasoning or provider response is exposed.

Nested response schemas forbid unknown fields. Invalid structure, provenance,
citations or unsafe output reject the whole answer before release, with no partial
claims, repair or retries. Citation provenance does not prove semantic support;
existing heuristic/privacy and Phase 7 limitations remain.

## Bounds and errors

Question bodies are capped at **8,192 bytes before JSON parsing**, using declared
length and actual ASGI chunks, including absent/misleading length headers.
Compressed bodies are rejected. Body reading has a **five-second** deadline and
at most **four question requests** can occupy the body/handler boundary. This
bounds application buffering, not upstream server/socket allocation.

One dedicated thread runs initialization and complete RAG operations away from
the HTTP event loop. One shared operation is admitted; excess questions get `429`
immediately, without a waiting work queue. Readiness shares the slot; health does
not. Cancellation or caller timeout retains the slot until the actual work finishes.

Database connections use `rag_reader`, default read-only transactions, five-second
connect/statement timeouts and a one-second lock timeout. Caller waiting is capped
at **65 seconds** for questions and **12 seconds** for readiness. This does not kill
native embedding work; shutdown drains it safely. Existing provider limits remain
five-second connect / 45-second total, bounded tokens/bytes and zero retries.
Opted-in local inference adds a 65-second minimum dispatch interval, a 20-attempt
process/session cap and provider-header cooldowns; no queued waiting or automatic retries.
These local controls cannot establish or reset shared organization quota.

All application errors contain only `{"error":{"code":"fixed_code"}}`:

| HTTP | Codes |
| --- | --- |
| `400` / `422` | `invalid_request` |
| `408` | `request_timeout` during body reading |
| `413` / `415` | `request_body_too_large` / `unsupported_media_type` |
| `422` | `question_rejected`, `question_too_long` |
| `403` | `local_access_only` |
| `429` | `service_busy`, `generation_rate_limited`, `generation_session_exhausted` |
| `502` | `invalid_answer`, `generation_failed` |
| `503` | `dependencies_unavailable`, `generation_not_enabled`; readiness may return `service_busy` |
| `504` | `generation_timeout`, caller `request_timeout` |
| `500` / `404` / `405` | `internal_error` / `not_found` / `method_not_allowed` |

`question_rejected` can refer to question, history or evidence preparation; matched patterns
are not disclosed. Input values, validation locations, SQL, paths, credentials,
rejected output and upstream error details are omitted. Responses use
`Cache-Control: no-store`; questions/answers/history are not automatically persisted.
The application disables Uvicorn access logging to avoid raw URL/query logs; the
recommended command also disables it. Existing tracing/debug protections remain.

## Verification

Use the PostgreSQL test wrapper in [DATABASE_SETUP.md](DATABASE_SETUP.md) with
`tests/test_api.py tests/test_api_boundary.py tests/test_health.py`, or the full suite.
Enable the existing local embedding/tokenizer opt-ins for previously verified assets.
Tests use disposable databases, synthetic sources, real SQL and mocked generation,
including a real offline BGE case. They cover startup/reuse/shutdown, status/citation
contracts, input/output rejection, body streaming/timeouts, admission/cancellation,
dependency loss, SQL timeouts and non-disclosure. No live inference is enabled.


## Local frontend integration — Phase 5

Run `npm run dev` from `frontend/` and open http://127.0.0.1:5173. The Vite
local proxy forwards health, readiness and question requests to
`http://127.0.0.1:8000`; no CORS changes are needed. The backend additionally checks loopback peer, Host
and browser Origin; use the documented addresses and `--no-proxy-headers`. A production
deployment requires separately configured same-origin API routing. Vite preview
inherits the local proxy, but still requires the backend/database to be running.

The frontend sends the current question and bounded recent text context from up to
two completed exchanges after the most recent failed request. Source excerpts, citation objects and generation metrics
are not replayed. Oversized assistant replies are omitted while retaining user facts
where possible; an oversized recent user turn stops selection of older exchanges.
The context notice states the 1,500-character per-message and 3,000-character total
limits, included question/reply counts and actual omitted question/reply counts.
Failed input and all exchanges before that failure are excluded from new follow-ups,
so an omitted correction cannot restore older facts. The notice asks users to retry
explicitly or restate needed context; a manual retry retains its original snapshot.
Display/context live only in React memory and clear on conversation reset or reload;
the backend retains no conversation state. Old assistant text is untrusted context,
not evidence, and only current independently verified passages are citable.
Client checks enforce 4,096 Unicode code points and 8,192 serialized UTF-8 bytes;
the backend's authoritative combined-query/provider-token and safety checks still apply.
Overflow is rejected with guidance to shorten input or clear conversation. Client waiting is
bounded to 5 seconds for health, 15 for readiness and 70 for questions, leaving
room for the server's 12/65-second limits. A timeout does not cancel underlying
server work. There is no polling or automatic question retry.

Readiness includes a strict `generation_enabled` boolean, derived from the startup
opt-in/session configuration. The UI shows enabled, disabled or unavailable status
from that response; it never sends a policy toggle or key. Enabled status is not
provider reachability, remaining session allowance or quota certification. Rate
limits return fixed codes and, when known, a bounded numeric `Retry-After`; session
exhaustion is distinct. Source links remain HTTPS and model text is escaped plain
text. Do not submit sensitive information. See [LOCAL_INFERENCE.md](LOCAL_INFERENCE.md)
for explicit enable/disable/restart steps, exact source/license scope and limits.
