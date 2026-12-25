"""Optional Polars ingestion with point-in-time data quality checks."""
from pathlib import Path

def read_polars_csv(path: str|Path,*,date_column: str,target_column: str):
    try: import polars as pl
    except ImportError as exc: raise RuntimeError("Install forecast_update[full] for Polars ingestion") from exc
    frame=pl.read_csv(path,try_parse_dates=True)
    missing={date_column,target_column}-set(frame.columns)
    if missing: raise ValueError("missing columns: "+", ".join(sorted(missing)))
    if frame[date_column].null_count(): raise ValueError("date column contains null values")
    if frame[date_column].n_unique()!=frame.height: raise ValueError("date column contains duplicates")
    if not frame[date_column].is_sorted(): raise ValueError("date column must be chronologically sorted")
    if frame[target_column].null_count(): raise ValueError("target column contains null values")
    if not frame.select(pl.col(target_column).is_finite().all()).item():
        raise ValueError("target column must contain only finite values")
    return frame
