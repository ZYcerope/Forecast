import pytest
from timber.foundation import GovernanceError

def test_currency_code_and_programme_currency_are_enforced(engine):
    with pytest.raises(GovernanceError,match="currency"):
        engine.submit_proposal(proposal_id="x",program_id="p",applicant_org="A",
            title="T",purpose="P",requested_amount="10",currency="EUR",submitted_by="u")
    with pytest.raises(GovernanceError):
        engine.submit_proposal(proposal_id="y",program_id="p",applicant_org="A",
            title="T",purpose="P",requested_amount="10",currency="usd",submitted_by="u")
