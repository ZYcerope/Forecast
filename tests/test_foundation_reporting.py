from timber.foundation import FoundationEngine
from timber.foundation.reporting import render_programme_dashboard

def test_dashboard_renderer_creates_visual_report(tmp_path):
    engine = FoundationEngine(":memory:")
    try:
        engine.register_program(
            program_id="p",
            name="Pilot",
            period="2027",
            budget_limit="1000",
        )
        image = render_programme_dashboard(engine, "p", tmp_path / "report.png")
        assert image.exists() and image.stat().st_size > 1000
    finally:
        engine.close()


def test_audit_event_listing_supports_disjoint_pages():
    engine = FoundationEngine(":memory:")
    try:
        engine.register_program(
            program_id="first",
            name="First",
            period="2027",
            budget_limit="1000",
        )
        engine.register_program(
            program_id="second",
            name="Second",
            period="2027",
            budget_limit="1000",
        )
        first_page = engine.list_audit_events(limit=1, offset=0)
        second_page = engine.list_audit_events(limit=1, offset=1)
        assert len(first_page) == 1
        assert len(second_page) == 1
        assert first_page[0]["event_id"] != second_page[0]["event_id"]
        assert engine.list_audit_events(limit=1, offset=2) == []
    finally:
        engine.close()
