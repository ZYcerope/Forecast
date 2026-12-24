from fastapi.testclient import TestClient
from timber.foundation import FoundationEngine
from timber.foundation.api import create_foundation_app

def test_api_exposes_read_only_reporting_and_audit():
    engine=FoundationEngine(":memory:")
    try:
        engine.register_program(program_id="p",name="Pilot",period="2027",budget_limit="1000")
        client=TestClient(create_foundation_app(engine))
        assert client.get("/health").json()["status"]=="ok"
        assert client.get("/programmes/p/report").status_code==200
        assert client.post("/programmes/p/report").status_code==405
        assert client.get("/audit/verification").json()["valid"] is True
    finally:
        engine.close()
