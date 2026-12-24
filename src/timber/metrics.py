"""Validated regression metrics with explicit percentage-error semantics."""
from __future__ import annotations
import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error

def regression_metrics(y_true: object, y_pred: object, *, epsilon: float = 1e-8) -> dict[str, float | int | None]:
    actual = np.asarray(y_true, dtype=float).reshape(-1)
    predicted = np.asarray(y_pred, dtype=float).reshape(-1)
    if actual.size == 0 or actual.size != predicted.size:
        raise ValueError("metric arrays must be non-empty and have equal length")
    if epsilon < 0 or not np.isfinite(actual).all() or not np.isfinite(predicted).all():
        raise ValueError("metric inputs must be finite and epsilon non-negative")
    valid = np.abs(actual) > epsilon
    mape = None if not valid.any() else float(np.mean(np.abs((actual[valid]-predicted[valid])/actual[valid]))*100)
    return {"mae":float(mean_absolute_error(actual,predicted)),
            "rmse":float(np.sqrt(mean_squared_error(actual,predicted))),
            "mape_pct":mape,"mape_rows":int(valid.sum()),"rows":int(actual.size)}
