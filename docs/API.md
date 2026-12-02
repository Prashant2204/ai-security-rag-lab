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

`question` is a nonblank string, at most 8,192 Unicode code points. `history` defaults
to `[]` and accepts at most 20 objects containing `role` (`user` or `assistant`)
and nonblank `text` (at most 8,192 code points per turn, 12,000 across history).
Optional strict boolean hints `grounded` and `unconfirmed` default false. They are
untrusted context metadata, not citations, source authorization or verified facts.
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
existing heuristic/privacy and Phase 7 limitations remain.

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
Each call is independently sized to 8,000 estimated input-plus-completion tokens and
64 KiB. Tokenized schema overhead replaces byte charging/1,024 framing in interactive
estimates. Actual usage remains validated/reported but need not equal or fall below the estimate.
Configured completion stays at most 2,048 for the single evidence call. Historical evaluation
budgets/pacing stay isolated. No queued waiting or automatic retries. Shared Groq quotas
remain authoritative and can reject a request. The 65-second deadline covers the full pipeline.
See [operator setup](LOCAL_INFERENCE.md) for enable/disable/restart steps and source/license scope.


Development diagnostics use the existing backend terminal logger, not an API data/debug
endpoint. `development_inference` records contain only per-stage purpose/index, dispatch,
provider status, validated numeric usage/quota headers/duration, turn totals and fixed
failure/verification reasons. Unknown usage stays null. No content, credentials, IDs or
raw errors. See [operator details](LOCAL_INFERENCE.md#content-free-development-diagnostics).
Manual retry repeats retrieval and the single evidence call; there is no intermediate-result
resume or additional automatic provider call.
