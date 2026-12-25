"""Optional Plotly dashboards for benchmark and programme reports."""
from __future__ import annotations

from pathlib import Path
from typing import Any


def _plotly():
    try:
        import plotly.graph_objects as go
        from plotly.subplots import make_subplots
    except ImportError as exc:
        raise RuntimeError(
            "Install forecast-update[visuals] to render interactive HTML reports"
        ) from exc
    return go, make_subplots


def save_programme_html(report: dict[str, Any], destination: str | Path) -> Path:
    """Write an interactive budget and proposal status dashboard."""
    go, _ = _plotly()
    try:
        committed = float(report["committed"])
        available = float(report["available"])
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("programme report must contain numeric budget totals") from exc

    target = Path(destination)
    target.parent.mkdir(parents=True, exist_ok=True)
    figure = go.Figure()
    figure.add_bar(
        x=["Committed", "Available"],
        y=[committed, available],
        marker_color=["#2563EB", "#16A34A"],
        name="Budget",
    )
    states = report.get("status_counts", {})
    if not isinstance(states, dict):
        raise ValueError("status_counts must be a mapping")
    figure.add_bar(
        x=[str(key) for key in states],
        y=[int(value) for value in states.values()],
        marker_color="#F59E0B",
        name="Proposals",
        yaxis="y2",
    )
    figure.update_layout(
        title="Forecast Update programme oversight",
        paper_bgcolor="white",
        plot_bgcolor="white",
        barmode="group",
        yaxis={"title": "Budget value", "gridcolor": "#E5E7EB"},
        yaxis2={"title": "Proposal count", "overlaying": "y", "side": "right", "showgrid": False},
        legend={"orientation": "h", "y": 1.12},
    )
    figure.write_html(
        target,
        include_plotlyjs="cdn",
        full_html=True,
        config={"displaylogo": False, "responsive": True},
    )
    return target


def save_benchmark_html(report: dict[str, Any], destination: str | Path) -> Path:
    """Render fold-level quality and runtime evidence as interactive HTML."""
    go, make_subplots = _plotly()
    if not isinstance(report, dict) or report.get("benchmark_schema_version") != 2:
        raise ValueError("report must be a Forecast Update benchmark schema version 2 object")

    models = report.get("models")
    if not isinstance(models, dict) or not models:
        raise ValueError("benchmark report must contain model fold metrics")

    figure = make_subplots(
        rows=1,
        cols=2,
        subplot_titles=("Fold-level MAE", "Median runtime"),
        horizontal_spacing=0.14,
    )
    palette = {"lightgbm": "#2563EB", "xgboost": "#DC2626"}

    for name, details in sorted(models.items()):
        if not isinstance(details, dict):
            raise ValueError(f"model record {name!r} must be a mapping")
        folds = details.get("fold_metrics", [])
        if not folds:
            raise ValueError(f"{name} has no fold metrics")
        fold_numbers = [int(item["fold"]) for item in folds]
        mae_values = [float(item["metrics"]["mae"]) for item in folds]
        if any(value < 0 for value in mae_values):
            raise ValueError("fold MAE values must be non-negative")

        colour = palette.get(name, "#475569")
        figure.add_trace(
            go.Scatter(
                x=fold_numbers,
                y=mae_values,
                mode="lines+markers",
                name=f"{name} MAE",
                line={"color": colour, "width": 2},
                hovertemplate="Fold %{x}<br>MAE %{y:.4f}<extra></extra>",
            ),
            row=1,
            col=1,
        )

        timing = details.get("timing", {})
        fit = float(timing.get("fit", {}).get("median_seconds", 0.0))
        predict = float(timing.get("predict", {}).get("median_seconds", 0.0))
        if fit < 0 or predict < 0:
            raise ValueError("timing values must be non-negative")
        figure.add_trace(
            go.Bar(
                x=[name],
                y=[fit],
                name=f"{name} fit median",
                marker_color=colour,
                legendgroup=name,
                hovertemplate="%{x}<br>Fit median %{y:.4f}s<extra></extra>",
            ),
            row=1,
            col=2,
        )
        figure.add_trace(
            go.Bar(
                x=[name],
                y=[predict],
                name=f"{name} predict median",
                marker_color="#F59E0B",
                opacity=0.82,
                legendgroup=name,
                hovertemplate="%{x}<br>Predict median %{y:.6f}s<extra></extra>",
            ),
            row=1,
            col=2,
        )

    figure.update_layout(
        title={"text": "Forecast Update benchmark evidence", "x": 0.02, "xanchor": "left"},
        paper_bgcolor="white",
        plot_bgcolor="white",
        font={"family": "Inter, Arial, sans-serif", "color": "#0F172A"},
        barmode="group",
        hovermode="x unified",
        legend={"orientation": "h", "y": -0.2},
        margin={"l": 55, "r": 35, "t": 85, "b": 110},
    )
    figure.update_xaxes(title_text="Chronological fold", row=1, col=1, gridcolor="#E5E7EB")
    figure.update_yaxes(
        title_text="MAE (target units)", rangemode="tozero", row=1, col=1, gridcolor="#E5E7EB"
    )
    figure.update_xaxes(title_text="Model", row=1, col=2, gridcolor="#E5E7EB")
    figure.update_yaxes(
        title_text="Median seconds", rangemode="tozero", row=1, col=2, gridcolor="#E5E7EB"
    )

    target = Path(destination)
    target.parent.mkdir(parents=True, exist_ok=True)
    figure.write_html(
        target,
        include_plotlyjs="cdn",
        full_html=True,
        config={"displaylogo": False, "responsive": True},
    )
    return target
