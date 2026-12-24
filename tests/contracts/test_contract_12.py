import pytest
from timber.foundation import GovernanceError
from tests.contracts.conftest import submit

def test_conflicted_reviewer_must_abstain(engine):
    submit(engine)
    engine.declare_conflict(proposal_id="x",actor_id="reviewer",
        relationship="Declared financial relationship")
    with pytest.raises(GovernanceError,match="abstain"):
        engine.record_decision(proposal_id="x",actor_id="reviewer",
            role="program_officer",outcome="approve",rationale="Must abstain")
