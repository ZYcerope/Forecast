from __future__ import annotations

import pytest

from forecast_update.foundation import FoundationEngine
from forecast_update.foundation.reporting import render_programme_dashboard


def test_dashboard_renderer_creates_interactive_html_report(tmp_path):
    pytest.importorskip("plotly")
    engine = FoundationEngine(":memory:")
    try:
        engine.register_program(
            program_id="p",
            name="Pilot",
            period="2027",
            budget_limit="1000",
        )
        output = render_programme_dashboard(engine, "p", tmp_path / "report.html")
        html = output.read_text(encoding="utf-8")
        assert output.exists() and output.stat().st_size > 1000
        assert "Forecast Update programme oversight" in html
        assert "Committed" in html
    finally:
        engine.close()


def test_dashboard_renderer_rejects_raster_destination():
    engine = FoundationEngine(":memory:")
    try:
        with pytest.raises(ValueError, match="html or"):
            render_programme_dashboard(engine, "missing", "report.png")
    finally:
        engine.close()


def test_audit_event_listing_supports_disjoint_pages():
    engine = FoundationEngine(":memory:")
    try:
        engine.register_program(
            program_id="first", name="First", period="2027", budget_limit="1000"
        )
        engine.register_program(
            program_id="second", name="Second", period="2027", budget_limit="1000"
        )
        first_page = engine.list_audit_events(limit=1, offset=0)
        second_page = engine.list_audit_events(limit=1, offset=1)
        assert len(first_page) == len(second_page) == 1
        assert first_page[0]["event_id"] != second_page[0]["event_id"]
        assert engine.list_audit_events(limit=1, offset=2) == []
    finally:
        engine.close()
