import pytest
from timber.foundation import GovernanceError
from tests.contracts.conftest import submit

def test_role_not_required_by_policy_cannot_create_an_approval(engine):
    submit(engine,amount="40")
    with pytest.raises(GovernanceError,match="not required"):
        engine.record_decision(proposal_id="x",actor_id="finance",
            role="finance_controller",outcome="approve",rationale="Wrong stage")
