"""Optional SHAP summaries for tree estimators."""
from typing import Any

def tree_attribution_summary(model: Any,features,*,max_rows: int=2000):
    if max_rows<1: raise ValueError("max_rows must be positive")
    try: import shap
    except ImportError as exc: raise RuntimeError("Install timber[full] for SHAP") from exc
    import numpy as np
    import pandas as pd
    sample=features.iloc[:max_rows] if hasattr(features,"iloc") else features[:max_rows]
    values=shap.TreeExplainer(model)(sample)
    raw=np.asarray(values.values)
    if raw.ndim==3: raw=np.mean(np.abs(raw),axis=0)
    else: raw=np.abs(raw)
    names=list(getattr(features,"columns",[f"feature_{i}" for i in range(raw.shape[-1])]))
    return pd.DataFrame({"feature":names,"mean_abs_shap":np.mean(raw,axis=0)}).sort_values(
        "mean_abs_shap",ascending=False,ignore_index=True)
