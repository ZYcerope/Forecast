import pytest
from timber.foundation import BudgetExceededError

def test_final_approval_is_blocked_if_it_would_overcommit(engine):
    engine.register_program(program_id="small",name="Small",period="2027",
        budget_limit="60",max_single_award="60")
    for pid in ("a","b"):
        engine.submit_proposal(proposal_id=pid,program_id="small",applicant_org="A",
            title="T",purpose="P",requested_amount="40",currency="USD",submitted_by="applicant")
    engine.record_decision(proposal_id="a",actor_id="reviewer-a",role="program_officer",
        outcome="approve",rationale="First award")
    with pytest.raises(BudgetExceededError):
        engine.record_decision(proposal_id="b",actor_id="reviewer-b",role="program_officer",
            outcome="approve",rationale="Would exceed limit")
    assert engine.get_proposal("b")["status"].value=="submitted"
