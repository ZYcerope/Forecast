"""Read-only reporting API; mutation requires a separate authenticated control plane."""
from __future__ import annotations
from dataclasses import asdict,is_dataclass
from decimal import Decimal
from enum import Enum
from typing import Any
from fastapi import FastAPI,HTTPException,Query
from .engine import FoundationEngine
from .models import GovernanceError
from timber import __version__

def _safe(value: Any):
    if isinstance(value,Decimal): return str(value)
    if isinstance(value,Enum): return value.value
    if is_dataclass(value): return _safe(asdict(value))
    if isinstance(value,dict): return {key:_safe(item) for key,item in value.items()}
    if isinstance(value,list): return [_safe(item) for item in value]
    return value

def create_foundation_app(engine: FoundationEngine)->FastAPI:
    app=FastAPI(title="Timber | Westminster governance reports",version=__version__,
        description="Read-only reporting; not a banking or payment API.")
    @app.get("/health")
    def health():
        return {"status":"ok","service":"timber-foundation","version":__version__}
    @app.get("/programmes/{program_id}/report")
    def report(program_id: str):
        try: return _safe(engine.programme_report(program_id))
        except GovernanceError as exc: raise HTTPException(404,str(exc)) from exc
    @app.get("/proposals/{proposal_id}")
    def proposal(proposal_id: str):
        try: return _safe(engine.get_proposal(proposal_id))
        except GovernanceError as exc: raise HTTPException(404,str(exc)) from exc
    @app.get("/audit/verification")
    def verification():
        return _safe(engine.verify_audit_chain())
    @app.get("/audit/events")
    def events(limit: int=Query(default=100,ge=1,le=1000)):
        try: return _safe(engine.list_audit_events(limit=limit))
        except GovernanceError as exc: raise HTTPException(422,str(exc)) from exc
    return app
