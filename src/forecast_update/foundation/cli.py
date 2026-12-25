"""CLI for the local Westminster programme workspace."""
from __future__ import annotations

import argparse
import json
from dataclasses import asdict, is_dataclass
from decimal import Decimal
from enum import Enum
from pathlib import Path

from .engine import FoundationEngine
from .models import DecisionOutcome, RiskBand
from .reporting import render_programme_dashboard


def _encode(value):
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, Enum):
        return value.value
    if is_dataclass(value):
        return asdict(value)
    raise TypeError(f"unsupported JSON value {type(value).__name__}")


def build_parser():
    parser = argparse.ArgumentParser(prog="forecast-update-foundation")
    parser.add_argument("--database", default="forecast-update-foundation.sqlite3")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init")
    commands.add_parser("verify-audit")
    report = commands.add_parser("report")
    report.add_argument("--program-id", required=True)
    dash = commands.add_parser("dashboard")
    dash.add_argument("--program-id", required=True)
    dash.add_argument("--output", default="artifacts/foundation-dashboard.html")
    reg = commands.add_parser("register-program")
    for field in ("program-id", "name", "period", "budget-limit"):
        reg.add_argument("--" + field, required=True)
    reg.add_argument("--currency", default="USD")
    reg.add_argument("--max-single-award")
    reg.add_argument("--categories", default="general")
    proposal = commands.add_parser("submit-proposal")
    for field in (
        "proposal-id",
        "program-id",
        "applicant-org",
        "title",
        "purpose",
        "amount",
        "currency",
        "submitted-by",
    ):
        proposal.add_argument("--" + field, required=True)
    proposal.add_argument("--risk-band", choices=[risk.value for risk in RiskBand], default="low")
    proposal.add_argument("--category", default="general")
    proposal.add_argument("--due-diligence-complete", action="store_true")
    decision = commands.add_parser("decide-proposal")
    for field in ("proposal-id", "actor-id", "rationale"):
        decision.add_argument("--" + field, required=True)
    decision.add_argument(
        "--role",
        choices=["program_officer", "finance_controller", "risk_officer", "trustee"],
        required=True,
    )
    decision.add_argument(
        "--outcome",
        choices=[item.value for item in DecisionOutcome],
        required=True,
    )
    conflict = commands.add_parser("declare-conflict")
    for field in ("proposal-id", "actor-id", "relationship"):
        conflict.add_argument("--" + field, required=True)
    return parser


def main():
    args = build_parser().parse_args()
    engine = FoundationEngine(args.database)
    try:
        if args.command == "init":
            result = {"status": "ready", "database": args.database}
        elif args.command == "verify-audit":
            result = asdict(engine.verify_audit_chain())
        elif args.command == "report":
            result = engine.programme_report(args.program_id)
        elif args.command == "dashboard":
            output = render_programme_dashboard(engine, args.program_id, args.output)
            result = {"output": str(output)}
        elif args.command == "register-program":
            result = engine.register_program(
                program_id=args.program_id,
                name=args.name,
                period=args.period,
                budget_limit=args.budget_limit,
                currency=args.currency,
                max_single_award=args.max_single_award,
                allowed_categories=tuple(args.categories.split(",")),
            )
        elif args.command == "submit-proposal":
            result = engine.submit_proposal(
                proposal_id=args.proposal_id,
                program_id=args.program_id,
                applicant_org=args.applicant_org,
                title=args.title,
                purpose=args.purpose,
                requested_amount=args.amount,
                currency=args.currency,
                submitted_by=args.submitted_by,
                risk_band=args.risk_band,
                category=args.category,
                due_diligence_complete=args.due_diligence_complete,
            )
        elif args.command == "decide-proposal":
            result = engine.record_decision(
                proposal_id=args.proposal_id,
                actor_id=args.actor_id,
                role=args.role,
                outcome=args.outcome,
                rationale=args.rationale,
            )
        else:
            engine.declare_conflict(
                proposal_id=args.proposal_id,
                actor_id=args.actor_id,
                relationship=args.relationship,
            )
            result = {"status": "conflict_recorded", "proposal_id": args.proposal_id}
        print(json.dumps(result, indent=2, default=_encode, allow_nan=False))
    finally:
        engine.close()


if __name__ == "__main__":
    main()
