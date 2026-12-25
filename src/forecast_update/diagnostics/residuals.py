"""Compact residual summaries for model-comparison reports."""
from __future__ import annotations
import numpy as np
from forecast_update.metrics import regression_metrics

def residual_summary(y_true, y_pred) -> dict[str, float | int | None]:
    metrics = regression_metrics(y_true, y_pred)
    actual = np.asarray(y_true, dtype=float).reshape(-1)
    predicted = np.asarray(y_pred, dtype=float).reshape(-1)
    residuals = predicted - actual
    metrics.update({
        "bias": float(np.mean(residuals)),
        "residual_std": float(np.std(residuals, ddof=1)) if residuals.size > 1 else 0.0,
        "residual_p05": float(np.quantile(residuals, 0.05)),
        "residual_median": float(np.median(residuals)),
        "residual_p95": float(np.quantile(residuals, 0.95)),
    })
    return metrics
