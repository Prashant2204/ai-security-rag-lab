"""Explicit local migrations and corpus import; never start ingestion on API startup."""

import argparse
import json
import logging

from app.ingestion.models import ExtractionError
from . import StorageError
from .database import connect, migrate


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["migrate", "import"])
    args = parser.parse_args()
    logging.disable(logging.CRITICAL)
    try:
        with connect(admin=args.command == "migrate") as connection:
            if args.command == "migrate":
                result = {"status": "complete", "migrations_applied": migrate(connection)}
            else:
                # Lazy imports keep migrations independent of the ML runtime/model assets.
                from app.embeddings.assets import PROJECT_ROOT
                from app.embeddings.local import LocalEmbeddings
                from app.ingestion.pdf import load_sources
                from .corpus import import_corpus

                sources = load_sources(PROJECT_ROOT / "data/sources.json")
                result = import_corpus(connection, LocalEmbeddings(), sources, PROJECT_ROOT / "data/processed")
        print(json.dumps(result, sort_keys=True))
        return 0
    except Exception as error:
        from app.embeddings.assets import EmbeddingError

        code = (str(error) if isinstance(error, (StorageError, EmbeddingError)) else
                error.code if isinstance(error, ExtractionError) else "storage_failed")
        print(json.dumps({"status": "failed", "error": code}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
