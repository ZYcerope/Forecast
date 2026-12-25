from fastapi.testclient import TestClient
import pytest

from timber.foundation import FoundationEngine
from timber.foundation.api import create_foundation_app

API_TOKEN = "timber-test-token-" + ("x" * 40)


def _client(token=API_TOKEN):
    engine = FoundationEngine(":memory:")
    engine.register_program(
        program_id="pilot", name="Pilot", period="2027", budget_limit="1000"
    )
    return engine, TestClient(create_foundation_app(engine, api_token=token))


def test_health_is_public_but_governance_data_requires_auth():
    engine, client = _client()
    try:
        assert client.get("/health").json()["status"] == "ok"
        assert client.get("/programmes/pilot/report").status_code == 401
        assert client.get("/audit/verification").status_code == 401
        assert client.get("/audit/events").status_code == 401
        assert client.get("/docs").status_code == 404
    finally:
        engine.close()


def test_authenticated_read_only_reporting_and_audit_pagination():
    engine, client = _client()
    headers = {"Authorization": f"Bearer {API_TOKEN}"}
    try:
        assert client.get("/programmes/pilot/report", headers=headers).status_code == 200
        assert client.get("/audit/verification", headers=headers).json()["valid"] is True
        first = client.get("/audit/events?limit=1&offset=0", headers=headers)
        second = client.get("/audit/events?limit=1&offset=1", headers=headers)
        assert first.status_code == second.status_code == 200
        assert first.json()[0]["sequence"] == 1
        assert second.json() == []
        assert client.post("/programmes/pilot/report", headers=headers).status_code == 405
    finally:
        engine.close()


def test_wrong_and_unconfigured_tokens_are_rejected():
    engine, client = _client()
    try:
        assert client.get(
            "/programmes/pilot/report",
            headers={"Authorization": "Bearer " + "y" * 48},
        ).status_code == 401
        assert client.get("/programmes/pilot/report").headers["www-authenticate"] == "Bearer"
    finally:
        engine.close()

    disabled_engine, disabled_client = _client(token=None)
    try:
        assert disabled_client.get("/programmes/pilot/report").status_code == 503
    finally:
        disabled_engine.close()


@pytest.mark.parametrize("token", ["short", "contains spaces " + "x" * 40, 42])
def test_invalid_api_tokens_fail_during_app_creation(token):
    engine = FoundationEngine(":memory:")
    try:
        with pytest.raises(ValueError, match="api_token"):
            create_foundation_app(engine, api_token=token)
    finally:
        engine.close()


def test_sensitive_responses_have_no_store_and_security_headers():
    engine, client = _client()
    try:
        response = client.get("/health")
        assert response.headers["cache-control"] == "no-store"
        assert response.headers["x-content-type-options"] == "nosniff"
        assert response.headers["x-frame-options"] == "DENY"
        assert "frame-ancestors 'none'" in response.headers["content-security-policy"]
    finally:
        engine.close()


def test_token_is_loaded_from_environment(monkeypatch):
    token = "timber-environment-token-" + ("k" * 40)
    monkeypatch.setenv("TIMBER_FOUNDATION_API_TOKEN", token)
    engine = FoundationEngine(":memory:")
    engine.register_program(
        program_id="env-pilot", name="Environment Pilot", period="2027",
        budget_limit="1000",
    )
    try:
        client = TestClient(create_foundation_app(engine))
        response = client.get(
            "/programmes/env-pilot/report",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert response.status_code == 200
    finally:
        engine.close()
