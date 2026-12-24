from __future__ import annotations

import pytest

from timber.foundation import FoundationEngine, GovernanceError


def test_audit_event_pages_are_complete_and_ordered():
    engine = FoundationEngine(":memory:")
    try:
        for index in range(7):
            engine.register_program(
                program_id=f"programme-{index}",
                name=f"Programme {index}",
                period="2027",
                budget_limit="1000",
            )
        assert engine.count_audit_events() == 7
        first_page = engine.list_audit_events(limit=3, offset=0)
        second_page = engine.list_audit_events(limit=3, offset=3)
        final_page = engine.list_audit_events(limit=3, offset=6)
        sequences = [
            event["sequence"]
            for page in (first_page, second_page, final_page)
            for event in page
        ]
        assert sequences == list(range(1, 8))
        assert len(engine.list_audit_events(limit=3, offset=7)) == 0
        assert engine.verify_audit_chain().valid
    finally:
        engine.close()


@pytest.mark.parametrize(
    ("limit", "offset"),
    [(True, 0), (0, 0), (10001, 0), (10, True), (10, -1)],
)
def test_audit_paging_rejects_invalid_integer_arguments(limit, offset):
    engine = FoundationEngine(":memory:")
    try:
        with pytest.raises(GovernanceError):
            engine.list_audit_events(limit=limit, offset=offset)
    finally:
        engine.close()
