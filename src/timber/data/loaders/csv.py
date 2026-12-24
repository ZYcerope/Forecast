"""CSV reader that applies the shared date and target contract."""
from __future__ import annotations
from pathlib import Path
import pandas as pd
from ..contracts.schema import validate_frame

def read_csv_frame(
    path: str | Path,
    *,
    date_column: str = "date",
    target_column: str = "target",
    parse_dates: bool = True,
) -> pd.DataFrame:
    frame = pd.read_csv(path)
    if date_column not in frame or target_column not in frame:
        raise ValueError(f"CSV must contain {date_column!r} and {target_column!r}")
    if parse_dates:
        frame[date_column] = pd.to_datetime(frame[date_column], errors="coerce")
    if date_column != "date" or target_column != "target":
        frame = frame.rename(columns={date_column: "date", target_column: "target"})
    validate_frame(frame)
    return frame
