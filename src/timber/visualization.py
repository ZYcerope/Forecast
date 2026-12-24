"""Optional interactive Plotly programme reporting."""
from pathlib import Path

def save_programme_html(report: dict,destination: str|Path)->Path:
    try: import plotly.graph_objects as go
    except ImportError as exc: raise RuntimeError("Install timber[full] for Plotly reports") from exc
    target=Path(destination); target.parent.mkdir(parents=True,exist_ok=True)
    figure=go.Figure()
    figure.add_bar(x=["Committed","Available"],
        y=[float(report["committed"]),float(report["available"])],
        marker_color=["#2563EB","#16A34A"],name="Budget")
    states=report.get("status_counts",{})
    figure.add_bar(x=list(states),y=list(states.values()),marker_color="#F59E0B",
        name="Proposals",yaxis="y2")
    figure.update_layout(title="Westminster programme oversight",paper_bgcolor="white",
        plot_bgcolor="white",barmode="group",
        yaxis={"title":"Budget value","gridcolor":"#E5E7EB"},
        yaxis2={"title":"Proposal count","overlaying":"y","side":"right","showgrid":False},
        legend={"orientation":"h","y":1.12})
    figure.write_html(target,include_plotlyjs="cdn")
    return target


def save_benchmark_html(report: dict, destination: str | Path) -> Path:
    """Render fold-level quality and runtime evidence to an interactive HTML file."""
    try:
        import plotly.graph_objects as go
        from plotly.subplots import make_subplots
    except ImportError as exc:
        raise RuntimeError("Install timber[visuals] for interactive benchmark reports") from exc

    if not isinstance(report, dict) or report.get("benchmark_schema_version") != 2:
        raise ValueError("report must be a Timber benchmark schema version 2 object")
    models = report.get("models")
    if not isinstance(models, dict) or not models:
        raise ValueError("benchmark report must contain model fold metrics")

    figure = make_subplots(
        rows=1,
        cols=2,
        subplot_titles=("Fold-level MAE", "Fold runtime"),
        horizontal_spacing=0.14,
    )
    palette = {"lightgbm": "#2563EB", "xgboost": "#DC2626"}

    for name, details in sorted(models.items()):
        folds = details.get("fold_metrics", [])
        if not folds:
            raise ValueError(f"{name} has no fold metrics")
        fold_numbers = [int(item["fold"]) for item in folds]
        mae_values = [float(item["metrics"]["mae"]) for item in folds]
        figure.add_trace(
            go.Scatter(
                x=fold_numbers,
                y=mae_values,
                mode="lines+markers",
                name=f"{name} MAE",
                line={"color": palette.get(name, "#475569"), "width": 2},
                hovertemplate="Fold %{x}<br>MAE %{y:.4f}<extra></extra>",
            ),
            row=1,
            col=1,
        )
        timing = details.get("timing", {})
        fit = timing.get("fit", {})
        prediction = timing.get("predict", {})
        fit_median = float(fit.get("median_seconds", 0.0))
        predict_median = float(prediction.get("median_seconds", 0.0))
        figure.add_trace(
            go.Bar(
                x=[name],
                y=[fit_median],
                name=f"{name} fit median",
                marker_color=palette.get(name, "#475569"),
                legendgroup=name,
                showlegend=True,
                hovertemplate="%{x}<br>Fit median %{y:.4f}s<extra></extra>",
            ),
            row=1,
            col=2,
        )
        figure.add_trace(
            go.Bar(
                x=[name],
                y=[predict_median],
                name=f"{name} predict median",
                marker_color=palette.get(name, "#F59E0B"),
                opacity=0.82,
                legendgroup=name,
                showlegend=True,
                hovertemplate="%{x}<br>Predict median %{y:.6f}s<extra></extra>",
            ),
            row=1,
            col=2,
        )

    figure.update_layout(
        title={
            "text": "Timber benchmark evidence",
            "x": 0.02,
            "xanchor": "left",
        },
        paper_bgcolor="white",
        plot_bgcolor="white",
        font={"family": "Inter, Arial, sans-serif", "color": "#0F172A"},
        barmode="group",
        hovermode="x unified",
        legend={"orientation": "h", "y": -0.2},
        margin={"l": 55, "r": 35, "t": 85, "b": 110},
    )
    figure.update_xaxes(title_text="Chronological fold", row=1, col=1, gridcolor="#E5E7EB")
    figure.update_yaxes(title_text="MAE (target units)", rangemode="tozero", row=1, col=1, gridcolor="#E5E7EB")
    figure.update_xaxes(title_text="Model", row=1, col=2, gridcolor="#E5E7EB")
    figure.update_yaxes(title_text="Median seconds", rangemode="tozero", row=1, col=2, gridcolor="#E5E7EB")

    target = Path(destination)
    target.parent.mkdir(parents=True, exist_ok=True)
    figure.write_html(
        target,
        include_plotlyjs="cdn",
        full_html=True,
        config={"displaylogo": False, "responsive": True},
    )
    return target
