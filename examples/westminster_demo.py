"""Run a complete local governance workflow demonstration."""
from __future__ import annotations
import json
from dataclasses import asdict
from timber.foundation import FoundationEngine

def main():
    engine=FoundationEngine(":memory:")
    try:
        engine.register_program(program_id="community-2027",name="Community Research",
            period="2027",budget_limit="250000",max_single_award="50000",
            allowed_categories=("research","education","community"))
        engine.submit_proposal(proposal_id="proposal-001",program_id="community-2027",
            applicant_org="Northfield Research Collective",title="Community data literacy",
            purpose="Deliver accessible research and education sessions.",requested_amount="12000",
            currency="USD",submitted_by="applicant-001",risk_band="moderate",category="education")
        engine.record_decision(proposal_id="proposal-001",actor_id="programme-reviewer",
            role="program_officer",outcome="approve",rationale="Scope and eligibility reviewed.")
        engine.record_decision(proposal_id="proposal-001",actor_id="finance-reviewer",
            role="finance_controller",outcome="approve",rationale="Budget and controls reviewed.")
        print(json.dumps(engine.programme_report("community-2027"),default=str,indent=2))
        print(json.dumps(asdict(engine.verify_audit_chain()),indent=2))
    finally:
        engine.close()

if __name__ == "__main__":
    main()
