"""HTTP contract tests for the foundation endpoint."""

import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def client():
    def unavailable():
        raise RuntimeError("synthetic unavailable dependency")
    with TestClient(create_app(resource_loader=unavailable), base_url="http://127.0.0.1:8000", client=("127.0.0.1", 50000)) as test_client:
        yield test_client


def test_health_returns_public_status_only(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/json"
    assert response.json() == {"status": "ok"}


def test_health_rejects_unsupported_method(client):
    assert client.post("/health", json={"status": "changed"}).status_code == 405


def test_unknown_route_returns_not_found(client):
    assert client.get("/missing").status_code == 404
