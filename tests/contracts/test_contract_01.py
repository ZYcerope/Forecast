import pytest
from timber.foundation import GovernanceError
from tests.contracts.conftest import submit

def test_amount_must_be_positive_finite_and_cent_precision(engine):
    for amount in ("0","-1","2.345","NaN","Infinity"):
        with pytest.raises(GovernanceError):
            submit(engine,proposal_id="case-"+amount,amount=amount)
