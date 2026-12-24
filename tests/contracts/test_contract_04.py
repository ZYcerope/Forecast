import pytest
from timber.foundation import FoundationEngine, GovernanceError

def test_inactive_programme_cannot_accept_an_application():
    service=FoundationEngine(":memory:")
    try:
        service.register_program(program_id="paused",name="Paused",period="2027",
            budget_limit="1000",active=False)
        with pytest.raises(GovernanceError,match="inactive"):
            service.submit_proposal(proposal_id="x",program_id="paused",
                applicant_org="A",title="T",purpose="P",requested_amount="10",
                currency="USD",submitted_by="u")
    finally:
        service.close()
