"""Explicit connections and checksum-checked, transactional SQL migrations."""

import hashlib
import os
from pathlib import Path

from dotenv import dotenv_values
import psycopg
from psycopg.pq import TransactionStatus
from psycopg.rows import dict_row

from . import StorageError

MIGRATIONS = Path(__file__).with_name("migrations")
# Same transaction lock serializes migrations and imports from this application.
LOCK_ID = 41001


def connect(*, admin: bool = False, read_only: bool = False) -> psycopg.Connection:
    """Backend configuration only. No DSN/password is printed or passed via CLI."""
    values = dotenv_values(Path(__file__).resolve().parents[2] / ".env", interpolate=False)

    def setting(name, default=None):
        return os.environ.get(name, values.get(name, default))

    if admin and read_only:
        raise StorageError("invalid_database_role")
    role = "ADMIN" if admin else "READ" if read_only else "IMPORT"
    password = setting(f"DATABASE_{role}_PASSWORD")
    if not password:
        raise StorageError("database_configuration_missing")
    try:
        return psycopg.connect(
            host=setting("DATABASE_HOST", "127.0.0.1"),
            port=setting("DATABASE_PORT", "5433"),
            dbname=setting("DATABASE_NAME", "rag"),
            user="rag_admin" if admin else "rag_reader" if read_only else "rag_importer", password=password,
            connect_timeout=5, autocommit=True, row_factory=dict_row,
            options=("-c statement_timeout=30000 -c lock_timeout=5000 -c search_path=pg_catalog,public"
                     + (" -c default_transaction_read_only=on" if read_only else "")),
        )
    except Exception:
        raise StorageError("database_connection_failed") from None


def migrate(connection: psycopg.Connection, directory: Path = MIGRATIONS) -> int:
    """Apply pending migrations atomically; reject modified or unknown history."""
    try:
        if not connection.autocommit or connection.info.transaction_status != TransactionStatus.IDLE:
            raise StorageError("invalid_migration_connection")
        with connection.transaction():
            connection.execute("SELECT pg_advisory_xact_lock(%s)", (LOCK_ID,))
            connection.execute("""
                CREATE TABLE IF NOT EXISTS public.schema_migrations (
                    name text PRIMARY KEY, sha256 text NOT NULL,
                    applied_at timestamptz NOT NULL DEFAULT now()
                )
            """)
            history = {r["name"]: r["sha256"] for r in connection.execute(
                "SELECT name, sha256 FROM public.schema_migrations")}
            files = sorted(directory.glob("[0-9][0-9][0-9]_*.sql"))
            if not files or set(history) - {p.name for p in files}:
                raise StorageError("migration_history_mismatch")
            applied = 0
            for path in files:
                content = path.read_bytes()
                digest = hashlib.sha256(content).hexdigest()
                if path.name in history:
                    if history[path.name] != digest:
                        raise StorageError("migration_history_mismatch")
                    continue
                connection.execute(content.decode("utf-8"))
                connection.execute("INSERT INTO public.schema_migrations (name, sha256) VALUES (%s, %s)",
                                   (path.name, digest))
                applied += 1
        return applied
    except StorageError:
        raise
    except Exception:
        raise StorageError("migration_failed") from None
