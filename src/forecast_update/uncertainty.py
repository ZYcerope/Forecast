"""Empirical prediction intervals for chronological forecasting evaluation.

Intervals are calibrated from out-of-fold rolling-origin absolute errors. The
result is an empirical diagnostic, not a distribution-free coverage guarantee:
temporal dependence, structural breaks, and distribution shift can invalidate
exchangeability assumptions used by classical conformal prediction.
"""
from __future__ import annotations

from math import ceil
from numbers import Real

import numpy as np


def _finite_vector(values: object, name: str) -> np.ndarray:
    try:
        vector = np.asarray(values, dtype=np.float64).reshape(-1)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(f"{name} must be a numeric vector") from exc
    if vector.size == 0:
        raise ValueError(f"{name} must not be empty")
    if not np.isfinite(vector).all():
        raise ValueError(f"{name} must contain only finite values")
    return vector


def validate_alpha(alpha: object) -> float:
    """Return a valid miscoverage rate strictly between zero and one."""
    if isinstance(alpha, bool) or not isinstance(alpha, Real):
        raise ValueError("alpha must be a real number strictly between zero and one")
    value = float(alpha)
    if not np.isfinite(value) or not 0.0 < value < 1.0:
        raise ValueError("alpha must be a real number strictly between zero and one")
    return value


def calibrate_absolute_error_radius(
    y_true: object,
    y_pred: object,
    *,
    alpha: float = 0.1,
) -> float:
    """Calibrate a symmetric radius using the finite-sample absolute-error quantile.

    The one-indexed quantile rank is ceil((n + 1) * (1 - alpha)), capped at n.
    Callers must provide out-of-fold predictions, never in-sample fitted values.
    """
    miscoverage = validate_alpha(alpha)
    actual = _finite_vector(y_true, "y_true")
    predicted = _finite_vector(y_pred, "y_pred")
    if actual.size != predicted.size:
        raise ValueError("y_true and y_pred must have equal length")
    try:
        with np.errstate(over="raise", invalid="raise"):
            scores = np.abs(actual - predicted)
    except FloatingPointError as exc:
        raise ValueError("calibration residuals exceeded the finite float64 range") from exc
    if not np.isfinite(scores).all():
        raise ValueError("calibration residuals must be finite")
    rank = min(scores.size, ceil((scores.size + 1) * (1.0 - miscoverage)))
    return float(np.partition(scores, rank - 1)[rank - 1])


def prediction_interval(
    y_pred: object,
    radius: float,
) -> tuple[np.ndarray, np.ndarray]:
    """Build symmetric lower and upper bounds around finite point predictions."""
    predicted = _finite_vector(y_pred, "y_pred")
    if isinstance(radius, bool) or not isinstance(radius, Real):
        raise ValueError("radius must be a finite non-negative real number")
    value = float(radius)
    if not np.isfinite(value) or value < 0:
        raise ValueError("radius must be a finite non-negative real number")
    try:
        with np.errstate(over="raise", invalid="raise"):
            lower = predicted - value
            upper = predicted + value
    except FloatingPointError as exc:
        raise ValueError("prediction interval exceeded the finite float64 range") from exc
    if not np.isfinite(lower).all() or not np.isfinite(upper).all():
        raise ValueError("prediction interval bounds must be finite")
    return lower, upper


def interval_metrics(
    y_true: object,
    lower: object,
    upper: object,
    *,
    alpha: float = 0.1,
) -> dict[str, float | int]:
    """Score empirical coverage, width, and the proper Winkler interval score."""
    miscoverage = validate_alpha(alpha)
    actual = _finite_vector(y_true, "y_true")
    lower_bound = _finite_vector(lower, "lower")
    upper_bound = _finite_vector(upper, "upper")
    if not (actual.size == lower_bound.size == upper_bound.size):
        raise ValueError("y_true, lower, and upper must have equal length")
    if np.any(lower_bound > upper_bound):
        raise ValueError("lower bounds must not exceed upper bounds")

    try:
        with np.errstate(over="raise", invalid="raise"):
            widths = upper_bound - lower_bound
            below = actual < lower_bound
            above = actual > upper_bound
            score = widths.copy()
            score[below] += (2.0 / miscoverage) * (lower_bound[below] - actual[below])
            score[above] += (2.0 / miscoverage) * (actual[above] - upper_bound[above])
            mean_width = float(np.mean(widths, dtype=np.float64))
            mean_score = float(np.mean(score, dtype=np.float64))
    except FloatingPointError as exc:
        raise ValueError("interval metric arithmetic exceeded the finite float64 range") from exc

    if not np.isfinite(widths).all() or not np.isfinite(score).all():
        raise ValueError("interval metrics must be finite")
    coverage = float(np.mean((actual >= lower_bound) & (actual <= upper_bound)))
    nominal = 1.0 - miscoverage
    return {
        "alpha": miscoverage,
        "nominal_coverage": nominal,
        "empirical_coverage": coverage,
        "coverage_gap": coverage - nominal,
        "mean_width": mean_width,
        "median_width": float(np.median(widths)),
        "winkler_interval_score": mean_score,
        "misses": int(np.count_nonzero(below | above)),
        "rows": int(actual.size),
    }


__all__ = [
    "calibrate_absolute_error_radius",
    "interval_metrics",
    "prediction_interval",
    "validate_alpha",
]
