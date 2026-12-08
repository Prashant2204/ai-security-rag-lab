"""Shared pytest fixtures; real assets and disposable PostgreSQL are explicit opt-ins."""

import os
import socket
import uuid
from copy import deepcopy
from types import SimpleNamespace

import pytest
import psycopg
from psycopg import sql
from psycopg.conninfo import conninfo_to_dict
from psycopg.rows import dict_row

from app.embeddings import preprocessing
from app.embeddings.local import LocalEmbeddings
from app.embeddings.preflight import load_chunks
from app.embeddings.preprocessing import text_hash
from app.generation import __main__ as cli
from app.ingestion import chunking
from app.storage.database import migrate
from support import DemoEmbeddings, fixture_snapshot


_ASSET_FIXTURES = {
    "database_parameters": "disposable PostgreSQL",
    "real_model": "pinned local BGE weights",
    "real_generation_tokenizer": "pinned local generation tokenizer",
}
_expected_offline_skip = pytest.StashKey[bool]()
_offline_test_executed = pytest.StashKey[bool]()


def pytest_addoption(parser):
    parser.addoption("--offline-ci", action="store_true",
                     help="run the synthetic gate and fail any unexpected skip")


def pytest_collection_modifyitems(config, items):
    if not config.getoption("--offline-ci"):
        return
    for item in items:
        fixtures = getattr(item, "fixturenames", ())
        assets = [label for fixture, label in _ASSET_FIXTURES.items() if fixture in fixtures]
        if assets:
            item.stash[_expected_offline_skip] = True
            item.add_marker(pytest.mark.skip(reason="requires " + " and ".join(assets)), append=False)


def _fail_required_skip(report):
    report.outcome = "failed"
    report.longrepr = f"Unexpected skip in a required offline check: {report.longrepr}"


@pytest.hookimpl(wrapper=True, tryfirst=True)
def pytest_make_collect_report(collector):
    report = yield
    if collector.config.getoption("--offline-ci") and report.skipped:
        _fail_required_skip(report)
    return report


@pytest.hookimpl(wrapper=True, tryfirst=True)
def pytest_runtest_makereport(item, call):
    report = yield
    if item.config.getoption("--offline-ci"):
        if report.skipped and not item.stash.get(_expected_offline_skip, False):
            _fail_required_skip(report)
        if report.when == "call" and not report.skipped:
            item.session.stash[_offline_test_executed] = True
    return report


@pytest.hookimpl(tryfirst=True)
def pytest_sessionfinish(session, exitstatus):
    if (session.config.getoption("--offline-ci") and exitstatus == pytest.ExitCode.OK
            and not session.stash.get(_offline_test_executed, False)):
        session.exitstatus = pytest.ExitCode.NO_TESTS_COLLECTED
        terminal = session.config.pluginmanager.get_plugin("terminalreporter")
        if terminal is not None:
            terminal.write_line("Offline gate failed: zero tests ran.", red=True)


@pytest.fixture(autouse=True)
def offline_ci(pytestconfig, monkeypatch, request):
    if pytestconfig.getoption("--offline-ci"):
        monkeypatch.delenv("GROQ_API_KEY", raising=False)
        monkeypatch.setenv("LOCAL_LIVE_INFERENCE_ENABLED", "false")
        request.getfixturevalue("deny_network")


@pytest.fixture(autouse=True)
def local_generation_tokenizer(monkeypatch, pytestconfig):
    if pytestconfig.getoption("--offline-ci") or os.environ.get("RUN_LOCAL_GENERATION_TESTS") != "1":
        from app.generation import budget

        # Conservative synthetic byte counter, not a substitute production tokenizer.
        monkeypatch.setattr(budget, "load_tokenizer", lambda: SimpleNamespace(
            encode=lambda text, **kwargs: SimpleNamespace(ids=list(text.encode("utf-8")))))


@pytest.fixture
def synthetic_rag_tokenizer(monkeypatch, pytestconfig):
    # Retain the former conversational journey fixture for semantic RAG tests.
    # A byte counter falsely exhausts full prompts; this is not a cost estimate.
    # Budget tests keep the conservative fixture above; opt-in runs use real assets.
    if pytestconfig.getoption("--offline-ci") or os.environ.get("RUN_LOCAL_GENERATION_TESTS") != "1":
        from app.generation import budget

        monkeypatch.setattr(budget, "load_tokenizer", lambda: SimpleNamespace(
            encode=lambda text, **kwargs: SimpleNamespace(ids=text.split())))


@pytest.fixture
def deny_network(monkeypatch):
    """Opted-in unit modules deny sockets; SQL integration modules retain DB access."""
    def deny(*args, **kwargs):
        pytest.fail("unit tests must not access the network")
    monkeypatch.setattr(socket.socket, "connect", deny)
    monkeypatch.setattr(socket.socket, "connect_ex", deny)
    monkeypatch.setattr(socket, "getaddrinfo", deny)


@pytest.fixture
def real_generation_tokenizer():
    if os.environ.get("RUN_LOCAL_GENERATION_TESTS") != "1":
        pytest.skip("set RUN_LOCAL_GENERATION_TESTS=1 after explicit tokenizer acquisition")
    from app.generation import budget
    return budget.load_tokenizer()


@pytest.fixture
def corpus(tmp_path):
    text = "LLM01:2025 Synthetic Risk\nDescription\n" + "\n\n".join(
        f"Synthetic requirement {i}: " + "Validate a bounded security input. " * 30
        for i in range(24))
    source, _ = fixture_snapshot(tmp_path, [text])
    chunking.chunk_document(source, tmp_path)
    chunks, snapshot, pages = load_chunks(source, tmp_path)
    assert len(chunks) > 8
    return source, chunks, snapshot, pages, tmp_path


@pytest.fixture
def toc_snapshot(tmp_path, monkeypatch):
    first = "C2.1 Synthetic controls " + "." * 1000 + " 16"
    second = "C2.2 Other controls " + "." * 16 + " 17"
    toc = ("Table of Contents\n" + first + "\n"
           "Keep ellipses ..., 1.2.3 and 192.0.2.1.\n"
           "Technical literal ........suffix without a page target.\n" + second)
    texts = ["Synthetic cover", toc + "\nOutside verified range ........ 7",
             "About the synthetic standard.\nRetain ..., 1.2.3, 192.0.2.1 and https://example.org/a.b.\n"
             "Prose example ........ 7\nCopyright and license information."]
    source, _ = fixture_snapshot(tmp_path, texts, source_id="owasp-aisvs")
    chunking.chunk_document(source, tmp_path)
    metadata, pages = chunking.load_snapshot(source, tmp_path)
    chunks, _ = chunking.make_chunks(source, metadata, pages, chunking.ChunkConfig())
    policy = deepcopy(preprocessing.load_policy())
    policy.update({"source_id": source.source_id, "source_version": source.version,
                   "document_sha256": source.sha256,
                   "extraction_sha256": metadata["extraction"]["pages_sha256"],
                   "pages": {"2": {"start": toc.index(first), "end": len(toc),
                                    "text_sha256": text_hash(pages[1].text)}}})
    # Production policy stays pinned; synthetic fixtures explicitly substitute its scope.
    monkeypatch.setattr(preprocessing, "load_policy", lambda: deepcopy(policy))
    return source, pages, chunks, policy, tmp_path


@pytest.fixture(scope="module")
def real_model():
    if os.environ.get("RUN_LOCAL_EMBEDDING_TESTS") != "1":
        pytest.skip("set RUN_LOCAL_EMBEDDING_TESTS=1 after explicit model acquisition")
    # Fail socket connection attempts during both model loading and inference.
    original_connect = socket.socket.connect
    original_connect_ex = socket.socket.connect_ex

    def deny(*args, **kwargs):
        raise AssertionError("network access during offline model test")

    socket.socket.connect = socket.socket.connect_ex = deny
    try:
        yield LocalEmbeddings()
    finally:
        socket.socket.connect = original_connect
        socket.socket.connect_ex = original_connect_ex


@pytest.fixture
def demo():
    return cli.build_demo(DemoEmbeddings())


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
