import pytest
from timber.foundation import FoundationEngine,GovernanceError,BudgetExceededError

def make_engine():
    e=FoundationEngine(":memory:")
    e.register_program(program_id="p",name="Pilot",period="2027",
        budget_limit="10000",max_single_award="3000")
    return e

def test_budget_change_requires_two_independent_reviews():
    e=make_engine()
    try:
        e.propose_budget_amendment(amendment_id="a",program_id="p",
            proposed_budget="12000",proposed_by="originator",rationale="Expansion")
        first=e.review_budget_amendment(amendment_id="a",actor_id="finance",
            role="finance_controller",outcome="approve",rationale="Finance review")
        assert first["status"]=="under_review"
        final=e.review_budget_amendment(amendment_id="a",actor_id="trustee",
            role="trustee",outcome="approve",rationale="Trustee review")
        assert final["status"]=="approved"
        assert e.get_program("p")["budget_limit"]==12000
        assert e.verify_audit_chain().valid
    finally:
        e.close()

def test_amendment_proposer_cannot_review_own_request():
    e=make_engine()
    try:
        e.propose_budget_amendment(amendment_id="a",program_id="p",
            proposed_budget="12000",proposed_by="originator",rationale="Expansion")
        with pytest.raises(GovernanceError):
            e.review_budget_amendment(amendment_id="a",actor_id="originator",
                role="finance_controller",outcome="approve",rationale="Self-review")
    finally:
        e.close()

def test_budget_cannot_be_reduced_below_approved_commitments():
    e=make_engine()
    try:
        e.submit_proposal(proposal_id="x",program_id="p",applicant_org="A",
            title="T",purpose="P",requested_amount="1000",currency="USD",submitted_by="applicant")
        e.record_decision(proposal_id="x",actor_id="reviewer",
            role="program_officer",outcome="approve",rationale="Approved")
        with pytest.raises(BudgetExceededError):
            e.propose_budget_amendment(amendment_id="a",program_id="p",
                proposed_budget="900",proposed_by="originator",rationale="Reduce")
    finally:
        e.close()
