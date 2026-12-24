from fastapi.testclient import TestClient
from timber.api import app

client=TestClient(app)

def test_health_and_metadata():
    assert client.get("/health").json()["status"]=="ok"
    assert client.get("/metadata").json()["maintainer"]=="ZYcerope"

def test_single_prediction_rejects_empty_features():
    response=client.post("/predict",json={"values":{}})
    assert response.status_code==422

def test_batch_prediction_contract():
    response=client.post("/predict/batch",json={"rows":[{"values":{"a":2.0,"b":4.0}}]})
    assert response.status_code==200
    assert response.json()["predictions"]==[3.0]
