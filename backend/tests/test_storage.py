"""Focused real-PostgreSQL persistence tests, isolated in a disposable database."""

from contextlib import contextmanager
import logging
import os
import uuid

from pgvector import Vector
import psycopg
from psycopg.conninfo import conninfo_to_dict
from psycopg.rows import dict_row
from psycopg import sql
import pytest

from app.storage import StorageError
from app.storage import __main__ as cli
from app.storage.corpus import import_corpus
from app.storage.database import MIGRATIONS, migrate
from test_corpus_generation import FakeModel, corpus


@pytest.fixture(scope="module")
def database_parameters():
    dsn = os.environ.get("TEST_DATABASE_ADMIN_DSN")
    if not dsn:
        pytest.skip("set TEST_DATABASE_ADMIN_DSN to run isolated PostgreSQL integration tests")
    name = "test_storage_" + uuid.uuid4().hex
    parameters = conninfo_to_dict(dsn)
    # Never truncate/drop a caller's existing database: create a fresh named database.
    with psycopg.connect(**parameters, autocommit=True) as admin:
        admin.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(name)))
        try:
            yield {**parameters, "dbname": name}
        finally:
            admin.execute(sql.SQL("DROP DATABASE {} WITH (FORCE)").format(sql.Identifier(name)))


@pytest.fixture
def db(database_parameters):
    with psycopg.connect(**database_parameters, autocommit=True, row_factory=dict_row) as connection:
        migrate(connection)
        connection.execute("TRUNCATE knowledge.corpora CASCADE")
        yield connection


@contextmanager
def importer(db):
    db.execute("SET ROLE rag_importer")
    try:
        yield db
    finally:
        db.execute("RESET ROLE")


def load(db, model, corpus):
    source, chunks, _, _, root = corpus
    with importer(db):
        return import_corpus(db, model, [source], root, expected_chunks=len(chunks))


def test_migrations_idempotent_checksum_checked_and_transactional(db, tmp_path):
    assert migrate(db) == 0
    original = next(MIGRATIONS.glob("*.sql"))
    copied = tmp_path / original.name
    copied.write_bytes(original.read_bytes() + b"\n-- changed\n")
    with pytest.raises(StorageError, match="^migration_history_mismatch$"):
        migrate(db, tmp_path)
    copied.write_bytes(original.read_bytes())
    (tmp_path / "002_failure.sql").write_text("CREATE TABLE knowledge.pending (id int); SELECT 1/0;")
    with pytest.raises(StorageError, match="^migration_failed$"):
        migrate(db, tmp_path)
    assert db.execute("SELECT to_regclass('knowledge.pending') AS value").fetchone()["value"] is None
    assert db.execute("SELECT count(*) AS n FROM schema_migrations").fetchone()["n"] == 1


def test_persistence_readback_idempotency_and_least_privilege(db, database_parameters, corpus):
    model = FakeModel()
    result = load(db, model, corpus)
    assert result["reused"] is False
    calls = len(model.calls)
    source, chunks, _, _, root = corpus
    before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
    with psycopg.connect(**database_parameters, autocommit=True, row_factory=dict_row) as fresh:
        assert load(fresh, model, corpus) == {**result, "reused": True}
        fresh.execute("SET ROLE rag_reader")
        rows = fresh.execute("SELECT record, text, body FROM knowledge.chunks ORDER BY ordinal").fetchall()
        assert rows == [{"record": c.model_dump(mode="json"), "text": c.text, "body": c.body} for c in chunks]
        assert fresh.execute("SELECT source FROM knowledge.documents").fetchone()["source"] == source.model_dump(mode="json")
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            fresh.execute("UPDATE knowledge.corpora SET active = false")
    with importer(db):
        assert db.execute("SELECT has_table_privilege(current_user, 'knowledge.chunks', 'DELETE') AS allowed").fetchone()["allowed"] is False
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            db.execute("CREATE TABLE knowledge.forbidden (id int)")
    assert len(model.calls) == calls  # Identical import validates saved vectors; no inference.
    assert before == {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
    assert db.execute("SELECT count(*) AS n FROM knowledge.corpora").fetchone()["n"] == 1


def test_mid_import_failure_rolls_back_all_rows_and_preserves_active_corpus(db, corpus, capsys):
    previous = load(db, FakeModel(), corpus)
    db.execute("""
        CREATE FUNCTION knowledge.reject_chunk() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
            IF NEW.ordinal = 2 THEN RAISE EXCEPTION 'private upstream details'; END IF;
            RETURN NEW;
        END $$;
        CREATE TRIGGER reject_chunk BEFORE INSERT ON knowledge.chunks
        FOR EACH ROW EXECUTE FUNCTION knowledge.reject_chunk();
    """)
    changed = FakeModel()
    changed.configuration["new_corpus"] = True
    try:
        with pytest.raises(StorageError, match="^corpus_import_failed$"):
            load(db, changed, corpus)
    finally:
        db.execute("DROP TRIGGER reject_chunk ON knowledge.chunks; DROP FUNCTION knowledge.reject_chunk()")
    rows = db.execute("SELECT corpus_id, active FROM knowledge.corpora").fetchall()
    assert rows == [{"corpus_id": previous["corpus_id"], "active": True}]
    assert db.execute("SELECT count(*) AS n FROM knowledge.chunks").fetchone()["n"] == len(corpus[1])
    assert not capsys.readouterr().out


def test_new_configuration_publishes_complete_corpus_and_retains_previous(db, corpus):
    first = load(db, FakeModel(), corpus)
    changed = FakeModel()
    changed.configuration["new_corpus"] = True
    second = load(db, changed, corpus)
    assert first["corpus_id"] != second["corpus_id"]
    assert db.execute("SELECT corpus_id FROM knowledge.corpora WHERE active").fetchone()["corpus_id"] == second["corpus_id"]
    assert db.execute("SELECT count(*) AS n FROM knowledge.embeddings").fetchone()["n"] == 2 * len(corpus[1])


@pytest.mark.parametrize("field", ["vector_hash", "provenance"])
def test_corrupt_saved_data_fails_without_reembedding_or_repair(db, corpus, field):
    model = FakeModel()
    load(db, model, corpus)
    calls = len(model.calls)
    chunk_id = corpus[1][0].chunk_id
    if field == "vector_hash":
        db.execute("UPDATE knowledge.embeddings SET vector_sha256 = %s WHERE chunk_id = %s", ("0" * 64, chunk_id))
    else:
        db.execute("""UPDATE knowledge.chunks SET record = jsonb_set(record, '{source,canonical_url}',
                      '"https://example.invalid/changed"') WHERE chunk_id = %s""", (chunk_id,))
    with pytest.raises(StorageError, match="^stored_corpus_mismatch$"):
        load(db, model, corpus)
    assert len(model.calls) == calls


def test_database_constraints_reject_duplicates_orphans_wrong_vectors_and_fingerprint(db, corpus):
    result = load(db, FakeModel(), corpus)
    cid, chunk_id = result["corpus_id"], corpus[1][0].chunk_id
    statements = [
        ("INSERT INTO knowledge.chunks SELECT * FROM knowledge.chunks LIMIT 1", ()),
        ("UPDATE knowledge.embeddings SET chunk_id = %s WHERE chunk_id = %s", ("f" * 64, chunk_id)),
        ("UPDATE knowledge.embeddings SET configuration_fingerprint = %s WHERE chunk_id = %s", ("f" * 64, chunk_id)),
        ("UPDATE knowledge.embeddings SET embedding = %s WHERE chunk_id = %s", (Vector([1., 0.]), chunk_id)),
        ("UPDATE knowledge.embeddings SET embedding = %s WHERE chunk_id = %s", (Vector([0.] * 384), chunk_id)),
        ("UPDATE knowledge.embeddings SET tokens = 513 WHERE chunk_id = %s", (chunk_id,)),
        ("UPDATE knowledge.chunks SET text = 'altered' WHERE chunk_id = %s", (chunk_id,)),
        ("""INSERT INTO knowledge.corpora SELECT %s, configuration, configuration_fingerprint, snapshots,
            document_count, chunk_count, association_sha256, true, created_at FROM knowledge.corpora
            WHERE corpus_id = %s""", ("f" * 64, cid)),
    ]
    for statement, parameters in statements:
        with pytest.raises(psycopg.Error):
            with db.transaction():
                db.execute(statement, parameters)
    assert db.execute("SELECT count(*) AS n FROM knowledge.corpora WHERE active").fetchone()["n"] == 1


def test_cli_sanitizes_unexpected_error(monkeypatch, capsys):
    def fail(**kwargs):
        raise RuntimeError("private password and document excerpt")

    monkeypatch.setattr("sys.argv", ["storage", "migrate"])
    monkeypatch.setattr(cli, "connect", fail)
    previous = logging.root.manager.disable
    try:
        assert cli.main() == 1
    finally:
        logging.disable(previous)
    assert capsys.readouterr().out == '{"status": "failed", "error": "storage_failed"}\n'
