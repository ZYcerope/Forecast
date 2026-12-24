"""Optional SHAP summaries for single- and multi-output tree estimators."""
from __future__ import annotations

from numbers import Integral
from typing import Any

import numpy as np
import pandas as pd


def tree_attribution_summary(model: Any, features, *, max_rows: int = 2000) -> pd.DataFrame:
    """Return mean absolute SHAP values, preserving the feature axis.

    Supports the common SHAP layouts (rows, features) and
    (rows, features, outputs), plus the older (outputs, rows, features) layout.
    """
    if isinstance(max_rows, bool) or not isinstance(max_rows, Integral) or max_rows < 1:
        raise ValueError("max_rows must be a positive integer")
    try:
        import shap
    except ImportError as exc:
        raise RuntimeError("Install timber[research] for SHAP") from exc

    if hasattr(features, "iloc"):
        sample = features.iloc[: int(max_rows)]
        names = list(features.columns)
    else:
        values = np.asarray(features)
        if values.ndim != 2:
            raise ValueError("features must be a two-dimensional matrix")
        sample = values[: int(max_rows)]
        names = [f"feature_{index}" for index in range(values.shape[1])]

    sample_values = np.asarray(sample, dtype=np.float64)
    if sample_values.ndim != 2 or sample_values.shape[0] == 0:
        raise ValueError("features must contain at least one row and one feature")
    if not np.isfinite(sample_values).all():
        raise ValueError("features must contain finite values")

    explanation = shap.TreeExplainer(model)(sample)
    raw = np.asarray(explanation.values, dtype=np.float64)
    row_count, feature_count = sample_values.shape

    if raw.ndim == 2 and raw.shape == (row_count, feature_count):
        importance = np.mean(np.abs(raw), axis=0)
    elif raw.ndim >= 3 and raw.shape[0] == row_count and raw.shape[1] == feature_count:
        reduce_axes = (0, *range(2, raw.ndim))
        importance = np.mean(np.abs(raw), axis=reduce_axes)
    elif raw.ndim == 3 and raw.shape[1] == row_count and raw.shape[2] == feature_count:
        importance = np.mean(np.abs(raw), axis=(0, 1))
    else:
        raise ValueError(
            "SHAP output shape does not align with the supplied rows and feature columns"
        )

    if importance.shape != (feature_count,) or not np.isfinite(importance).all():
        raise ValueError("SHAP returned invalid feature attribution values")
    return pd.DataFrame(
        {"feature": names, "mean_abs_shap": importance.astype(np.float64)}
    ).sort_values("mean_abs_shap", ascending=False, ignore_index=True)
