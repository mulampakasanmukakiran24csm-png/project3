import pytest

import app as app_module
from tests.conftest import make_assessment

GOOD = "Automate refund approvals for online purchases up to a limited amount."


@pytest.fixture
def client():
    return app_module.create_app().test_client()


def test_health(client):
    assert client.get("/health").get_json() == {"status": "ok"}


def test_unknown_route_returns_json_404(client):
    response = client.get("/nope")
    assert response.status_code == 404
    assert response.get_json()["error"] == "Not found."


def test_index_served_with_security_headers(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "default-src 'self'" in response.headers["Content-Security-Policy"]
    assert response.headers["X-Content-Type-Options"] == "nosniff"


def test_assess_success(client, fake_chain):
    fake_chain(make_assessment())
    response = client.post("/api/assess", json={"task": "ecommerce", "scenario": GOOD})
    assert response.status_code == 200
    assert response.get_json()["result"]["risk_score"] == 5


def test_non_json_body_rejected(client):
    assert client.post("/api/assess", data="nope").status_code == 400


def test_validation_error_returns_400(client):
    response = client.post("/api/assess", json={"task": "ecommerce", "scenario": "short"})
    assert response.status_code == 400
    assert "short" in response.get_json()["error"].lower()


def test_model_failure_returns_502(client, fake_chain):
    fake_chain(error=Exception("boom"))
    response = client.post("/api/assess", json={"task": "ecommerce", "scenario": GOOD})
    assert response.status_code == 502


def test_oversized_request_rejected(client):
    response = client.post("/api/assess", json={"task": "ecommerce", "scenario": "x" * 20000})
    assert response.status_code == 413


def test_rate_limit(client, fake_chain):
    fake_chain(make_assessment())
    codes = [
        client.post("/api/assess", json={"task": "ecommerce", "scenario": GOOD}).status_code
        for _ in range(12)
    ]
    assert codes[:10] == [200] * 10
    assert 429 in codes[10:]
