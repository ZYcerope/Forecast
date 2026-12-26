import pytest
from fastapi.testclient import TestClient

from forecast_update.data import make_series
from forecast_update.forecasting import fit_forecaster
from forecast_update.forecasting_api import create_forecasting_app


@pytest.fixture
def client():
    frame = make_series(rows=720, seed=51)
    model = fit_forecaster(
        frame.iloc[:680],
        calibration_size=24,
        lags=(1, 7),
        rolling_windows=(7,),
        n_estimators=8,
        n_jobs=1,
    )
    return TestClient(create_forecasting_app(model, api_token="a" * 40, max_horizon=30))


def test_future_forecasting_api_requires_authentication(client):
    assert client.get("/health").status_code == 200
    assert client.get("/metadata").status_code == 401
    assert client.post("/forecast", json={"horizon": 5}).status_code == 401


def test_future_forecasting_api_returns_predictions_and_security_headers(client):
    response = client.post(
        "/forecast",
        headers={"Authorization": f"Bearer {'a' * 40}"},
        json={"horizon": 5},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["horizon"] == 5
    assert len(payload["forecast"]) == 5
    assert payload["forecast"][0]["prediction"] is not None
    assert response.headers["cache-control"] == "no-store"
    assert response.headers["x-content-type-options"] == "nosniff"


def test_future_forecasting_api_enforces_horizon_and_request_contracts(client):
    headers = {"Authorization": f"Bearer {'a' * 40}"}
    assert client.post("/forecast", headers=headers, json={"horizon": 31}).status_code == 422
    assert client.post("/forecast", headers=headers, json={"horizon": 0}).status_code == 422
    assert client.post(
        "/forecast",
        headers=headers,
        json={"horizon": 5, "unexpected": "value"},
    ).status_code == 422



def test_future_forecasting_api_rejects_boolean_horizon(client):
    response = client.post(
        "/forecast",
        headers={"Authorization": f"Bearer {'a' * 40}"},
        json={"horizon": True},
    )
    assert response.status_code == 422
