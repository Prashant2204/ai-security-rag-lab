"""HTTP contract tests for the foundation endpoint."""

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    with TestClient(app) as test_client:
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
