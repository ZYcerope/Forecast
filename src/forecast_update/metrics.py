"""Numerically guarded regression metrics with explicit denominator policies.

All percentage metrics are returned in percentage points. MAPE excludes rows
whose absolute target is at or below epsilon. WAPE uses the sum of absolute
targets as its denominator. sMAPE excludes rows where both target and
prediction are effectively zero. MASE uses a training-only seasonal-naive
scale and is reported only when a training reference is supplied.
"""
from __future__ import annotations

from numbers import Real

import numpy as np


def _finite_vector(values: object, name: str) -> np.ndarray:
    """Convert a numeric input to a finite float64 vector."""
    try:
        vector = np.asarray(values, dtype=np.float64).reshape(-1)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(f"{name} must be a one-dimensional numeric sequence") from exc
    if vector.size == 0:
        raise ValueError(f"{name} must not be empty")
    if not np.isfinite(vector).all():
        raise ValueError(f"{name} must contain only finite values")
    return vector


def regression_metrics(
    y_true: object,
    y_pred: object,
    *,
    epsilon: float = 1e-8,
    y_train: object | None = None,
    seasonal_period: int = 1,
) -> dict[str, float | int | None]:
    """Calculate MAE, RMSE, MAPE, WAPE, sMAPE, and optional MASE.

    MAPE ignores near-zero targets. WAPE divides total absolute error by the
    sum of absolute targets. sMAPE ignores rows where both target and
    prediction are near zero. MASE uses only y_train to estimate its
    seasonal-naive scale; validation and holdout rows must never be supplied.
    """
    actual = _finite_vector(y_true, "y_true")
    predicted = _finite_vector(y_pred, "y_pred")
    if actual.size != predicted.size:
        raise ValueError("y_true and y_pred must have equal length")
    if isinstance(epsilon, bool) or not isinstance(epsilon, Real):
        raise ValueError("epsilon must be a finite non-negative number")
    epsilon_value = float(epsilon)
    if not np.isfinite(epsilon_value) or epsilon_value < 0:
        raise ValueError("epsilon must be a finite non-negative number")
    if (
        isinstance(seasonal_period, bool)
        or not isinstance(seasonal_period, int)
        or seasonal_period < 1
    ):
        raise ValueError("seasonal_period must be a positive integer")

    try:
        with np.errstate(over="raise", invalid="raise", divide="raise"):
            error = predicted - actual
            absolute_error = np.abs(error)
            absolute_actual = np.abs(actual)
            absolute_prediction = np.abs(predicted)

            mape_mask = absolute_actual > epsilon_value
            smape_denominator = absolute_actual + absolute_prediction
            smape_mask = smape_denominator > epsilon_value

            mape_values = np.zeros_like(absolute_error)
            np.divide(
                100.0 * absolute_error,
                absolute_actual,
                out=mape_values,
                where=mape_mask,
            )
            smape_values = np.zeros_like(absolute_error)
            np.divide(
                200.0 * absolute_error,
                smape_denominator,
                out=smape_values,
                where=smape_mask,
            )

            wape_denominator = float(np.sum(absolute_actual, dtype=np.float64))
            wape_pct = (
                None
                if wape_denominator <= epsilon_value
                else float(
                    np.sum(absolute_error, dtype=np.float64)
                    / wape_denominator
                    * 100.0
                )
            )
            mape_pct = (
                None
                if not bool(mape_mask.any())
                else float(np.mean(mape_values[mape_mask], dtype=np.float64))
            )
            smape_pct = (
                None
                if not bool(smape_mask.any())
                else float(np.mean(smape_values[smape_mask], dtype=np.float64))
            )

            mae = float(np.mean(absolute_error, dtype=np.float64))
            rmse = float(np.sqrt(np.mean(np.square(error), dtype=np.float64)))

            mase: float | None = None
            mase_scale: float | None = None
            if y_train is not None:
                training = _finite_vector(y_train, "y_train")
                if training.size <= seasonal_period:
                    raise ValueError(
                        "y_train must contain more rows than seasonal_period for MASE"
                    )
                naive_errors = np.abs(
                    training[seasonal_period:] - training[:-seasonal_period]
                )
                scale = float(np.mean(naive_errors, dtype=np.float64))
                mase_scale = scale
                if scale > epsilon_value:
                    mase = mae / scale
    except FloatingPointError as exc:
        raise ValueError(
            "metric arithmetic exceeded the supported finite float64 range"
        ) from exc

    numeric_results = [
        mae,
        rmse,
        wape_denominator,
        *[value for value in (mape_pct, wape_pct, smape_pct, mase, mase_scale) if value is not None],
    ]
    if not np.isfinite(np.asarray(numeric_results, dtype=np.float64)).all():
        raise ValueError("metric result must contain only finite numeric values")

    return {
        "mae": mae,
        "rmse": rmse,
        "mape_pct": mape_pct,
        "mape_rows": int(mape_mask.sum()),
        "wape_pct": wape_pct,
        "wape_denominator": wape_denominator,
        "smape_pct": smape_pct,
        "smape_rows": int(smape_mask.sum()),
        "mase": mase,
        "mase_scale": mase_scale,
        "mase_seasonal_period": seasonal_period if y_train is not None else None,
        "rows": int(actual.size),
    }
