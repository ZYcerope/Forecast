"""Typed experiment defaults and temporal-plan validation."""
from __future__ import annotations

from collections.abc import Mapping
from numbers import Integral
from typing import Any

from .validation import chronological_holdout, expanding_window_folds

DEFAULTS: dict[str, Any] = {
    "seed": 20261224,
    "n_splits": 8,
    "test_size": 90,
    "gap": 14,
    "min_train_size": 540,
    "holdout_size": 180,
    "selection_metric": "mae",
}

_ALLOWED_METRICS = {"mae", "rmse"}


def _strict_integer(config: Mapping[str, Any], key: str, minimum: int) -> int:
    value = config[key]
    if isinstance(value, bool) or not isinstance(value, Integral):
        raise ValueError(f"{key} must be an integer")
    normalized = int(value)
    if normalized < minimum:
        raise ValueError(f"{key} must be at least {minimum}")
    return normalized


def validate_config(
    config: Mapping[str, Any] | None = None,
    *,
    rows: int | None = None,
) -> dict[str, Any]:
    """Merge known defaults, validate scalar types, and optionally check row capacity."""
    if config is None:
        config = {}
    if not isinstance(config, Mapping):
        raise TypeError("config must be a mapping")

    unknown = set(config) - set(DEFAULTS)
    if unknown:
        raise ValueError(f"unknown configuration keys: {sorted(unknown)}")

    merged = {**DEFAULTS, **dict(config)}
    merged["seed"] = _strict_integer(merged, "seed", 0)
    merged["n_splits"] = _strict_integer(merged, "n_splits", 2)
    merged["test_size"] = _strict_integer(merged, "test_size", 1)
    merged["gap"] = _strict_integer(merged, "gap", 0)
    merged["min_train_size"] = _strict_integer(merged, "min_train_size", 1)
    merged["holdout_size"] = _strict_integer(merged, "holdout_size", 1)

    metric = merged["selection_metric"]
    if not isinstance(metric, str) or metric not in _ALLOWED_METRICS:
        raise ValueError(f"selection_metric must be one of {sorted(_ALLOWED_METRICS)}")

    if rows is not None:
        development_end, _ = chronological_holdout(
            rows,
            holdout_size=merged["holdout_size"],
            gap=merged["gap"],
        )
        expanding_window_folds(
            development_end,
            n_splits=merged["n_splits"],
            test_size=merged["test_size"],
            gap=merged["gap"],
            min_train_size=merged["min_train_size"],
        )
    return merged
