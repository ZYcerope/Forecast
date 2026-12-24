"""Calendar feature construction with no dependency on target values."""
from __future__ import annotations
import pandas as pd

def build_features(frame: pd.DataFrame) -> pd.DataFrame:
    if "date" not in frame:
        raise ValueError("frame must contain a date column")
    out = frame.copy()
    dates = pd.to_datetime(out["date"], errors="coerce")
    if dates.isna().any() or not dates.is_monotonic_increasing or dates.duplicated().any():
        raise ValueError("dates must be unique, non-null, and chronological")
    out["day_of_week"] = dates.dt.day_of_week.astype("int8")
    out["day_of_year"] = dates.dt.day_of_year.astype("int16")
    out["month"] = dates.dt.month.astype("int8")
    out["week_of_year"] = dates.dt.isocalendar().week.astype("int16")
    return out.drop(columns=["date", "target"], errors="ignore").select_dtypes(include="number")
