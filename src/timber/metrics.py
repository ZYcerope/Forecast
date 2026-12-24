"""Regression metrics with strict input checks and explicit MAPE semantics."""
from __future__ import annotations

from numbers import Real

import numpy as np


def _metric_vector(values: object, *, name: str) -> np.ndarray:
    try:
        array = np.asarray(values, dtype=np.float64)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(f"{name} must be a one-dimensional numeric array") from exc
    if array.ndim != 1:
        raise ValueError(f"{name} must be one-dimensional; got shape {array.shape}")
    if array.size == 0:
        raise ValueError(f"{name} must not be empty")
    if not np.isfinite(array).all():
        raise ValueError(f"{name} must contain only finite values")
    return array


def regression_metrics(
    y_true: object,
    y_pred: object,
    *,
    epsilon: float = 1e-8,
) -> dict[str, float | int | None]:
    """Return MAE, RMSE, and zero-safe MAPE in percentage points.

    MAPE excludes observations for which abs(y_true) is at or below epsilon.
    The mape_rows field makes the denominator policy visible to reports.
    """
    actual = _metric_vector(y_true, name="y_true")
    predicted = _metric_vector(y_pred, name="y_pred")
    if actual.size != predicted.size:
        raise ValueError(
            f"metric arrays must have equal length; got {actual.size} and {predicted.size}"
        )
    if isinstance(epsilon, bool) or not isinstance(epsilon, Real):
        raise ValueError("epsilon must be a finite non-negative real number")
    epsilon_value = float(epsilon)
    if not np.isfinite(epsilon_value) or epsilon_value < 0.0:
        raise ValueError("epsilon must be a finite non-negative real number")

    with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
        residual = predicted - actual
        absolute_error = np.abs(residual)
        mae = float(np.mean(absolute_error))
        rmse = float(np.sqrt(np.mean(np.square(residual))))

    if not np.isfinite(residual).all() or not np.isfinite(mae) or not np.isfinite(rmse):
        raise ValueError("metric calculation overflowed; rescale the input values")

    included = np.abs(actual) > epsilon_value
    included_rows = int(np.count_nonzero(included))
    if included_rows:
        percentage_errors = np.abs(residual[included] / actual[included])
        mape_pct = float(np.mean(percentage_errors) * 100.0)
        if not np.isfinite(mape_pct):
            raise ValueError("MAPE calculation overflowed; review target scale and epsilon")
    else:
        mape_pct = None

    return {
        "mae": mae,
        "rmse": rmse,
        "mape_pct": mape_pct,
        "mape_rows": included_rows,
        "rows": int(actual.size),
    }
