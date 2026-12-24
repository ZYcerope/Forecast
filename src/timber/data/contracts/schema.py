"""Schema, chronology, and finite-value checks for tabular regression inputs."""
from __future__ import annotations

from collections.abc import Iterable

import numpy as np
import pandas as pd


def validate_columns(frame: pd.DataFrame, required: Iterable[str]) -> None:
    """Validate the frame type, column uniqueness, and required field set."""
    if not isinstance(frame, pd.DataFrame):
        raise TypeError("frame must be a pandas DataFrame")
    if not frame.columns.is_unique:
        raise ValueError("frame columns must be unique")
    required_columns = tuple(required)
    if not required_columns:
        raise ValueError("required columns must not be empty")
    missing = set(required_columns) - set(frame.columns)
    if missing:
        raise ValueError(f"missing required columns: {sorted(missing)}")


def validate_frame(frame: pd.DataFrame) -> None:
    """Require unique chronological dates and a finite numeric target."""
    validate_columns(frame, ("date", "target"))
    if frame.empty:
        raise ValueError("frame must not be empty")
    dates = pd.to_datetime(frame["date"], errors="coerce")
    if dates.isna().any() or not dates.is_monotonic_increasing or dates.duplicated().any():
        raise ValueError("dates must be unique, non-null, and chronological")
    try:
        target = pd.to_numeric(frame["target"], errors="coerce").to_numpy(dtype=np.float64)
    except (TypeError, ValueError) as exc:
        raise ValueError("target must be numeric") from exc
    if not np.isfinite(target).all():
        raise ValueError("target must contain finite numeric values")
