import pytest
from timber.foundation import GovernanceError
from tests.contracts.conftest import submit

def test_submitter_cannot_review_their_own_proposal(engine):
    submit(engine)
    with pytest.raises(GovernanceError,match="submitter"):
        engine.record_decision(proposal_id="x",actor_id="applicant",
            role="program_officer",outcome="approve",rationale="Self review")
