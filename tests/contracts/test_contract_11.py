import pytest
from timber.foundation import GovernanceError
from tests.contracts.conftest import submit

def test_high_risk_approval_is_blocked_until_due_diligence(engine):
    submit(engine,risk="high",due_diligence=False)
    with pytest.raises(GovernanceError,match="due diligence"):
        engine.record_decision(proposal_id="x",actor_id="reviewer",
            role="program_officer",outcome="approve",rationale="Incomplete check")
