"""Calendar features derived from timestamps, without target dependencies."""
from __future__ import annotations
import pandas as pd

def build_features(frame: pd.DataFrame) -> pd.DataFrame:
    if "date" not in frame:
        raise ValueError("frame must contain a date column")
    dates = pd.to_datetime(frame["date"], errors="coerce")
    if dates.isna().any() or not dates.is_monotonic_increasing or dates.duplicated().any():
        raise ValueError("dates must be unique, non-null, and chronological")
    features = pd.DataFrame(index=frame.index)
    features["day_of_week"] = dates.dt.day_of_week.astype("int8")
    features["day_of_year"] = dates.dt.day_of_year.astype("int16")
    features["month"] = dates.dt.month.astype("int8")
    features["week_of_year"] = dates.dt.isocalendar().week.astype("int16")
    return features
