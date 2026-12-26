from __future__ import annotations

from pathlib import Path
from typing import Any


def scan_dataset(
    path: str | Path,
    *,
    columns: list[str] | tuple[str, ...] | None = None,
    row_limit: int | None = None,
):
    try:
        import polars as pl
    except ImportError as exc:
        raise RuntimeError("Install forecast-update[full] to scan large datasets with Polars") from exc
    source = str(path)
    suffix = Path(source).suffix.lower()
    if suffix == ".csv":
        lazy = pl.scan_csv(source, try_parse_dates=True)
    elif suffix in {".parquet", ".pq"}:
        lazy = pl.scan_parquet(source)
    else:
        raise ValueError("dataset path must target CSV or Parquet data")
    if columns is not None:
        if isinstance(columns, (str, bytes)):
            raise ValueError("columns must be a sequence of column names")
        selected = tuple(columns)
        if not selected or any(not isinstance(value, str) or not value for value in selected):
            raise ValueError("columns must contain non-empty column names")
        if len(selected) != len(set(selected)):
            raise ValueError("columns must not contain duplicates")
        available = set(lazy.collect_schema().names())
        missing = set(selected).difference(available)
        if missing:
            raise ValueError(f"dataset is missing columns: {sorted(missing)}")
        lazy = lazy.select(list(selected))
    if row_limit is not None:
        if isinstance(row_limit, bool) or not isinstance(row_limit, int) or row_limit < 1:
            raise ValueError("row_limit must be a positive integer")
        lazy = lazy.limit(row_limit)
    return lazy


def collect_dataset(lazy_frame: Any, *, streaming: bool = True):
    if not callable(getattr(lazy_frame, "collect", None)):
        raise TypeError("lazy_frame must expose a collect method")
    if not isinstance(streaming, bool):
        raise ValueError("streaming must be a boolean")
    return lazy_frame.collect(engine="streaming" if streaming else "auto")


__all__ = ["collect_dataset", "scan_dataset"]
