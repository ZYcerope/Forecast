from contextlib import closing
from tests.contracts.conftest import submit

def test_revision_history_keeps_prior_decisions(engine):
    submit(engine)
    engine.record_decision(proposal_id="x",actor_id="reviewer-1",
        role="program_officer",outcome="request_revision",rationale="Expand methods")
    engine.resubmit_proposal(proposal_id="x",actor_id="applicant",
        changes={"purpose":"Expanded methods"})
    engine.record_decision(proposal_id="x",actor_id="reviewer-2",
        role="program_officer",outcome="approve",rationale="Revision accepted")
    with closing(engine._connect()) as db:
        rows=db.execute("SELECT revision,outcome FROM decisions WHERE proposal_id='x' ORDER BY revision").fetchall()
    assert [(x["revision"],x["outcome"]) for x in rows]==[(1,"request_revision"),(2,"approve")]
