"""Typed controls for Westminster programme governance."""
from __future__ import annotations
from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum

class RiskBand(StrEnum):
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"

class ProposalStatus(StrEnum):
    SUBMITTED = "submitted"
    UNDER_REVIEW = "under_review"
    REVISION_REQUESTED = "revision_requested"
    APPROVED = "approved"
    REJECTED = "rejected"

class DecisionOutcome(StrEnum):
    APPROVE = "approve"
    REJECT = "reject"
    REQUEST_REVISION = "request_revision"

class GovernanceError(ValueError):
    """An operation violates the published workflow policy."""

class NotFoundError(GovernanceError):
    """A requested programme or proposal is absent."""

class BudgetExceededError(GovernanceError):
    """A commitment would exceed the approved programme ceiling."""

@dataclass(frozen=True, slots=True)
class GovernancePolicy:
    finance_review_at: Decimal = Decimal("5000.00")
    risk_review_at: Decimal = Decimal("25000.00")
    trustee_review_at: Decimal = Decimal("100000.00")

    def __post_init__(self):
        for key in ("finance_review_at", "risk_review_at", "trustee_review_at"):
            value = Decimal(str(getattr(self,key)))
            if not value.is_finite() or value < 0:
                raise GovernanceError(f"{key} must be finite and non-negative")
            object.__setattr__(self,key,value)
        if not self.finance_review_at <= self.risk_review_at <= self.trustee_review_at:
            raise GovernanceError("approval thresholds must be ascending")

    def required_stages(self, amount: Decimal, risk: RiskBand):
        stages = ["program"]
        if amount >= self.finance_review_at: stages.append("finance")
        if amount >= self.risk_review_at or risk in {RiskBand.HIGH,RiskBand.CRITICAL}: stages.append("risk")
        if amount >= self.trustee_review_at or risk is RiskBand.CRITICAL: stages.append("trustee")
        return tuple(stages)

ROLE_FOR_STAGE = {
    "program":"program_officer",
    "finance":"finance_controller",
    "risk":"risk_officer",
    "trustee":"trustee",
}

@dataclass(frozen=True, slots=True)
class AuditVerification:
    valid: bool
    events_checked: int
    head_hash: str
    broken_sequence: int | None = None
    reason: str | None = None
