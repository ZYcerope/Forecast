from tests.contracts.conftest import submit

def test_critical_risk_requires_program_risk_and_trustee_approvals(engine):
    submit(engine,risk="critical",due_diligence=True)
    for actor,role in (("p1","program_officer"),("r1","risk_officer")):
        result=engine.record_decision(proposal_id="x",actor_id=actor,role=role,
            outcome="approve",rationale="Independent review")
        assert result["status"].value=="under_review"
    result=engine.record_decision(proposal_id="x",actor_id="t1",role="trustee",
        outcome="approve",rationale="Reserved trustee decision")
    assert result["status"].value=="approved"
