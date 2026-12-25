"""Fast, dependency-light tree feature-importance summaries.

This module uses estimator-native importance metadata rather than SHAP's
generic TreeExplainer. LightGBM gain importance is read from the fitted
Booster and does not invoke native contribution prediction.
"""
from __future__ import annotations

from numbers import Integral
from typing import Any

import numpy as np
import pandas as pd


def tree_feature_importance_summary(model: Any, features, *, max_rows: int = 2000) -> pd.DataFrame:
    """Return estimator-native feature importance sorted from high to low."""
    if isinstance(max_rows, bool) or not isinstance(max_rows, Integral) or max_rows < 1:
        raise ValueError("max_rows must be a positive integer")

    if hasattr(features, "iloc") and hasattr(features, "columns"):
        sample = features.iloc[: int(max_rows)]
        names = [str(name) for name in features.columns]
    else:
        values = np.asarray(features)
        if values.ndim != 2:
            raise ValueError("features must be a two-dimensional matrix")
        sample = values[: int(max_rows)]
        names = [f"feature_{index}" for index in range(values.shape[1])]

    sample_values = np.asarray(sample, dtype=np.float64)
    if sample_values.ndim != 2 or sample_values.shape[0] == 0 or sample_values.shape[1] == 0:
        raise ValueError("features must contain at least one row and one column")
    if not np.isfinite(sample_values).all():
        raise ValueError("features must contain finite values")
    if len(set(names)) != len(names) or any(not name for name in names):
        raise ValueError("feature names must be non-empty and unique")

    importance_source = getattr(model, "feature_importances_", None)
    booster = getattr(model, "booster_", None)
    if booster is not None and callable(getattr(booster, "feature_importance", None)):
        importance_source = booster.feature_importance(importance_type="gain")
    if importance_source is None:
        raise TypeError("model must expose feature_importances_ or a LightGBM Booster")

    importance = np.asarray(importance_source, dtype=np.float64).reshape(-1)
    if importance.shape != (sample_values.shape[1],):
        raise ValueError("model feature importance count does not match feature columns")
    if not np.isfinite(importance).all() or np.any(importance < 0):
        raise ValueError("model feature importance values must be finite and non-negative")

    return (
        pd.DataFrame({"feature": names, "importance": importance})
        .sort_values(["importance", "feature"], ascending=[False, True], ignore_index=True)
    )


def tree_attribution_summary(model: Any, features, *, max_rows: int = 2000) -> pd.DataFrame:
    """Deprecated compatibility alias; output is model-native importance, not SHAP."""
    return tree_feature_importance_summary(model, features, max_rows=max_rows)
