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
