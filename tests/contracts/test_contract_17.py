import sqlite3
import pytest
from tests.contracts.conftest import submit

def test_audit_chain_verifies_and_journal_is_append_only(engine):
    submit(engine)
    engine.record_decision(proposal_id="x",actor_id="reviewer",
        role="program_officer",outcome="approve",rationale="Accepted")
    verification=engine.verify_audit_chain()
    assert verification.valid and verification.events_checked>=2
    with pytest.raises(sqlite3.DatabaseError):
        with engine._tx() as db:
            db.execute("UPDATE audit_events SET event_type='rewrite' WHERE sequence=1")
    with pytest.raises(sqlite3.DatabaseError):
        with engine._tx() as db:
            db.execute("DELETE FROM decisions")
