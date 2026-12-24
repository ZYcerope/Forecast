from decimal import Decimal
import pytest
from timber.foundation import FoundationEngine, GovernancePolicy

@pytest.fixture
def engine():
    service=FoundationEngine(":memory:",policy=GovernancePolicy(
        finance_review_at=Decimal("50"),risk_review_at=Decimal("100"),
        trustee_review_at=Decimal("200")))
    service.register_program(program_id="p",name="Pilot programme",period="2027",
        budget_limit="10000.00",max_single_award="5000.00",currency="USD",
        allowed_categories=("general","research"))
    yield service
    service.close()

def submit(engine,*,proposal_id="x",amount="40.00",risk="low",
           due_diligence=False,category="general",submitter="applicant"):
    return engine.submit_proposal(proposal_id=proposal_id,program_id="p",
        applicant_org="Example applicant",title="Test proposal",
        purpose="A testable programme purpose",requested_amount=amount,
        currency="USD",submitted_by=submitter,risk_band=risk,category=category,
        due_diligence_complete=due_diligence)
