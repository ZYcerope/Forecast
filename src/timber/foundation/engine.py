"""Transactional governance and tamper-evident audit journal.

This module models internal workflows. It does not hold assets, move money,
execute contracts, provide fiduciary services, or attest to legal incorporation.
"""
from __future__ import annotations
import hashlib
import json
import re
import sqlite3
import uuid
from contextlib import closing, contextmanager
from datetime import UTC, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any, Iterator
from .models import (
    AuditVerification, BudgetExceededError, DecisionOutcome, GovernanceError,
    GovernancePolicy, NotFoundError, ProposalStatus, RiskBand, ROLE_FOR_STAGE,
)

_GENESIS = "0" * 64
_CURRENCY = re.compile(r"^[A-Z]{3}$")

def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="microseconds")

def _canonical(value: Any) -> str:
    return json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False)

def _id(value: str, name: str) -> str:
    if not isinstance(value,str) or not value.strip() or len(value.strip()) > 80:
        raise GovernanceError(f"{name} must be non-empty and at most 80 characters")
    return value.strip()

def _text(value: str, name: str, limit: int=2000) -> str:
    if not isinstance(value,str) or not value.strip() or len(value.strip()) > limit:
        raise GovernanceError(f"{name} must be non-empty and at most {limit} characters")
    return value.strip()

def _money(value: Any, name: str="amount") -> Decimal:
    try: amount = Decimal(str(value))
    except (InvalidOperation,ValueError,TypeError) as exc:
        raise GovernanceError(f"{name} must be a decimal amount") from exc
    if not amount.is_finite() or amount <= 0 or amount.quantize(Decimal("0.01")) != amount:
        raise GovernanceError(f"{name} must be positive, finite, with at most two decimals")
    return amount.quantize(Decimal("0.01"))

def _currency(value: str) -> str:
    if not isinstance(value,str) or not _CURRENCY.fullmatch(value):
        raise GovernanceError("currency must be a three-letter uppercase code")
    return value

class FoundationEngine:
    """SQLite-backed programme, proposal, budget amendment, and audit service."""

    def __init__(self,database: str | Path="westminster-foundation.sqlite3",*,policy: GovernancePolicy|None=None):
        raw=str(database)
        self._memory=raw==":memory:"
        self._dsn=(f"file:timber-foundation-{uuid.uuid4().hex}?mode=memory&cache=shared"
                   if self._memory else str(Path(raw).expanduser().resolve()))
        self.policy=policy or GovernancePolicy()
        if not self._memory: Path(self._dsn).parent.mkdir(parents=True,exist_ok=True)
        self._keeper=self._connect() if self._memory else None
        self._initialize()

    def _connect(self):
        db=sqlite3.connect(self._dsn,uri=self._memory,timeout=30,isolation_level=None)
        db.row_factory=sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("PRAGMA busy_timeout=30000")
        return db

    @contextmanager
    def _tx(self) -> Iterator[sqlite3.Connection]:
        db=self._connect()
        try:
            db.execute("BEGIN IMMEDIATE")
            yield db
            db.execute("COMMIT")
        except Exception:
            if db.in_transaction: db.execute("ROLLBACK")
            raise
        finally: db.close()

    def _initialize(self):
        db=self._keeper or self._connect()
        try:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS programs(
              program_id TEXT PRIMARY KEY,name TEXT NOT NULL,period TEXT NOT NULL,
              budget_limit TEXT NOT NULL,max_single_award TEXT NOT NULL,currency TEXT NOT NULL,
              allowed_categories TEXT NOT NULL,active INTEGER NOT NULL CHECK(active IN(0,1)),
              created_at TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS proposals(
              proposal_id TEXT PRIMARY KEY,program_id TEXT NOT NULL REFERENCES programs(program_id),
              applicant_org TEXT NOT NULL,title TEXT NOT NULL,purpose TEXT NOT NULL,
              requested_amount TEXT NOT NULL,currency TEXT NOT NULL,
              risk_band TEXT NOT NULL CHECK(risk_band IN('low','moderate','high','critical')),
              category TEXT NOT NULL,submitted_by TEXT NOT NULL,
              due_diligence_complete INTEGER NOT NULL CHECK(due_diligence_complete IN(0,1)),
              status TEXT NOT NULL,revision INTEGER NOT NULL CHECK(revision>=1),
              created_at TEXT NOT NULL,updated_at TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS decisions(
              decision_id TEXT PRIMARY KEY,proposal_id TEXT NOT NULL REFERENCES proposals(proposal_id),
              revision INTEGER NOT NULL,stage TEXT NOT NULL,actor_id TEXT NOT NULL,role TEXT NOT NULL,
              outcome TEXT NOT NULL,rationale TEXT NOT NULL,created_at TEXT NOT NULL,
              UNIQUE(proposal_id,revision,stage));
            CREATE TABLE IF NOT EXISTS conflicts(
              conflict_id TEXT PRIMARY KEY,proposal_id TEXT NOT NULL REFERENCES proposals(proposal_id),
              revision INTEGER NOT NULL,actor_id TEXT NOT NULL,relationship TEXT NOT NULL,
              declared_at TEXT NOT NULL,UNIQUE(proposal_id,revision,actor_id));
            CREATE TABLE IF NOT EXISTS amendments(
              amendment_id TEXT PRIMARY KEY,program_id TEXT NOT NULL REFERENCES programs(program_id),
              proposed_budget TEXT NOT NULL,proposed_by TEXT NOT NULL,rationale TEXT NOT NULL,
              status TEXT NOT NULL,created_at TEXT NOT NULL,updated_at TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS amendment_decisions(
              decision_id TEXT PRIMARY KEY,amendment_id TEXT NOT NULL REFERENCES amendments(amendment_id),
              stage TEXT NOT NULL,actor_id TEXT NOT NULL,role TEXT NOT NULL,outcome TEXT NOT NULL,
              rationale TEXT NOT NULL,created_at TEXT NOT NULL,UNIQUE(amendment_id,stage));
            CREATE TABLE IF NOT EXISTS audit_events(
              sequence INTEGER PRIMARY KEY AUTOINCREMENT,event_id TEXT NOT NULL UNIQUE,
              event_type TEXT NOT NULL,aggregate_id TEXT NOT NULL,payload_json TEXT NOT NULL,
              occurred_at TEXT NOT NULL,previous_hash TEXT NOT NULL,event_hash TEXT NOT NULL UNIQUE);
            CREATE TRIGGER IF NOT EXISTS audit_no_update BEFORE UPDATE ON audit_events
              BEGIN SELECT RAISE(ABORT,'audit journal is append-only'); END;
            CREATE TRIGGER IF NOT EXISTS audit_no_delete BEFORE DELETE ON audit_events
              BEGIN SELECT RAISE(ABORT,'audit journal is append-only'); END;
            CREATE TRIGGER IF NOT EXISTS decisions_no_update BEFORE UPDATE ON decisions
              BEGIN SELECT RAISE(ABORT,'decisions are append-only'); END;
            CREATE TRIGGER IF NOT EXISTS decisions_no_delete BEFORE DELETE ON decisions
              BEGIN SELECT RAISE(ABORT,'decisions are append-only'); END;
            CREATE TRIGGER IF NOT EXISTS conflicts_no_update BEFORE UPDATE ON conflicts
              BEGIN SELECT RAISE(ABORT,'conflicts are append-only'); END;
            CREATE TRIGGER IF NOT EXISTS conflicts_no_delete BEFORE DELETE ON conflicts
              BEGIN SELECT RAISE(ABORT,'conflicts are append-only'); END;
            CREATE TRIGGER IF NOT EXISTS amendment_decisions_no_update BEFORE UPDATE ON amendment_decisions
              BEGIN SELECT RAISE(ABORT,'amendment decisions are append-only'); END;
            CREATE TRIGGER IF NOT EXISTS amendment_decisions_no_delete BEFORE DELETE ON amendment_decisions
              BEGIN SELECT RAISE(ABORT,'amendment decisions are append-only'); END;
            """)
        finally:
            if db is not self._keeper: db.close()

    def close(self):
        if self._keeper is not None:
            self._keeper.close()
            self._keeper=None

    @staticmethod
    def _event(db,kind,aggregate,payload):
        last=db.execute("SELECT event_hash FROM audit_events ORDER BY sequence DESC LIMIT 1").fetchone()
        event={"event_id":uuid.uuid4().hex,"event_type":kind,"aggregate_id":aggregate,
               "payload_json":_canonical(payload),"occurred_at":_now(),
               "previous_hash":last["event_hash"] if last else _GENESIS}
        digest=hashlib.sha256(_canonical(event).encode()).hexdigest()
        db.execute("INSERT INTO audit_events(event_id,event_type,aggregate_id,payload_json,occurred_at,previous_hash,event_hash) VALUES(?,?,?,?,?,?,?)",
                   (*event.values(),digest))

    def register_program(self,*,program_id,name,period,budget_limit,currency="USD",
                         max_single_award=None,allowed_categories=("general",),active=True):
        pid=_id(program_id,"program_id")
        name=_text(name,"name",160); period=_text(period,"period",40)
        budget=_money(budget_limit,"budget_limit")
        maximum=_money(max_single_award if max_single_award is not None else budget,"max_single_award")
        curr=_currency(currency)
        categories=sorted({_id(x,"category").lower() for x in allowed_categories})
        if not categories or maximum>budget or not isinstance(active,bool):
            raise GovernanceError("programme categories, award ceiling, or active flag are invalid")
        with self._tx() as db:
            db.execute("INSERT INTO programs VALUES(?,?,?,?,?,?,?,?,?)",
                (pid,name,period,str(budget),str(maximum),curr,_canonical(categories),int(active),_now()))
            self._event(db,"program.registered",pid,{"name":name,"period":period,
                "budget_limit":str(budget),"currency":curr,"categories":categories,"active":active})
        return self.get_program(pid)

    def get_program(self,program_id):
        with closing(self._connect()) as db:
            row=db.execute("SELECT * FROM programs WHERE program_id=?",(program_id,)).fetchone()
        if row is None: raise NotFoundError(f"programme not found: {program_id}")
        return {**dict(row),"budget_limit":Decimal(row["budget_limit"]),
            "max_single_award":Decimal(row["max_single_award"]),
            "allowed_categories":json.loads(row["allowed_categories"]),"active":bool(row["active"])}

    def submit_proposal(self,*,proposal_id,program_id,applicant_org,title,purpose,
                        requested_amount,currency,submitted_by,risk_band=RiskBand.LOW,
                        category="general",due_diligence_complete=False):
        pid=_id(proposal_id,"proposal_id"); applicant=_text(applicant_org,"applicant_org",180)
        title=_text(title,"title",180); purpose=_text(purpose,"purpose")
        submitter=_id(submitted_by,"submitted_by"); amount=_money(requested_amount)
        curr=_currency(currency); category=_id(category,"category").lower()
        try: risk=RiskBand(risk_band)
        except (TypeError,ValueError) as exc: raise GovernanceError("invalid risk band") from exc
        if not isinstance(due_diligence_complete,bool): raise GovernanceError("due diligence flag must be boolean")
        now=_now()
        with self._tx() as db:
            program=db.execute("SELECT * FROM programs WHERE program_id=?",(program_id,)).fetchone()
            if program is None: raise NotFoundError(f"programme not found: {program_id}")
            if not program["active"]: raise GovernanceError("cannot submit to an inactive programme")
            if curr!=program["currency"]: raise GovernanceError("proposal currency must match programme currency")
            if amount>Decimal(program["max_single_award"]): raise GovernanceError("requested amount exceeds single-award ceiling")
            if category not in json.loads(program["allowed_categories"]): raise GovernanceError("category is not enabled")
            db.execute("INSERT INTO proposals VALUES(?,?,?,?,?,?,?,?,?,?,?,?,1,?,?)",
                (pid,program_id,applicant,title,purpose,str(amount),curr,risk.value,category,submitter,
                 int(due_diligence_complete),ProposalStatus.SUBMITTED.value,now,now))
            self._event(db,"proposal.submitted",pid,{"program_id":program_id,"amount":str(amount),
                "currency":curr,"risk":risk.value,"category":category,"revision":1,"submitted_by":submitter})
        return self.get_proposal(pid)

    def get_proposal(self,proposal_id):
        with closing(self._connect()) as db:
            row=db.execute("SELECT * FROM proposals WHERE proposal_id=?",(proposal_id,)).fetchone()
        if row is None: raise NotFoundError(f"proposal not found: {proposal_id}")
        return {**dict(row),"requested_amount":Decimal(row["requested_amount"]),
            "risk_band":RiskBand(row["risk_band"]),"status":ProposalStatus(row["status"]),
            "due_diligence_complete":bool(row["due_diligence_complete"])}

    def required_stages(self,proposal_id):
        p=self.get_proposal(proposal_id)
        return self.policy.required_stages(p["requested_amount"],p["risk_band"])

    def declare_conflict(self,*,proposal_id,actor_id,relationship):
        actor=_id(actor_id,"actor_id"); relation=_text(relationship,"relationship",500)
        with self._tx() as db:
            p=db.execute("SELECT * FROM proposals WHERE proposal_id=?",(proposal_id,)).fetchone()
            if p is None: raise NotFoundError(f"proposal not found: {proposal_id}")
            if p["status"] in {"approved","rejected"}: raise GovernanceError("proposal is terminal")
            prior=db.execute("SELECT 1 FROM decisions WHERE proposal_id=? AND revision=? AND actor_id=?",
                (proposal_id,p["revision"],actor)).fetchone()
            if prior: raise GovernanceError("conflict must be declared before a decision")
            db.execute("INSERT INTO conflicts VALUES(?,?,?,?,?,?)",
                (uuid.uuid4().hex,proposal_id,p["revision"],actor,relation,_now()))
            self._event(db,"conflict.declared",proposal_id,{"actor_id":actor,"revision":p["revision"]})

    def record_decision(self,*,proposal_id,actor_id,role,outcome,rationale):
        actor=_id(actor_id,"actor_id"); reason=_text(rationale,"rationale",1500)
        try: decision=DecisionOutcome(outcome)
        except (TypeError,ValueError) as exc: raise GovernanceError("invalid decision outcome") from exc
        if role not in ROLE_FOR_STAGE.values(): raise GovernanceError("unrecognised governance role")
        with self._tx() as db:
            p=db.execute("SELECT * FROM proposals WHERE proposal_id=?",(proposal_id,)).fetchone()
            if p is None: raise NotFoundError(f"proposal not found: {proposal_id}")
            if p["status"] in {"approved","rejected"}: raise GovernanceError("terminal proposal cannot receive decisions")
            if p["status"]=="revision_requested": raise GovernanceError("applicant must resubmit before review")
            if actor==p["submitted_by"]: raise GovernanceError("submitter cannot review own proposal")
            rev=p["revision"]
            conflict=db.execute("SELECT 1 FROM conflicts WHERE proposal_id=? AND revision=? AND actor_id=?",
                (proposal_id,rev,actor)).fetchone()
            if conflict: raise GovernanceError("conflicted reviewer must abstain")
            stage=next((s for s,r in ROLE_FOR_STAGE.items() if r==role),None)
            required=self.policy.required_stages(Decimal(p["requested_amount"]),RiskBand(p["risk_band"]))
            if stage not in required: raise GovernanceError("review role is not required")
            exists=db.execute("SELECT 1 FROM decisions WHERE proposal_id=? AND revision=? AND stage=?",
                (proposal_id,rev,stage)).fetchone()
            if exists: raise GovernanceError("stage already decided for this revision")
            same=db.execute("SELECT 1 FROM decisions WHERE proposal_id=? AND revision=? AND actor_id=? AND outcome='approve'",
                (proposal_id,rev,actor)).fetchone()
            if same: raise GovernanceError("reviewers must be independent across approval stages")
            risk=RiskBand(p["risk_band"])
            if decision is DecisionOutcome.APPROVE and risk in {RiskBand.HIGH,RiskBand.CRITICAL} and not p["due_diligence_complete"]:
                raise GovernanceError("high-risk proposals require due diligence")
            db.execute("INSERT INTO decisions VALUES(?,?,?,?,?,?,?,?,?)",
                (uuid.uuid4().hex,proposal_id,rev,stage,actor,role,decision.value,reason,_now()))
            if decision is DecisionOutcome.REJECT: status=ProposalStatus.REJECTED
            elif decision is DecisionOutcome.REQUEST_REVISION: status=ProposalStatus.REVISION_REQUESTED
            else:
                done={r["stage"] for r in db.execute("SELECT stage FROM decisions WHERE proposal_id=? AND revision=? AND outcome='approve'",
                    (proposal_id,rev)).fetchall()}
                if set(required).issubset(done):
                    rows=db.execute("SELECT requested_amount FROM proposals WHERE program_id=? AND status='approved'",
                        (p["program_id"],)).fetchall()
                    committed=sum((Decimal(x["requested_amount"]) for x in rows),Decimal("0.00"))
                    program=db.execute("SELECT budget_limit FROM programs WHERE program_id=?",(p["program_id"],)).fetchone()
                    if committed+Decimal(p["requested_amount"])>Decimal(program["budget_limit"]):
                        raise BudgetExceededError("approval exceeds programme budget ceiling")
                    status=ProposalStatus.APPROVED
                else: status=ProposalStatus.UNDER_REVIEW
            db.execute("UPDATE proposals SET status=?,updated_at=? WHERE proposal_id=?",
                (status.value,_now(),proposal_id))
            self._event(db,"proposal.decision_recorded",proposal_id,{"revision":rev,"stage":stage,
                "actor_id":actor,"role":role,"outcome":decision.value,"status":status.value})
        return self.get_proposal(proposal_id)

    def resubmit_proposal(self,*,proposal_id,actor_id,changes):
        actor=_id(actor_id,"actor_id")
        allowed={"purpose","requested_amount","risk_band","category","due_diligence_complete"}
        if not isinstance(changes,dict) or not changes or set(changes)-allowed:
            raise GovernanceError("resubmission has unsupported or empty changes")
        with self._tx() as db:
            p=db.execute("SELECT * FROM proposals WHERE proposal_id=?",(proposal_id,)).fetchone()
            if p is None: raise NotFoundError(f"proposal not found: {proposal_id}")
            if p["status"]!="revision_requested" or actor!=p["submitted_by"]:
                raise GovernanceError("only original applicant may resubmit a revision-requested proposal")
            values={}
            for key,value in changes.items():
                if key=="purpose": values[key]=_text(value,key)
                elif key=="requested_amount": values[key]=str(_money(value,key))
                elif key=="risk_band":
                    try: values[key]=RiskBand(value).value
                    except (TypeError,ValueError) as exc: raise GovernanceError("invalid risk band") from exc
                elif key=="category": values[key]=_id(value,key).lower()
                elif key=="due_diligence_complete":
                    if not isinstance(value,bool): raise GovernanceError("due diligence flag must be boolean")
                    values[key]=int(value)
            program=db.execute("SELECT * FROM programs WHERE program_id=?",(p["program_id"],)).fetchone()
            if "requested_amount" in values and Decimal(values["requested_amount"])>Decimal(program["max_single_award"]):
                raise GovernanceError("revised amount exceeds single-award ceiling")
            if "category" in values and values["category"] not in json.loads(program["allowed_categories"]):
                raise GovernanceError("revised category is not enabled")
            assignments=",".join(f"{k}=?" for k in values)
            db.execute(f"UPDATE proposals SET {assignments},revision=revision+1,status='submitted',updated_at=? WHERE proposal_id=?",
                (*values.values(),_now(),proposal_id))
            self._event(db,"proposal.resubmitted",proposal_id,{"revision":p["revision"]+1,
                "changed_fields":sorted(values),"submitted_by":actor})
        return self.get_proposal(proposal_id)

    def propose_budget_amendment(self,*,amendment_id,program_id,proposed_budget,proposed_by,rationale):
        aid=_id(amendment_id,"amendment_id"); proposer=_id(proposed_by,"proposed_by")
        budget=_money(proposed_budget,"proposed_budget"); reason=_text(rationale,"rationale",1500)
        with self._tx() as db:
            p=db.execute("SELECT * FROM programs WHERE program_id=?",(program_id,)).fetchone()
            if p is None: raise NotFoundError(f"programme not found: {program_id}")
            rows=db.execute("SELECT requested_amount FROM proposals WHERE program_id=? AND status='approved'",
                (program_id,)).fetchall()
            used=sum((Decimal(x["requested_amount"]) for x in rows),Decimal("0.00"))
            if budget<used: raise BudgetExceededError("new limit cannot undercut existing commitments")
            if budget==Decimal(p["budget_limit"]): raise GovernanceError("new limit must differ from current budget")
            now=_now()
            db.execute("INSERT INTO amendments VALUES(?,?,?,?,?,'pending',?,?)",
                (aid,program_id,str(budget),proposer,reason,now,now))
            self._event(db,"budget.amendment_proposed",aid,{"program_id":program_id,
                "proposed_budget":str(budget),"proposed_by":proposer})
        return self.get_budget_amendment(aid)

    def get_budget_amendment(self,amendment_id):
        with closing(self._connect()) as db:
            row=db.execute("SELECT * FROM amendments WHERE amendment_id=?",(amendment_id,)).fetchone()
            decisions=db.execute("SELECT stage,actor_id,outcome,rationale,created_at FROM amendment_decisions WHERE amendment_id=?",
                (amendment_id,)).fetchall()
        if row is None: raise NotFoundError(f"amendment not found: {amendment_id}")
        return {**dict(row),"proposed_budget":Decimal(row["proposed_budget"]),
            "decisions":[dict(x) for x in decisions]}

    def review_budget_amendment(self,*,amendment_id,actor_id,role,outcome,rationale):
        actor=_id(actor_id,"actor_id"); reason=_text(rationale,"rationale",1500)
        stage={"finance_controller":"finance","trustee":"trustee"}.get(role)
        if stage is None or outcome not in {"approve","reject"}:
            raise GovernanceError("amendment needs finance_controller or trustee approve/reject")
        with self._tx() as db:
            a=db.execute("SELECT * FROM amendments WHERE amendment_id=?",(amendment_id,)).fetchone()
            if a is None: raise NotFoundError(f"amendment not found: {amendment_id}")
            if a["status"] in {"approved","rejected"}: raise GovernanceError("amendment is terminal")
            if actor==a["proposed_by"]: raise GovernanceError("proposer cannot review own amendment")
            exists=db.execute("SELECT 1 FROM amendment_decisions WHERE amendment_id=? AND stage=?",
                (amendment_id,stage)).fetchone()
            if exists: raise GovernanceError("amendment stage already decided")
            same=db.execute("SELECT 1 FROM amendment_decisions WHERE amendment_id=? AND actor_id=? AND outcome='approve'",
                (amendment_id,actor)).fetchone()
            if same: raise GovernanceError("finance and trustee approvals need independent reviewers")
            db.execute("INSERT INTO amendment_decisions VALUES(?,?,?,?,?,?,?,?)",
                (uuid.uuid4().hex,amendment_id,stage,actor,role,outcome,reason,_now()))
            if outcome=="reject": status="rejected"
            else:
                approvals={x["stage"] for x in db.execute(
                    "SELECT stage FROM amendment_decisions WHERE amendment_id=? AND outcome='approve'",
                    (amendment_id,)).fetchall()}
                if approvals=={"finance","trustee"}:
                    old=db.execute("SELECT max_single_award FROM programs WHERE program_id=?",
                        (a["program_id"],)).fetchone()
                    committed=db.execute("SELECT requested_amount FROM proposals WHERE program_id=? AND status='approved'",
                        (a["program_id"],)).fetchall()
                    used=sum((Decimal(x["requested_amount"]) for x in committed),Decimal("0.00"))
                    new=Decimal(a["proposed_budget"])
                    if new<used: raise BudgetExceededError("new limit is below commitments")
                    db.execute("UPDATE programs SET budget_limit=?,max_single_award=? WHERE program_id=?",
                        (str(new),str(min(Decimal(old["max_single_award"]),new)),a["program_id"]))
                    status="approved"
                else: status="under_review"
            db.execute("UPDATE amendments SET status=?,updated_at=? WHERE amendment_id=?",
                (status,_now(),amendment_id))
            self._event(db,"budget.amendment_decided",amendment_id,{"stage":stage,
                "actor_id":actor,"role":role,"outcome":outcome,"status":status})
        return self.get_budget_amendment(amendment_id)

    def budget_summary(self,program_id):
        program=self.get_program(program_id)
        with closing(self._connect()) as db:
            rows=db.execute("SELECT requested_amount,status FROM proposals WHERE program_id=?",
                (program_id,)).fetchall()
        committed=sum((Decimal(x["requested_amount"]) for x in rows if x["status"]=="approved"),Decimal("0.00"))
        return {"program_id":program_id,"currency":program["currency"],"budget_limit":program["budget_limit"],
            "committed":committed,"available":program["budget_limit"]-committed,"proposal_count":len(rows),
            "open_count":sum(x["status"] in {"submitted","under_review","revision_requested"} for x in rows)}

    def programme_report(self,program_id):
        result=self.budget_summary(program_id)
        with closing(self._connect()) as db:
            status=db.execute("SELECT status,COUNT(*) n FROM proposals WHERE program_id=? GROUP BY status",
                (program_id,)).fetchall()
            risk=db.execute("SELECT risk_band,COUNT(*) n FROM proposals WHERE program_id=? GROUP BY risk_band",
                (program_id,)).fetchall()
            amendments=db.execute("SELECT status,COUNT(*) n FROM amendments WHERE program_id=? GROUP BY status",
                (program_id,)).fetchall()
            events=db.execute("SELECT COUNT(*) n FROM audit_events").fetchone()["n"]
        result.update({"status_counts":{x["status"]:int(x["n"]) for x in status},
            "risk_counts":{x["risk_band"]:int(x["n"]) for x in risk},
            "amendment_counts":{x["status"]:int(x["n"]) for x in amendments},
            "audit_events":int(events),"utilisation_pct":float(result["committed"]/result["budget_limit"]*100)})
        return result

    def list_audit_events(self,*,limit=1000):
        if not isinstance(limit,int) or not 1<=limit<=10000: raise GovernanceError("limit must be 1..10000")
        with closing(self._connect()) as db:
            rows=db.execute("SELECT * FROM audit_events ORDER BY sequence LIMIT ?",(limit,)).fetchall()
        return [{**dict(x),"payload":json.loads(x["payload_json"])} for x in rows]

    def verify_audit_chain(self):
        with closing(self._connect()) as db:
            rows=db.execute("SELECT * FROM audit_events ORDER BY sequence").fetchall()
        previous=_GENESIS; checked=0
        for number,row in enumerate(rows,start=1):
            event={"event_id":row["event_id"],"event_type":row["event_type"],
                "aggregate_id":row["aggregate_id"],"payload_json":row["payload_json"],
                "occurred_at":row["occurred_at"],"previous_hash":row["previous_hash"]}
            digest=hashlib.sha256(_canonical(event).encode()).hexdigest()
            if row["sequence"]!=number or row["previous_hash"]!=previous or row["event_hash"]!=digest:
                return AuditVerification(False,checked,previous,number,"sequence or hash mismatch")
            previous=row["event_hash"]; checked+=1
        return AuditVerification(True,checked,previous)
