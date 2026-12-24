import pytest
from timber.foundation import GovernanceError
from tests.contracts.conftest import submit

def test_one_reviewer_cannot_satisfy_multiple_stages(engine):
    submit(engine,amount="150")
    engine.record_decision(proposal_id="x",actor_id="same-person",role="program_officer",
        outcome="approve",rationale="First stage")
    with pytest.raises(GovernanceError,match="independent"):
        engine.record_decision(proposal_id="x",actor_id="same-person",role="finance_controller",
            outcome="approve",rationale="Second stage")
