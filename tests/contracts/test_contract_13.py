import pytest
from timber.foundation import GovernanceError
from tests.contracts.conftest import submit

def test_only_original_applicant_can_resubmit(engine):
    submit(engine)
    engine.record_decision(proposal_id="x",actor_id="reviewer",
        role="program_officer",outcome="request_revision",rationale="Clarify scope")
    with pytest.raises(GovernanceError):
        engine.resubmit_proposal(proposal_id="x",actor_id="other",
            changes={"purpose":"New scope"})
    result=engine.resubmit_proposal(proposal_id="x",actor_id="applicant",
        changes={"purpose":"Revised purpose"})
    assert result["revision"]==2 and result["status"].value=="submitted"
