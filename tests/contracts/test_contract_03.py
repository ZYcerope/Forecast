import pytest
from timber.foundation import GovernanceError
from tests.contracts.conftest import submit

def test_single_award_ceiling_is_checked_at_intake(engine):
    with pytest.raises(GovernanceError,match="ceiling"):
        submit(engine,amount="5000.01")
