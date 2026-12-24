from tests.contracts.conftest import submit

def test_amount_and_risk_select_distinct_approval_stages(engine):
    submit(engine,proposal_id="low",amount="40")
    submit(engine,proposal_id="high-value",amount="150")
    submit(engine,proposal_id="high-risk",amount="40",risk="high")
    submit(engine,proposal_id="critical",amount="40",risk="critical")
    assert engine.required_stages("low")==("program",)
    assert engine.required_stages("high-value")==("program","finance","risk")
    assert engine.required_stages("high-risk")==("program","risk")
    assert engine.required_stages("critical")==("program","risk","trustee")
