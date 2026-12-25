"""SQLite-backed programme governance with transactional decisions and hash-linked audit.

This is a software workflow reference. It does not hold assets, execute contracts,
provide fiduciary services, move money, or attest to legal incorporation.
"""
from __future__ import annotations
import hashlib
import json
import os
import re
import sqlite3
import stat
import uuid
from contextlib import closing,contextmanager
from datetime import UTC,datetime
from decimal import Decimal,InvalidOperation
from pathlib import Path
from typing import Any
from collections.abc import Iterator
from .models import (AuditVerification,BudgetExceededError,DecisionOutcome,
    GovernanceError,GovernancePolicy,NotFoundError,ProposalStatus,RiskBand,ROLE_FOR_STAGE)

_GENESIS="0"*64
_CURRENCY=re.compile(r"^[A-Z]{3}$")

def _now()->str:
    return datetime.now(UTC).isoformat(timespec="microseconds")

def _canonical(value: Any)->str:
    """Serialise audit payloads deterministically and reject NaN and Infinity."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)

def _identity(value: str,field: str)->str:
    if not isinstance(value,str) or not value.strip() or len(value.strip())>80:
        raise GovernanceError(f"{field} must be non-empty and at most 80 characters")
    return value.strip()

def _text(value: str,field: str,limit: int=2000)->str:
    if not isinstance(value,str) or not value.strip() or len(value.strip())>limit:
        raise GovernanceError(f"{field} must be non-empty and at most {limit} characters")
    return value.strip()

def _money(value: Any,field: str="amount")->Decimal:
    """Parse a cent-precision decimal without leaking Decimal context exceptions."""
    try:
        amount = Decimal(str(value))
        if not amount.is_finite() or amount <= 0:
            raise GovernanceError(f"{field} must be positive and finite")
        rounded = amount.quantize(Decimal("0.01"))
    except (InvalidOperation, TypeError, ValueError, OverflowError) as exc:
        raise GovernanceError(f"{field} must be a finite decimal amount") from exc
    if rounded != amount:
        raise GovernanceError(f"{field} must use at most two decimal places")
    return rounded

def _currency(value: str)->str:
    if not isinstance(value,str) or not _CURRENCY.fullmatch(value):
        raise GovernanceError("currency must be a three-letter uppercase code")
    return value

class FoundationEngine:
    """Transactional service for programmes, proposals, amendments, and audit events."""

    def __init__(self,database: str|Path="westminster-foundation.sqlite3",
                 *,policy: GovernancePolicy|None=None):
        raw = str(database)
        self._memory = raw == ":memory:"
        if self._memory:
            self._dsn = f"file:forecast_update-{uuid.uuid4().hex}?mode=memory&cache=shared"
        else:
            supplied = Path(raw).expanduser()
            if supplied.name in {"", ".", ".."} or supplied.is_symlink():
                raise GovernanceError("database path must be a regular non-symlink file")
            parent = supplied.parent.resolve()
            parent.mkdir(parents=True, exist_ok=True, mode=0o700)
            database_path = parent / supplied.name
            flags = os.O_RDWR | os.O_CREAT | getattr(os, "O_CLOEXEC", 0)
            flags |= getattr(os, "O_NOFOLLOW", 0)
            descriptor = None
            try:
                descriptor = os.open(database_path, flags, 0o600)
                if not stat.S_ISREG(os.fstat(descriptor).st_mode):
                    raise GovernanceError("database path must reference a regular file")
                if os.name == "posix":
                    os.fchmod(descriptor, stat.S_IRUSR | stat.S_IWUSR)
            except OSError as exc:
                raise GovernanceError(
                    "database file cannot be opened safely; check path, permissions, and symlinks"
                ) from exc
            finally:
                if descriptor is not None:
                    os.close(descriptor)
            self._dsn = str(database_path)
        self.policy = policy or GovernancePolicy()
        self._keeper = self._connect() if self._memory else None
        self._initialize()

    def _connect(self)->sqlite3.Connection:
        db=sqlite3.connect(self._dsn,uri=self._memory,timeout=30,isolation_level=None)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("PRAGMA busy_timeout=30000")
        db.execute("PRAGMA trusted_schema=OFF")
        db.execute("PRAGMA secure_delete=ON")
        return db

    @contextmanager
    def _tx(self)->Iterator[sqlite3.Connection]:
        db=self._connect()
        try:
            db.execute("BEGIN IMMEDIATE")
            yield db
            db.execute("COMMIT")
        except Exception:
            if db.in_transaction: db.execute("ROLLBACK")
            raise
        finally:
            db.close()

    def _initialize(self)->None:
        db=self._keeper or self._connect()
        try:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS programs(
              program_id TEXT PRIMARY KEY,name TEXT NOT NULL,period TEXT NOT NULL,
              budget_limit TEXT NOT NULL,max_single_award TEXT NOT NULL,currency TEXT NOT NULL,
              categories_json TEXT NOT NULL,active INTEGER NOT NULL CHECK(active IN(0,1)),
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

    def close(self)->None:
        if self._keeper is not None:
            self._keeper.close()
            self._keeper=None

    @staticmethod
    def _append_event(db: sqlite3.Connection,event_type: str,aggregate_id: str,
                      payload: dict[str,Any])->None:
        previous=db.execute("SELECT event_hash FROM audit_events ORDER BY sequence DESC LIMIT 1").fetchone()
        event={"event_id":uuid.uuid4().hex,"event_type":event_type,"aggregate_id":aggregate_id,
               "payload_json":_canonical(payload),"occurred_at":_now(),
               "previous_hash":previous["event_hash"] if previous else _GENESIS}
        digest=hashlib.sha256(_canonical(event).encode()).hexdigest()
        db.execute("INSERT INTO audit_events(event_id,event_type,aggregate_id,payload_json,"
                   "occurred_at,previous_hash,event_hash) VALUES(?,?,?,?,?,?,?)",
                   (*event.values(),digest))

    def register_program(self,*,program_id: str,name: str,period: str,budget_limit: Any,
                         currency: str="USD",max_single_award: Any|None=None,
                         allowed_categories: tuple[str,...]|list[str]=("general",),
                         active: bool=True)->dict[str,Any]:
        pid=_identity(program_id,"program_id")
        label=_text(name,"name",160)
        period_value=_text(period,"period",40)
        budget=_money(budget_limit,"budget_limit")
        maximum=_money(max_single_award if max_single_award is not None else budget,"max_single_award")
        curr=_currency(currency)
        categories=sorted({_identity(item,"category").lower() for item in allowed_categories})
        if not categories or maximum>budget or not isinstance(active,bool):
            raise GovernanceError("categories, award ceiling, or active flag is invalid")
        with self._tx() as db:
            db.execute("INSERT INTO programs VALUES(?,?,?,?,?,?,?,?,?)",
                (pid,label,period_value,str(budget),str(maximum),curr,
                 _canonical(categories),int(active),_now()))
            self._append_event(db,"program.registered",pid,{
                "name":label,"period":period_value,"budget_limit":str(budget),
                "currency":curr,"categories":categories,"active":active})
        return self.get_program(pid)

    def get_program(self,program_id: str)->dict[str,Any]:
        with closing(self._connect()) as db:
            row=db.execute("SELECT * FROM programs WHERE program_id=?",(program_id,)).fetchone()
        if row is None: raise NotFoundError(f"programme not found: {program_id}")
        return {**dict(row),"budget_limit":Decimal(row["budget_limit"]),
                "max_single_award":Decimal(row["max_single_award"]),
                "allowed_categories":json.loads(row["categories_json"]),
                "active":bool(row["active"])}

    def submit_proposal(self,*,proposal_id: str,program_id: str,applicant_org: str,
                        title: str,purpose: str,requested_amount: Any,currency: str,
                        submitted_by: str,risk_band: RiskBand|str=RiskBand.LOW,
                        category: str="general",due_diligence_complete: bool=False)->dict[str,Any]:
        pid=_identity(proposal_id,"proposal_id")
        applicant=_text(applicant_org,"applicant_org",180)
        title_value=_text(title,"title",180)
        purpose_value=_text(purpose,"purpose")
        submitter=_identity(submitted_by,"submitted_by")
        amount=_money(requested_amount)
        curr=_currency(currency)
        category_value=_identity(category,"category").lower()
        try: risk=RiskBand(risk_band)
        except (ValueError,TypeError) as exc: raise GovernanceError("invalid risk band") from exc
        if not isinstance(due_diligence_complete,bool):
            raise GovernanceError("due-diligence flag must be boolean")
        now=_now()
        with self._tx() as db:
            program=db.execute("SELECT * FROM programs WHERE program_id=?",(program_id,)).fetchone()
            if program is None: raise NotFoundError(f"programme not found: {program_id}")
            if not program["active"]: raise GovernanceError("programme is inactive")
            if curr!=program["currency"]: raise GovernanceError("currency must match programme")
            if amount>Decimal(program["max_single_award"]):
                raise GovernanceError("requested amount exceeds single-award ceiling")
            if category_value not in json.loads(program["categories_json"]):
                raise GovernanceError("category is not allowed for this programme")
            db.execute("INSERT INTO proposals VALUES(?,?,?,?,?,?,?,?,?,?,?,?,1,?,?)",
                (pid,program_id,applicant,title_value,purpose_value,str(amount),curr,risk.value,
                 category_value,submitter,int(due_diligence_complete),
                 ProposalStatus.SUBMITTED.value,now,now))
            self._append_event(db,"proposal.submitted",pid,{
                "program_id":program_id,"amount":str(amount),"currency":curr,
                "risk":risk.value,"category":category_value,"revision":1,
                "submitted_by":submitter})
        return self.get_proposal(pid)

    def get_proposal(self,proposal_id: str)->dict[str,Any]:
        with closing(self._connect()) as db:
            row=db.execute("SELECT * FROM proposals WHERE proposal_id=?",(proposal_id,)).fetchone()
        if row is None: raise NotFoundError(f"proposal not found: {proposal_id}")
        return {**dict(row),"requested_amount":Decimal(row["requested_amount"]),
                "risk_band":RiskBand(row["risk_band"]),
                "status":ProposalStatus(row["status"]),
                "due_diligence_complete":bool(row["due_diligence_complete"])}

    def required_stages(self,proposal_id: str)->tuple[str,...]:
        proposal=self.get_proposal(proposal_id)
        return self.policy.required_stages(proposal["requested_amount"],proposal["risk_band"])

    def declare_conflict(self,*,proposal_id: str,actor_id: str,relationship: str)->None:
        actor=_identity(actor_id,"actor_id")
        note=_text(relationship,"relationship",500)
        with self._tx() as db:
            proposal=db.execute("SELECT * FROM proposals WHERE proposal_id=?",(proposal_id,)).fetchone()
            if proposal is None: raise NotFoundError(f"proposal not found: {proposal_id}")
            if proposal["status"] in {"approved","rejected"}:
                raise GovernanceError("terminal proposal cannot receive a new conflict declaration")
            prior=db.execute("SELECT 1 FROM decisions WHERE proposal_id=? AND revision=? AND actor_id=?",
                (proposal_id,proposal["revision"],actor)).fetchone()
            if prior: raise GovernanceError("conflict must be declared before a decision")
            db.execute("INSERT INTO conflicts VALUES(?,?,?,?,?,?)",
                (uuid.uuid4().hex,proposal_id,proposal["revision"],actor,note,_now()))
            self._append_event(db,"conflict.declared",proposal_id,
                {"actor_id":actor,"revision":proposal["revision"]})

    def record_decision(self,*,proposal_id: str,actor_id: str,role: str,
                        outcome: DecisionOutcome|str,rationale: str)->dict[str,Any]:
        actor=_identity(actor_id,"actor_id")
        reason=_text(rationale,"rationale",1500)
        try: decision=DecisionOutcome(outcome)
        except (ValueError,TypeError) as exc: raise GovernanceError("invalid decision outcome") from exc
        if role not in ROLE_FOR_STAGE.values(): raise GovernanceError("unrecognised governance role")
        with self._tx() as db:
            proposal=db.execute("SELECT * FROM proposals WHERE proposal_id=?",(proposal_id,)).fetchone()
            if proposal is None: raise NotFoundError(f"proposal not found: {proposal_id}")
            status_now=proposal["status"]
            if status_now in {"approved","rejected"}: raise GovernanceError("proposal is terminal")
            if status_now=="revision_requested": raise GovernanceError("applicant must resubmit first")
            if actor==proposal["submitted_by"]: raise GovernanceError("submitter cannot review own proposal")
            revision=proposal["revision"]
            conflicted=db.execute("SELECT 1 FROM conflicts WHERE proposal_id=? AND revision=? AND actor_id=?",
                (proposal_id,revision,actor)).fetchone()
            if conflicted: raise GovernanceError("conflicted reviewer must abstain")
            stage=next(key for key,value in ROLE_FOR_STAGE.items() if value==role)
            required=self.policy.required_stages(Decimal(proposal["requested_amount"]),
                                                  RiskBand(proposal["risk_band"]))
            if stage not in required: raise GovernanceError("role is not required by the approval policy")
            existing=db.execute("SELECT 1 FROM decisions WHERE proposal_id=? AND revision=? AND stage=?",
                (proposal_id,revision,stage)).fetchone()
            if existing: raise GovernanceError("approval stage already has a decision")
            repeated_actor=db.execute("SELECT 1 FROM decisions WHERE proposal_id=? AND revision=? "
                "AND actor_id=? AND outcome='approve'",(proposal_id,revision,actor)).fetchone()
            if repeated_actor: raise GovernanceError("approval stages require independent reviewers")
            risk=RiskBand(proposal["risk_band"])
            if decision is DecisionOutcome.APPROVE and risk in {RiskBand.HIGH,RiskBand.CRITICAL} \
                    and not proposal["due_diligence_complete"]:
                raise GovernanceError("high-risk approvals require completed due diligence")
            db.execute("INSERT INTO decisions VALUES(?,?,?,?,?,?,?,?,?)",
                (uuid.uuid4().hex,proposal_id,revision,stage,actor,role,
                 decision.value,reason,_now()))
            if decision is DecisionOutcome.REJECT:
                next_status=ProposalStatus.REJECTED
            elif decision is DecisionOutcome.REQUEST_REVISION:
                next_status=ProposalStatus.REVISION_REQUESTED
            else:
                approvals={r["stage"] for r in db.execute(
                    "SELECT stage FROM decisions WHERE proposal_id=? AND revision=? AND outcome='approve'",
                    (proposal_id,revision)).fetchall()}
                if set(required).issubset(approvals):
                    commitments=db.execute("SELECT requested_amount FROM proposals "
                        "WHERE program_id=? AND status='approved'",(proposal["program_id"],)).fetchall()
                    used=sum((Decimal(row["requested_amount"]) for row in commitments),Decimal("0.00"))
                    programme=db.execute("SELECT budget_limit FROM programs WHERE program_id=?",
                        (proposal["program_id"],)).fetchone()
                    if used+Decimal(proposal["requested_amount"])>Decimal(programme["budget_limit"]):
                        raise BudgetExceededError("final approval would exceed programme ceiling")
                    next_status=ProposalStatus.APPROVED
                else:
                    next_status=ProposalStatus.UNDER_REVIEW
            db.execute("UPDATE proposals SET status=?,updated_at=? WHERE proposal_id=?",
                (next_status.value,_now(),proposal_id))
            self._append_event(db,"proposal.decision_recorded",proposal_id,{
                "revision":revision,"stage":stage,"actor_id":actor,"role":role,
                "outcome":decision.value,"status":next_status.value})
        return self.get_proposal(proposal_id)

    def resubmit_proposal(self,*,proposal_id: str,actor_id: str,
                          changes: dict[str,Any])->dict[str,Any]:
        actor=_identity(actor_id,"actor_id")
        allowed={"purpose","requested_amount","risk_band","category","due_diligence_complete"}
        if not isinstance(changes,dict) or not changes or set(changes)-allowed:
            raise GovernanceError("resubmission contains unsupported or empty changes")
        with self._tx() as db:
            proposal=db.execute("SELECT * FROM proposals WHERE proposal_id=?",(proposal_id,)).fetchone()
            if proposal is None: raise NotFoundError(f"proposal not found: {proposal_id}")
            if proposal["status"]!="revision_requested" or actor!=proposal["submitted_by"]:
                raise GovernanceError("only original applicant may resubmit a revision-requested proposal")
            values={}
            for key,value in changes.items():
                if key=="purpose": values[key]=_text(value,key)
                elif key=="requested_amount": values[key]=str(_money(value,key))
                elif key=="risk_band":
                    try: values[key]=RiskBand(value).value
                    except (TypeError,ValueError) as exc: raise GovernanceError("invalid risk band") from exc
                elif key=="category": values[key]=_identity(value,key).lower()
                elif key=="due_diligence_complete":
                    if not isinstance(value,bool): raise GovernanceError("due-diligence flag must be boolean")
                    values[key]=int(value)
            programme=db.execute("SELECT * FROM programs WHERE program_id=?",
                (proposal["program_id"],)).fetchone()
            if "requested_amount" in values and Decimal(values["requested_amount"])>Decimal(programme["max_single_award"]):
                raise GovernanceError("revised amount exceeds single-award ceiling")
            if "category" in values and values["category"] not in json.loads(programme["categories_json"]):
                raise GovernanceError("revised category is not allowed")
            update_statements = {
                "purpose": "UPDATE proposals SET purpose=? WHERE proposal_id=?",
                "requested_amount": "UPDATE proposals SET requested_amount=? WHERE proposal_id=?",
                "risk_band": "UPDATE proposals SET risk_band=? WHERE proposal_id=?",
                "category": "UPDATE proposals SET category=? WHERE proposal_id=?",
                "due_diligence_complete": (
                    "UPDATE proposals SET due_diligence_complete=? WHERE proposal_id=?"
                ),
            }
            for field, value in values.items():
                statement = update_statements.get(field)
                if statement is None:
                    raise GovernanceError("resubmission contains an unsupported field")
                db.execute(statement, (value, proposal_id))
            db.execute(
                "UPDATE proposals SET revision=revision+1,status='submitted',updated_at=? "
                "WHERE proposal_id=?",
                (_now(), proposal_id),
            )
            self._append_event(db,"proposal.resubmitted",proposal_id,{
                "revision":proposal["revision"]+1,"changed_fields":sorted(values),"submitted_by":actor})
        return self.get_proposal(proposal_id)

    def propose_budget_amendment(self,*,amendment_id: str,program_id: str,
                                 proposed_budget: Any,proposed_by: str,rationale: str)->dict[str,Any]:
        aid=_identity(amendment_id,"amendment_id")
        proposer=_identity(proposed_by,"proposed_by")
        budget=_money(proposed_budget,"proposed_budget")
        reason=_text(rationale,"rationale",1500)
        with self._tx() as db:
            programme=db.execute("SELECT * FROM programs WHERE program_id=?",(program_id,)).fetchone()
            if programme is None: raise NotFoundError(f"programme not found: {program_id}")
            rows=db.execute("SELECT requested_amount FROM proposals WHERE program_id=? AND status='approved'",
                (program_id,)).fetchall()
            used=sum((Decimal(row["requested_amount"]) for row in rows),Decimal("0.00"))
            if budget<used: raise BudgetExceededError("new budget cannot fall below commitments")
            if budget==Decimal(programme["budget_limit"]): raise GovernanceError("new budget must differ")
            now=_now()
            db.execute("INSERT INTO amendments VALUES(?,?,?,?,?,'pending',?,?)",
                (aid,program_id,str(budget),proposer,reason,now,now))
            self._append_event(db,"budget.amendment_proposed",aid,
                {"program_id":program_id,"proposed_budget":str(budget),"proposed_by":proposer})
        return self.get_budget_amendment(aid)

    def get_budget_amendment(self,amendment_id: str)->dict[str,Any]:
        with closing(self._connect()) as db:
            row=db.execute("SELECT * FROM amendments WHERE amendment_id=?",(amendment_id,)).fetchone()
            decisions=db.execute("SELECT stage,actor_id,outcome,rationale,created_at "
                "FROM amendment_decisions WHERE amendment_id=?",(amendment_id,)).fetchall()
        if row is None: raise NotFoundError(f"amendment not found: {amendment_id}")
        return {**dict(row),"proposed_budget":Decimal(row["proposed_budget"]),
                "decisions":[dict(item) for item in decisions]}

    def review_budget_amendment(self,*,amendment_id: str,actor_id: str,role: str,
                                outcome: str,rationale: str)->dict[str,Any]:
        actor=_identity(actor_id,"actor_id")
        reason=_text(rationale,"rationale",1500)
        stage={"finance_controller":"finance","trustee":"trustee"}.get(role)
        if stage is None or outcome not in {"approve","reject"}:
            raise GovernanceError("amendment requires finance_controller/trustee and approve/reject")
        with self._tx() as db:
            amendment=db.execute("SELECT * FROM amendments WHERE amendment_id=?",(amendment_id,)).fetchone()
            if amendment is None: raise NotFoundError(f"amendment not found: {amendment_id}")
            if amendment["status"] in {"approved","rejected"}: raise GovernanceError("amendment is terminal")
            if actor==amendment["proposed_by"]: raise GovernanceError("proposer cannot review own amendment")
            stage_exists=db.execute("SELECT 1 FROM amendment_decisions WHERE amendment_id=? AND stage=?",
                (amendment_id,stage)).fetchone()
            if stage_exists: raise GovernanceError("amendment stage already has a decision")
            reviewer_exists=db.execute("SELECT 1 FROM amendment_decisions WHERE amendment_id=? AND actor_id=? "
                "AND outcome='approve'",(amendment_id,actor)).fetchone()
            if reviewer_exists: raise GovernanceError("finance and trustee approvals require independent reviewers")
            db.execute("INSERT INTO amendment_decisions VALUES(?,?,?,?,?,?,?,?)",
                (uuid.uuid4().hex,amendment_id,stage,actor,role,outcome,reason,_now()))
            if outcome=="reject":
                status="rejected"
            else:
                approved={row["stage"] for row in db.execute(
                    "SELECT stage FROM amendment_decisions WHERE amendment_id=? AND outcome='approve'",
                    (amendment_id,)).fetchall()}
                if approved=={"finance","trustee"}:
                    committed=db.execute("SELECT requested_amount FROM proposals WHERE program_id=? AND status='approved'",
                        (amendment["program_id"],)).fetchall()
                    used=sum((Decimal(row["requested_amount"]) for row in committed),Decimal("0.00"))
                    limit=Decimal(amendment["proposed_budget"])
                    if limit<used: raise BudgetExceededError("amended limit falls below current commitments")
                    current=db.execute("SELECT max_single_award FROM programs WHERE program_id=?",
                        (amendment["program_id"],)).fetchone()
                    db.execute("UPDATE programs SET budget_limit=?,max_single_award=? WHERE program_id=?",
                        (str(limit),str(min(Decimal(current["max_single_award"]),limit)),
                         amendment["program_id"]))
                    status="approved"
                else:
                    status="under_review"
            db.execute("UPDATE amendments SET status=?,updated_at=? WHERE amendment_id=?",
                (status,_now(),amendment_id))
            self._append_event(db,"budget.amendment_decided",amendment_id,{
                "stage":stage,"actor_id":actor,"role":role,"outcome":outcome,"status":status})
        return self.get_budget_amendment(amendment_id)

    def budget_summary(self,program_id: str)->dict[str,Any]:
        program=self.get_program(program_id)
        with closing(self._connect()) as db:
            rows=db.execute("SELECT requested_amount,status FROM proposals WHERE program_id=?",
                (program_id,)).fetchall()
        committed=sum((Decimal(row["requested_amount"]) for row in rows if row["status"]=="approved"),
                      Decimal("0.00"))
        return {"program_id":program_id,"currency":program["currency"],
            "budget_limit":program["budget_limit"],"committed":committed,
            "available":program["budget_limit"]-committed,"proposal_count":len(rows),
            "open_count":sum(row["status"] in {"submitted","under_review","revision_requested"} for row in rows)}

    def programme_report(self,program_id: str)->dict[str,Any]:
        report=self.budget_summary(program_id)
        with closing(self._connect()) as db:
            status_rows=db.execute("SELECT status,COUNT(*) AS n FROM proposals WHERE program_id=? GROUP BY status",
                (program_id,)).fetchall()
            risk_rows=db.execute("SELECT risk_band,COUNT(*) AS n FROM proposals WHERE program_id=? GROUP BY risk_band",
                (program_id,)).fetchall()
            amendment_rows=db.execute("SELECT status,COUNT(*) AS n FROM amendments WHERE program_id=? GROUP BY status",
                (program_id,)).fetchall()
            total_events=db.execute("SELECT COUNT(*) AS n FROM audit_events").fetchone()["n"]
        report.update({"status_counts":{row["status"]:int(row["n"]) for row in status_rows},
            "risk_counts":{row["risk_band"]:int(row["n"]) for row in risk_rows},
            "amendment_counts":{row["status"]:int(row["n"]) for row in amendment_rows},
            "audit_events":int(total_events),
            "utilisation_pct":float(report["committed"]/report["budget_limit"]*100)})
        return report

    def list_audit_events(self,*,limit: int=1000,offset: int=0)->list[dict[str,Any]]:
        if isinstance(limit,bool) or not isinstance(limit,int) or not 1<=limit<=10000:
            raise GovernanceError("audit limit must be an integer between 1 and 10000")
        if isinstance(offset,bool) or not isinstance(offset,int) or offset<0:
            raise GovernanceError("audit offset must be a non-negative integer")
        with closing(self._connect()) as db:
            rows=db.execute(
                "SELECT * FROM audit_events ORDER BY sequence LIMIT ? OFFSET ?",
                (limit,offset),
            ).fetchall()
        return [{**dict(row),"payload":json.loads(row["payload_json"])} for row in rows]

    def verify_audit_chain(self)->AuditVerification:
        """Verify the append-only journal in bounded batches."""
        previous = _GENESIS
        checked = 0
        expected_sequence = 1
        with closing(self._connect()) as db:
            cursor = db.execute("SELECT * FROM audit_events ORDER BY sequence")
            while True:
                rows = cursor.fetchmany(2048)
                if not rows:
                    break
                for row in rows:
                    event = {
                        "event_id": row["event_id"],
                        "event_type": row["event_type"],
                        "aggregate_id": row["aggregate_id"],
                        "payload_json": row["payload_json"],
                        "occurred_at": row["occurred_at"],
                        "previous_hash": row["previous_hash"],
                    }
                    try:
                        digest = hashlib.sha256(_canonical(event).encode("utf-8")).hexdigest()
                    except (TypeError, ValueError):
                        return AuditVerification(False, checked, previous, expected_sequence, "invalid audit payload")
                    if (
                        row["sequence"] != expected_sequence
                        or row["previous_hash"] != previous
                        or row["event_hash"] != digest
                    ):
                        return AuditVerification(False, checked, previous, expected_sequence, "sequence or hash mismatch")
                    previous = row["event_hash"]
                    checked += 1
                    expected_sequence += 1
        return AuditVerification(True, checked, previous)
