# Local PostgreSQL corpus storage and retrieval

Phase 4.1 adds persistent corpus import; Phase 4.2 adds exact PostgreSQL cosine
retrieval through the existing evidence/RAG contract. The synthetic RAG CLI remains
in-memory and mock-only; Phase 4.3 adds shared-resource FastAPI health, readiness
and question endpoints. See [API.md](API.md) for setup, limits and tests.
Live inference defaults disabled with an empty default source policy; explicit private
opt-in uses the fixed policy in [LOCAL_INFERENCE.md](LOCAL_INFERENCE.md). Storing or
retrieving a document does not authorize transmission or redistribution. For a fresh
checkout, complete [source/model/tokenizer preparation](TECHNICAL_REFERENCE.md#first-time-corpus-and-asset-preparation)
before migration/import.

## Prerequisites and resources

Install and start Docker Desktop with Docker Compose. Use the existing Python 3.12
backend environment and install `backend/requirements-dev.txt` again. The pinned
image contains PostgreSQL 17.10 and pgvector 0.8.2, with native ARM64 and AMD64
images. No emulation or local image build is needed on Apple Silicon.

Only PostgreSQL runs in Docker; extraction/model inference remain on the host.
The container is capped at 512 MiB and one CPU, uses 64 MiB shared buffers and ten
connections, and disables parallel query workers. Docker Desktop's VM has its own
memory/disk overhead outside this cap. For an 8 GB machine, start with a roughly
2 GB Docker VM allocation if practical for your other containers; this project
does not change global Docker settings. Run one import at a time and stop unused
containers. Previous host embedding runs peaked around 0.8 GiB RSS; the cap is not
a bound on the combined host/VM footprint. Imports retain the approved batch size
of eight and CPU/FP32 model settings.

The 912 current raw vectors occupy about 1.34 MiB (912 × 384 × 4 bytes). PostgreSQL tables,
indexes, JSON provenance, WAL, volume initialization and the image need additional
disk space. Keep roughly 1 GB free for the initial database/image, plus the
existing model/snapshot storage. Old corpus versions are retained; cleanup and
backup automation are not implemented.

## Configure and start

From the repository root, preserve the existing ignored `backend/.env`. If it does
not exist, copy `backend/.env.example` first. Generate three distinct passwords
directly into the file without printing them or putting them in shell history:

```sh
backend/.venv/bin/python - <<'PY'
import os
from pathlib import Path
import secrets
from dotenv import dotenv_values

path = Path('backend/.env')
values = dotenv_values(path, interpolate=False)
lines = []
for role in ('ADMIN', 'IMPORT', 'READ'):
    key = f'DATABASE_{role}_PASSWORD'
    if not values.get(key):
        lines.append(f'{key}="{secrets.token_hex(32)}"')
if lines:
    with path.open('a') as handle:
        handle.write('\n# Local database credentials\n' + '\n'.join(lines) + '\n')
    os.chmod(path, 0o600)
print('Database credentials configured; existing values preserved.')
PY
docker compose --env-file backend/.env config --quiet
docker compose --env-file backend/.env up -d --wait db
```

Defaults: host `127.0.0.1`, port `5433`, database `rag`. Optional backend settings
are `DATABASE_HOST`, `DATABASE_PORT` and `DATABASE_NAME`; this Compose service
creates the fixed database `rag`, so leave the name unchanged for this setup.
Set `DATABASE_PORT` in the environment file if the default port is occupied.
Backend process environment overrides file values, including empty values.
Compose reads only the explicitly listed database variables into the container;
the Groq key is not passed to Docker. Avoid plain `docker compose config`, container
environment dumps and printed DSNs: they can disclose database passwords.

The named `postgres_data` volume survives container recreation and ordinary
`docker compose down`. Do not use `down --volumes` unless you intentionally want
to delete this project's database. Original files are not in this volume.
Stop just this database to release resources:

```sh
docker compose --env-file backend/.env stop db
```

The initialization SQL creates `rag_importer` and `rag_reader` on the first empty
volume only. Changing `.env` passwords does not rotate existing PostgreSQL roles.
An initialization failure can leave a partially initialized volume; inspect and
repair it before retrying, rather than assuming a restart reruns initialization.
Never delete an existing volume to resolve credentials or initialization problems
without first checking its contents and retaining any needed data.

## Migrate and import

From `backend/`, with the existing verified local model and processed snapshots:

```sh
source .venv/bin/activate
python -m app.storage migrate
python -m app.storage import
```

Migration uses `rag_admin`; import uses `rag_importer`; retrieval uses `rag_reader`
with `default_transaction_read_only=on`. Phase 4.3 uses the same restricted reader for HTTP serving. The importer has
SELECT/INSERT/UPDATE on the four knowledge tables, no DELETE or schema privileges;
the reader has SELECT only. The administrative role is restricted to explicit
setup/test commands. All connections have a five-second connection timeout;
ordinary statements and lock waits are limited to 30 seconds and five seconds.

`migrate` applies numbered SQL files and their SHA-256 history in one transaction.
Repeated runs apply zero migrations. Changed/unknown applied files fail closed;
add a new migration instead of editing an applied file. The four domain tables
are `knowledge.corpora`, `documents`, `chunks` and `embeddings`; the technical
`public.schema_migrations` table records migration history.

`import` reuses approved source loading, immutable snapshot validation, local
embedding generation and the shared `embeddings.validation.validate_corpus`
association/provenance validator. Import and readback use validated plain entries;
they do not construct a LangChain memory store or provide a serving fallback.
No extraction, chunk rewriting, external inference or model downloads occur.
Original deterministic chunk IDs, complete source/license records, original
text/body, page spans and embedding input/configuration hashes are retained.
Vectors are persisted as pgvector's FP32 `vector(384)` with matching FP32 hashes.

A corpus identity hashes ordered source metadata, immutable snapshot identities
and embedding configuration. Identical re-imports validate database readback
against independently loaded original files and reuse saved vectors without
document inference. A different identity creates a complete new corpus version.
Imports serialize using a transaction advisory lock. Insertion, readback checks
and activation commit together; a failure rolls back all new rows and retains the
previous active corpus. Exactly one corpus may be active. Re-importing an older,
unchanged corpus can deliberately reactivate it. No automatic repair of corrupt
saved rows occurs.

Successful commands print counts, corpus hashes and reuse status only; failures
print fixed codes and exit nonzero. A lost connection during commit can leave the
outcome uncertain: after reconnecting, re-run the same import to verify/reuse the
stored corpus. No query/answer/history tables or automatic content logs exist.
PostgreSQL query-statement logging is disabled, including failed-statement text;
ordinary operational errors may still appear in local database logs. Keep the
volume and any backups private and outside Git; local persistence is not approval
to publish derived source content. PostgreSQL data-at-rest encryption and an OS
sandbox are not provided here.

Independent citation verification continues to require the original local
snapshots. Database readback must not replace those references. Hash checks detect
inconsistency; they do not authenticate against an administrator who changes both
records and their hashes or controls the local originals.

## Database retrieval and RAG — Phase 4.2

`app.embeddings.retrieval.Retriever` is the small backend contract:
`retrieve(question, k=5) -> dict`. The public `retrieve(backend, question, k=5)`
accepts either the original LangChain in-memory store or `PostgresRetriever`.
Both return the same rank, cosine score, original text, complete metadata,
token count, fingerprint, retrieval-policy identifier and timing fields. Both backends
use the Phase 7.2 dense/BM25 fusion policy. Scores remain cosine values and need not
decrease with fused rank; neither ranks nor scores establish answerability.

Trusted local application code can construct the database backend using the
existing model, approved source list and processed directory:

```python
from app.embeddings.retrieval import retrieve
from app.storage.database import connect
from app.storage.retrieval import PostgresRetriever

with connect(read_only=True) as connection:
    backend = PostgresRetriever(connection, model, sources, processed_root)
    result = retrieve(backend, question, k=5)
```

Startup pins the active corpus, verifies its source/snapshot/configuration identity
and all saved vector associations against independent local snapshots, and retains
original metadata, lexical text statistics and vector hashes. It does not retain corpus vectors or perform
document inference. Temporary validated entries/vectors are released after
initialization; no memory search store is constructed. Keep the caller-owned connection open for sequential local use;
sharing one retriever concurrently is not supported in this milestone.

Queries use the approved `embed_query` path (one query prefix, unchanged exact token
guards) and [pgvector cosine distance](https://github.com/pgvector/pgvector#querying),
converted to similarity as `1 - distance`. SQL parameters carry vectors, corpus
identity and candidate IDs; question text is never interpolated into SQL. A CTE
selects 20 exact cosine candidates and unions 20 BM25 candidates plus exact metadata
ID matches. All fetched rows are verified before reciprocal-rank fusion (constant
60), with exact IDs first, reference-only list bodies demoted within that priority,
and cosine/ordinal breaking fusion ties. The final k remains
bounded 1–20 (generation uses five). No HNSW/IVFFlat index, new database schema,
threshold or fallback is introduced. One guarded query embedding supplies all distances.

Each query uses a short repeatable-read/read-only transaction. Header/count checks
and selected-row comparisons against startup-validated original records, embedding
bindings and FP32 vector hashes reject inconsistent data without partial results.
A new import does not silently mix corpora: an existing retriever continues using
its pinned corpus, while reopening validates the then-active corpus. Local snapshot
or model changes require explicit reinitialization; incompatible state fails closed.
This is consistency checking, not protection against arbitrary hostile local code
or an administrator controlling both original files and database records.

`generation.rag.answer_question` accepts this backend through the existing prompt
preparation path and continues requesting exactly five chunks. Pass independently
loaded `records, pages = generation.rag.load_references(sources, processed_root)`
as before. Do not derive those citation references from database result metadata.
Question/evidence/payload privacy checks, exact transmission authorization,
request-local passage IDs, pre/post-generation provenance validation, output checks,
budgets, deadlines and zero retries remain active. Default real-corpus calls still
reject authorization before provider invocation; the live code gate stays false.
Database-backed RAG has been tested with synthetic sources and mocked HTTP only.

Run the frozen benchmark with the database role, without corpus generation:

```sh
# From backend/, after the database has been started, migrated and imported:
python -m app.embeddings.evaluation --backend postgres
# Original memory baseline, including its original generation/index setup:
python -m app.embeddings.evaluation --backend memory
```

Reports contain IDs, coordinates, scores and metrics, not source text or vectors.
Retain new reports only under ignored local `data/`, using new filenames; never
overwrite `data/retrieval/evaluation-v1.json` or change the frozen dataset/labels.
Measured comparisons and resource limitations are recorded in PROGRESS.md. No live
LLM request is involved, and this benchmark does not evaluate generated answer quality.

## Focused integration tests

Tests create and drop a uniquely named disposable database using the configured
administrator; they never truncate the `rag` corpus. Run from `backend/`:

```sh
.venv/bin/python - <<'PY'
import os
import pytest
from psycopg.conninfo import make_conninfo
from app.storage.database import connect

with connect(admin=True) as admin:
    info = admin.info
    os.environ['TEST_DATABASE_ADMIN_DSN'] = make_conninfo(
        host=info.host, port=info.port, dbname=info.dbname,
        user=info.user, password=info.password,
    )
raise SystemExit(pytest.main(['tests/test_storage.py', 'tests/test_postgres_retrieval.py', '-q']))
PY
```

Coverage includes fresh-connection persistence, unchanged original snapshots,
idempotency without re-embedding, mid-import rollback, corpus replacement,
corrupt saved provenance/vector hashes, relational/vector constraints, migration
checksum/rollback behavior and role permissions. Without `TEST_DATABASE_ADMIN_DSN`,
database integration tests skip explicitly; the safe-error CLI test still runs.
Use the same wrapper with `pytest.main(['-q'])` for the full suite, adding the
existing local-asset opt-ins when those assets have already been acquired.
Retrieval tests also cover memory/SQL parity, original query preparation and
provenance, stale/corrupt data, model drift, corpus pinning, disconnected databases
without fallback, and synthetic end-to-end RAG privacy/authorization/citation failures.
