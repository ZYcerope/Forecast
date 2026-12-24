"""Lag and rolling features constructed strictly from earlier target rows."""
from __future__ import annotations
from collections.abc import Iterable
import pandas as pd

def add_lag_features(
    frame: pd.DataFrame,
    *,
    target_column: str = "target",
    lags: Iterable[int] = (1, 7, 14),
    rolling_windows: Iterable[int] = (7, 14),
) -> pd.DataFrame:
    if target_column not in frame:
        raise ValueError(f"missing target column: {target_column}")
    lag_values = tuple(sorted(set(lags)))
    windows = tuple(sorted(set(rolling_windows)))
    if any(not isinstance(value, int) or isinstance(value, bool) or value < 1
           for value in lag_values + windows):
        raise ValueError("lags and rolling windows must contain positive integers")
    out = frame.copy()
    target = pd.to_numeric(out[target_column], errors="coerce")
    if target.isna().any():
        raise ValueError("target column must be numeric and non-null")
    for lag in lag_values:
        out[f"{target_column}_lag_{lag}"] = target.shift(lag)
    for window in windows:
        out[f"{target_column}_rolling_mean_{window}"] = (
            target.shift(1).rolling(window=window, min_periods=window).mean()
        )
    return out
