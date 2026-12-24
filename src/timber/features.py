"""Point-in-time-safe calendar feature construction."""
from __future__ import annotations
import pandas as pd

def build_features(frame: pd.DataFrame) -> pd.DataFrame:
    out=frame.copy()
    dates=pd.to_datetime(out["date"])
    out["day_of_week"]=dates.dt.dayofweek.astype("int8")
    out["day_of_year"]=dates.dt.dayofyear.astype("int16")
    out["month"]=dates.dt.month.astype("int8")
    out["week_of_year"]=dates.dt.isocalendar().week.astype("int16")
    return out.drop(columns=["date","target"],errors="ignore").select_dtypes(include="number")
