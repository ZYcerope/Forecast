"""Schema, chronology, and finite-value checks for tabular regression inputs."""
from __future__ import annotations
from collections.abc import Iterable
import numpy as np
import pandas as pd

def validate_columns(frame: pd.DataFrame, required: Iterable[str]) -> None:
    if not isinstance(frame, pd.DataFrame):
        raise TypeError("frame must be a pandas DataFrame")
    missing = set(required) - set(frame.columns)
    if missing:
        raise ValueError(f"missing required columns: {sorted(missing)}")

def validate_frame(frame: pd.DataFrame) -> None:
    """Require a unique chronological date index and a finite numeric target."""
    validate_columns(frame, ("date", "target"))
    dates = pd.to_datetime(frame["date"], errors="coerce")
    if dates.isna().any() or not dates.is_monotonic_increasing or dates.duplicated().any():
        raise ValueError("dates must be unique, non-null, and chronological")
    target = pd.to_numeric(frame["target"], errors="coerce").to_numpy(dtype=float)
    if not np.isfinite(target).all():
        raise ValueError("target must contain finite numeric values")
