"""Typed policy and lifecycle objects for the foundation workflow."""
from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum

class RiskBand(StrEnum):
    LOW="low"
    MODERATE="moderate"
    HIGH="high"
    CRITICAL="critical"

class ProposalStatus(StrEnum):
    SUBMITTED="submitted"
    UNDER_REVIEW="under_review"
    REVISION_REQUESTED="revision_requested"
    APPROVED="approved"
    REJECTED="rejected"

class DecisionOutcome(StrEnum):
    APPROVE="approve"
    REJECT="reject"
    REQUEST_REVISION="request_revision"

class GovernanceError(ValueError):
    """The requested operation violates a workflow control."""

class NotFoundError(GovernanceError):
    """A requested record does not exist."""

class BudgetExceededError(GovernanceError):
    """The proposal would exceed an approved budget ceiling."""

@dataclass(frozen=True, slots=True)
class GovernancePolicy:
    finance_review_at: Decimal=Decimal("5000.00")
    risk_review_at: Decimal=Decimal("25000.00")
    trustee_review_at: Decimal=Decimal("100000.00")

    def __post_init__(self):
        for field in ("finance_review_at","risk_review_at","trustee_review_at"):
            value=Decimal(str(getattr(self,field)))
            if not value.is_finite() or value<0:
                raise GovernanceError(f"{field} must be finite and non-negative")
            object.__setattr__(self,field,value)
        if not self.finance_review_at<=self.risk_review_at<=self.trustee_review_at:
            raise GovernanceError("approval thresholds must be ascending")

    def required_stages(self,amount: Decimal,risk: RiskBand)->tuple[str,...]:
        stages=["program"]
        if amount>=self.finance_review_at: stages.append("finance")
        if amount>=self.risk_review_at or risk in {RiskBand.HIGH,RiskBand.CRITICAL}: stages.append("risk")
        if amount>=self.trustee_review_at or risk is RiskBand.CRITICAL: stages.append("trustee")
        return tuple(stages)

ROLE_FOR_STAGE={"program":"program_officer","finance":"finance_controller",
                "risk":"risk_officer","trustee":"trustee"}

@dataclass(frozen=True, slots=True)
class AuditVerification:
    valid: bool
    events_checked: int
    head_hash: str
    broken_sequence: int|None=None
    reason: str|None=None
