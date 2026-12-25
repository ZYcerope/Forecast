"""Optional interactive programme oversight reports."""
from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from ..visualization import save_programme_html

if TYPE_CHECKING:
    from .engine import FoundationEngine


def render_programme_dashboard(
    engine: FoundationEngine,
    program_id: str,
    destination: str | Path,
) -> Path:
    """Render the programme report as an interactive HTML dashboard."""
    report = engine.programme_report(program_id)
    target = Path(destination)
    if target.suffix.lower() not in {".html", ".htm"}:
        raise ValueError("programme dashboards must use an .html or .htm destination")
    return save_programme_html(report, target)
