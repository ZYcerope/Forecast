import pytest
from timber.foundation import GovernanceError
from tests.contracts.conftest import submit

def test_resubmitted_amount_is_rechecked_against_award_ceiling(engine):
    submit(engine)
    engine.record_decision(proposal_id="x",actor_id="reviewer",
        role="program_officer",outcome="request_revision",rationale="Rework scope")
    with pytest.raises(GovernanceError,match="ceiling"):
        engine.resubmit_proposal(proposal_id="x",actor_id="applicant",
            changes={"requested_amount":"6000"})
