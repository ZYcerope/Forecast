"""Validated defaults and shared runtime configuration for reproducible experiments."""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any

DEFAULTS: dict[str, Any] = {
    "seed": 20261224,
    "n_splits": 8,
    "test_size": 90,
    "gap": 14,
    "min_train_size": 540,
    "holdout_size": 180,
    "holdout_gap": 14,
    "n_jobs": 4,
    "benchmark_repeats": 1,
    "selection_metric": "mae",
}

_INTEGER_FIELDS = {
    "seed": 0,
    "n_splits": 2,
    "test_size": 1,
    "gap": 0,
    "min_train_size": 1,
    "holdout_size": 1,
    "holdout_gap": 0,
    "n_jobs": 1,
    "benchmark_repeats": 1,
}
_SELECTION_METRICS = {"mae", "rmse", "mape_pct"}


def validate_config(
    config: Mapping[str, Any] | None = None,
    *,
    rows: int | None = None,
) -> dict[str, Any]:
    """Merge defaults and reject unknown, ill-typed, or impossible settings."""
    if config is not None and not isinstance(config, Mapping):
        raise TypeError("config must be a mapping")

    supplied = dict(config or {})
    unknown = supplied.keys() - DEFAULTS.keys()
    if unknown:
        raise ValueError(f"unknown configuration fields: {', '.join(sorted(unknown))}")

    merged = {**DEFAULTS, **supplied}
    for name, minimum in _INTEGER_FIELDS.items():
        value = merged[name]
        if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
            raise ValueError(f"{name} must be an integer greater than or equal to {minimum}")

    metric = merged["selection_metric"]
    if not isinstance(metric, str) or metric not in _SELECTION_METRICS:
        raise ValueError(
            f"selection_metric must be one of {', '.join(sorted(_SELECTION_METRICS))}"
        )

    if rows is not None:
        if isinstance(rows, bool) or not isinstance(rows, int) or rows < 1:
            raise ValueError("rows must be a positive integer")
        required = (
            merged["min_train_size"]
            + merged["gap"]
            + merged["n_splits"] * merged["test_size"]
            + merged["holdout_gap"]
            + merged["holdout_size"]
        )
        if rows < required:
            raise ValueError(f"configuration requires at least {required} rows, received {rows}")
    return merged
