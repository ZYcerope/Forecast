from fastapi.testclient import TestClient

from timber.api import app

TOKEN = "timber-inference-test-token-" + ("q" * 40)


def test_health_and_metadata():
    client = TestClient(app)
    assert client.get("/health").json()["status"] == "ok"
    assert client.get("/metadata").json()["maintainer"] == "ZYcerope"


def test_single_prediction_rejects_empty_features(monkeypatch):
    monkeypatch.setenv("TIMBER_API_TOKEN", TOKEN)
    client = TestClient(app)
    response = client.post(
        "/predict",
        headers={"Authorization": f"Bearer {TOKEN}"},
        json={"values": {}},
    )
    assert response.status_code == 422


def test_batch_prediction_contract(monkeypatch):
    monkeypatch.setenv("TIMBER_API_TOKEN", TOKEN)
    client = TestClient(app)
    response = client.post(
        "/predict/batch",
        headers={"Authorization": f"Bearer {TOKEN}"},
        json={"rows": [{"values": {"a": 2.0, "b": 4.0}}]},
    )
    assert response.status_code == 200
    assert response.json()["predictions"] == [3.0]
