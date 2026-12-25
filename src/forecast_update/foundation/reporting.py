"""Static oversight charts for programme budgets and application lifecycle."""
from __future__ import annotations
from pathlib import Path
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from .engine import FoundationEngine

def render_programme_dashboard(engine: FoundationEngine,program_id: str,
                               destination: str|Path)->Path:
    import matplotlib.pyplot as plt
    report=engine.programme_report(program_id)
    target=Path(destination)
    target.parent.mkdir(parents=True,exist_ok=True)
    figure,axes=plt.subplots(1,2,figsize=(12,4.8),constrained_layout=True)
    figure.patch.set_facecolor("white")
    axes[0].bar(["Committed","Available"],
        [float(report["committed"]),float(report["available"])],
        color=["#2563EB","#16A34A"],width=.58)
    axes[0].set_title(f"Budget envelope · {report['currency']}",loc="left",weight="bold")
    axes[0].set_ylabel("Programme budget units")
    statuses=report["status_counts"]
    labels=list(statuses) if statuses else ["No proposals"]
    values=[statuses[label] for label in labels] if statuses else [0]
    palette=["#2563EB","#F59E0B","#EAB308","#16A34A","#DC2626"]
    axes[1].bar(labels,values,color=palette[:len(labels)],width=.58)
    axes[1].set_title("Proposal lifecycle",loc="left",weight="bold")
    axes[1].tick_params(axis="x",rotation=25)
    for axis in axes:
        axis.spines[["top","right"]].set_visible(False)
        axis.grid(axis="y",alpha=.18)
        axis.set_axisbelow(True)
    figure.suptitle("Westminster programme oversight",x=.02,ha="left",weight="bold")
    figure.savefig(target,dpi=180,bbox_inches="tight",facecolor="white")
    plt.close(figure)
    return target
