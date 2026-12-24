from timber.foundation import FoundationEngine
from timber.foundation.reporting import render_programme_dashboard

def test_dashboard_renderer_creates_visual_report(tmp_path):
    engine=FoundationEngine(":memory:")
    try:
        engine.register_program(program_id="p",name="Pilot",period="2027",budget_limit="1000")
        image=render_programme_dashboard(engine,"p",tmp_path/"report.png")
        assert image.exists() and image.stat().st_size>1000
    finally:
        engine.close()
