"""Point-in-time tabular features built from timestamps and known numeric inputs."""
from __future__ import annotations

import numpy as np
import pandas as pd

from timber.data.contracts.schema import validate_frame


def build_features(frame: pd.DataFrame) -> pd.DataFrame:
    """Retain usable numeric inputs and append chronology-safe calendar fields.

    Source numeric columns other than date and target are retained. Timestamp
    attributes are appended as ordinary and cyclic features. Missing numeric
    values remain visible to estimators that support them; infinite values are
    rejected because they are rarely meaningful model inputs.
    """
    validate_frame(frame)

    base = frame.drop(columns=["date", "target"]).select_dtypes(
        include=["number", "bool"]
    ).copy()
    dates = pd.to_datetime(frame["date"], errors="raise")
    day_of_week = dates.dt.day_of_week.astype("int8")
    day_of_year = dates.dt.day_of_year.astype("int16")
    month = dates.dt.month.astype("int8")
    quarter = dates.dt.quarter.astype("int8")
    day_of_month = dates.dt.day.astype("int8")
    iso_week = dates.dt.isocalendar().week.astype("int16")

    calendar_columns = {
        "day_of_week": day_of_week,
        "day_of_year": day_of_year,
        "day_of_month": day_of_month,
        "month": month,
        "quarter": quarter,
        "week_of_year": iso_week,
        "is_weekend": (day_of_week >= 5).astype("int8"),
        "day_of_week_sin": np.sin(2.0 * np.pi * day_of_week / 7.0),
        "day_of_week_cos": np.cos(2.0 * np.pi * day_of_week / 7.0),
        "day_of_year_sin": np.sin(2.0 * np.pi * day_of_year / 365.2425),
        "day_of_year_cos": np.cos(2.0 * np.pi * day_of_year / 365.2425),
        "month_sin": np.sin(2.0 * np.pi * (month - 1) / 12.0),
        "month_cos": np.cos(2.0 * np.pi * (month - 1) / 12.0),
    }
    collisions = set(base.columns).intersection(calendar_columns)
    if collisions:
        names = ", ".join(sorted(collisions))
        raise ValueError(f"source features collide with generated calendar columns: {names}")

    features = pd.concat(
        [base, pd.DataFrame(calendar_columns, index=frame.index)],
        axis=1,
    )
    values = features.select_dtypes(include=["number"]).to_numpy(dtype=float)
    if np.isinf(values).any():
        raise ValueError("feature matrix contains infinite values")
    if features.columns.has_duplicates:
        raise ValueError("feature matrix contains duplicate column names")
    return features
