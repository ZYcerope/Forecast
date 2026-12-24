from fastapi.testclient import TestClient
import pytest

from timber.api import app


def _client(monkeypatch):
    token = "timber-inference-token-" + ("z" * 40)
    monkeypatch.setenv("TIMBER_API_TOKEN", token)
    return TestClient(app), {"Authorization": f"Bearer {token}"}


def test_health_and_metadata_are_public_but_inference_is_protected(monkeypatch):
    monkeypatch.delenv("TIMBER_API_TOKEN", raising=False)
    client = TestClient(app)
    assert client.get("/health").status_code == 200
    assert client.get("/metadata").json()["model_loaded"] is False
    assert client.post("/predict", json={"values": {"x": 1.0}}).status_code == 503


def test_prediction_requires_valid_bearer_token(monkeypatch):
    token = "timber-inference-token-" + ("z" * 40)
    monkeypatch.setenv("TIMBER_API_TOKEN", token)
    client = TestClient(app)
    assert client.post("/predict", json={"values": {"feature": 4.0}}).status_code == 401
    headers = {"Authorization": f"Bearer {token}"}
    result = client.post("/predict", headers=headers, json={"values": {"a": 2.0, "b": 4.0}})
    assert result.status_code == 200
    assert result.json()["prediction"] == 3.0
    assert result.json()["production_model_loaded"] is False


def test_batch_prediction_and_security_headers(monkeypatch):
    client, headers = _client(monkeypatch)
    result = client.post(
        "/predict/batch",
        headers=headers,
        json={"rows": [{"values": {"x": 1.0}}, {"values": {"x": 3.0}}]},
    )
    assert result.status_code == 200
    assert result.json()["predictions"] == [1.0, 3.0]
    assert result.headers["cache-control"] == "no-store"
    assert result.headers["x-content-type-options"] == "nosniff"


@pytest.mark.parametrize(
    "payload",
    [
        {"values": {}},
        {"values": {"x" * 81: 1.0}},
        {"values": {"x": 1.0}, "unexpected": True},
    ],
)
def test_prediction_payload_rejects_invalid_or_extra_values(monkeypatch, payload):
    client, headers = _client(monkeypatch)
    response = client.post("/predict", headers=headers, json=payload)
    assert response.status_code == 422


def test_prediction_payload_rejects_non_finite_json_number(monkeypatch):
    client, headers = _client(monkeypatch)
    response = client.post(
        "/predict",
        headers={**headers, "Content-Type": "application/json"},
        content='{"values":{"bad":NaN}}',
    )
    assert response.status_code == 422


def test_prediction_config_rejects_invalid_token(monkeypatch):
    monkeypatch.setenv("TIMBER_API_TOKEN", "too-short")
    client = TestClient(app)
    assert client.post(
        "/predict",
        headers={"Authorization": "Bearer too-short"},
        json={"values": {"x": 1.0}},
    ).status_code == 503
