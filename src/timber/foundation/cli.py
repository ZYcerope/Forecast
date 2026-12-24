"""Command-line operations for programme registration and oversight."""
from __future__ import annotations
import argparse
import json
from dataclasses import asdict, is_dataclass
from decimal import Decimal
from pathlib import Path
from enum import Enum
from .engine import FoundationEngine
from .models import DecisionOutcome, RiskBand
from .reporting import render_programme_dashboard

def _encode(value):
    if isinstance(value,Decimal): return str(value)
    if isinstance(value,Path): return str(value)
    if isinstance(value,Enum): return value.value
    if is_dataclass(value): return asdict(value)
    raise TypeError(f"unsupported JSON type: {type(value).__name__}")

def build_parser():
    parser=argparse.ArgumentParser(prog="timber-foundation")
    parser.add_argument("--database",default="westminster-foundation.sqlite3")
    commands=parser.add_subparsers(dest="command",required=True)
    commands.add_parser("init"); commands.add_parser("verify-audit")
    report=commands.add_parser("report"); report.add_argument("--program-id",required=True)
    dash=commands.add_parser("dashboard"); dash.add_argument("--program-id",required=True)
    dash.add_argument("--output",default="artifacts/foundation-dashboard.png")
    reg=commands.add_parser("register-program")
    for field in ("program-id","name","period","budget-limit"): reg.add_argument("--"+field,required=True)
    reg.add_argument("--currency",default="USD"); reg.add_argument("--max-single-award")
    reg.add_argument("--categories",default="general")
    sub=commands.add_parser("submit-proposal")
    for field in ("proposal-id","program-id","applicant-org","title","purpose","amount","currency","submitted-by"):
        sub.add_argument("--"+field,required=True)
    sub.add_argument("--risk-band",choices=[x.value for x in RiskBand],default="low")
    sub.add_argument("--category",default="general"); sub.add_argument("--due-diligence-complete",action="store_true")
    dec=commands.add_parser("decide-proposal")
    for field in ("proposal-id","actor-id","rationale"): dec.add_argument("--"+field,required=True)
    dec.add_argument("--role",choices=["program_officer","finance_controller","risk_officer","trustee"],required=True)
    dec.add_argument("--outcome",choices=[x.value for x in DecisionOutcome],required=True)
    conflict=commands.add_parser("declare-conflict")
    for field in ("proposal-id","actor-id","relationship"): conflict.add_argument("--"+field,required=True)
    return parser

def main():
    args=build_parser().parse_args()
    engine=FoundationEngine(args.database)
    try:
        if args.command=="init": result={"status":"ready","database":args.database}
        elif args.command=="verify-audit": result=asdict(engine.verify_audit_chain())
        elif args.command=="report": result=engine.programme_report(args.program_id)
        elif args.command=="dashboard":
            result={"output":str(render_programme_dashboard(engine,args.program_id,args.output))}
        elif args.command=="register-program":
            result=engine.register_program(program_id=args.program_id,name=args.name,period=args.period,
                budget_limit=args.budget_limit,currency=args.currency,max_single_award=args.max_single_award,
                allowed_categories=tuple(args.categories.split(",")))
        elif args.command=="submit-proposal":
            result=engine.submit_proposal(proposal_id=args.proposal_id,program_id=args.program_id,
                applicant_org=args.applicant_org,title=args.title,purpose=args.purpose,
                requested_amount=args.amount,currency=args.currency,submitted_by=args.submitted_by,
                risk_band=args.risk_band,category=args.category,due_diligence_complete=args.due_diligence_complete)
        elif args.command=="decide-proposal":
            result=engine.record_decision(proposal_id=args.proposal_id,actor_id=args.actor_id,
                role=args.role,outcome=args.outcome,rationale=args.rationale)
        else:
            engine.declare_conflict(proposal_id=args.proposal_id,actor_id=args.actor_id,relationship=args.relationship)
            result={"status":"conflict_recorded","proposal_id":args.proposal_id}
        print(json.dumps(result,indent=2,default=_encode))
    finally: engine.close()

if __name__=="__main__": main()
