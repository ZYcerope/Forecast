from __future__ import annotations

import csv
import os
from collections.abc import Iterator, Sequence
from numbers import Integral
from pathlib import Path
import stat

import numpy as np
import pandas as pd

from ..contracts.schema import validate_frame

DEFAULT_MAX_BYTES = 256 * 1024 * 1024
DEFAULT_MAX_ROWS = 2_000_000
DEFAULT_MAX_COLUMNS = 512
DEFAULT_CHUNK_ROWS = 250_000


def _limit(name: str, value: object, maximum: int) -> int:
    if isinstance(value, bool) or not isinstance(value, Integral):
        raise ValueError(f"{name} must be an integer")
    result = int(value)
    if not 1 <= result <= maximum:
        raise ValueError(f"{name} must be between 1 and {maximum}")
    return result


def _open_regular_file(path: str | Path):
    candidate = Path(path).expanduser()
    if candidate.is_symlink():
        raise ValueError("CSV input must not be a symbolic link")
    flags = os.O_RDONLY | getattr(os, "O_CLOEXEC", 0)
    flags |= getattr(os, "O_NOFOLLOW", 0)
    descriptor = os.open(candidate, flags)
    try:
        metadata = os.fstat(descriptor)
        if not stat.S_ISREG(metadata.st_mode):
            raise ValueError("CSV input must be a regular file")
        return os.fdopen(descriptor, "r", encoding="utf-8-sig", newline=""), metadata
    except Exception:
        os.close(descriptor)
        raise


def _validate_header(stream, max_columns: int) -> list[str]:
    header = next(csv.reader(stream), None)
    if not header:
        raise ValueError("CSV must contain a non-empty header row")
    if len(header) > max_columns:
        raise ValueError(f"CSV exceeds the {max_columns}-column limit")
    if len(header) != len(set(header)):
        raise ValueError("CSV column names must be unique")
    if any(not name or not name.strip() for name in header):
        raise ValueError("CSV column names must be non-empty")
    return header


def _normalized_columns(
    frame: pd.DataFrame,
    date_column: str,
    target_column: str,
) -> pd.DataFrame:
    rename_map = {}
    if date_column != "date":
        rename_map[date_column] = "date"
    if target_column != "target":
        rename_map[target_column] = "target"
    normalized = [rename_map.get(column, column) for column in frame.columns]
    if len(normalized) != len(set(normalized)):
        raise ValueError("column renaming would create duplicate date/target fields")
    return frame.rename(columns=rename_map)


def _validate_column_names(date_column: str, target_column: str) -> None:
    if (
        not isinstance(date_column, str)
        or not date_column.strip()
        or not isinstance(target_column, str)
        or not target_column.strip()
        or date_column == target_column
    ):
        raise ValueError("date_column and target_column must be distinct non-empty strings")


def read_csv_frame(
    path: str | Path,
    *,
    date_column: str = "date",
    target_column: str = "target",
    parse_dates: bool = True,
    max_bytes: int = DEFAULT_MAX_BYTES,
    max_rows: int = DEFAULT_MAX_ROWS,
    max_columns: int = DEFAULT_MAX_COLUMNS,
) -> pd.DataFrame:
    byte_limit = _limit("max_bytes", max_bytes, 2**63 - 1)
    row_limit = _limit("max_rows", max_rows, 100_000_000)
    column_limit = _limit("max_columns", max_columns, 16_384)
    _validate_column_names(date_column, target_column)
    if not isinstance(parse_dates, bool):
        raise ValueError("parse_dates must be a boolean")
    stream, metadata = _open_regular_file(path)
    with stream:
        if metadata.st_size > byte_limit:
            raise ValueError(f"CSV input exceeds the {byte_limit}-byte limit")
        header = _validate_header(stream, column_limit)
        if date_column not in header or target_column not in header:
            raise ValueError(f"CSV must contain {date_column!r} and {target_column!r}")
        stream.seek(0)
        frame = pd.read_csv(
            stream,
            compression=None,
            engine="c",
            on_bad_lines="error",
            low_memory=False,
            nrows=row_limit + 1,
        )
    if len(frame) > row_limit:
        raise ValueError(f"CSV input exceeds the {row_limit}-row limit")
    if not frame.columns.is_unique or len(frame.columns) > column_limit:
        raise ValueError("CSV columns must be unique and within the configured limit")
    frame = _normalized_columns(frame, date_column, target_column)
    if parse_dates:
        frame["date"] = pd.to_datetime(frame["date"], errors="coerce")
    frame["target"] = pd.to_numeric(frame["target"], errors="coerce")
    validate_frame(frame)
    return frame


def iter_csv_frames(
    path: str | Path,
    *,
    date_column: str = "date",
    target_column: str = "target",
    chunksize: int = DEFAULT_CHUNK_ROWS,
    max_bytes: int = DEFAULT_MAX_BYTES,
    max_rows: int = DEFAULT_MAX_ROWS,
    max_columns: int = DEFAULT_MAX_COLUMNS,
) -> Iterator[pd.DataFrame]:
    byte_limit = _limit("max_bytes", max_bytes, 2**63 - 1)
    row_limit = _limit("max_rows", max_rows, 100_000_000)
    column_limit = _limit("max_columns", max_columns, 16_384)
    chunk_rows = _limit("chunksize", chunksize, 2_000_000)
    _validate_column_names(date_column, target_column)
    stream, metadata = _open_regular_file(path)
    with stream:
        if metadata.st_size > byte_limit:
            raise ValueError(f"CSV input exceeds the {byte_limit}-byte limit")
        header = _validate_header(stream, column_limit)
        if date_column not in header or target_column not in header:
            raise ValueError(f"CSV must contain {date_column!r} and {target_column!r}")
        stream.seek(0)
        previous_date = None
        total_rows = 0
        reader = pd.read_csv(
            stream,
            compression=None,
            engine="c",
            on_bad_lines="error",
            low_memory=False,
            chunksize=chunk_rows,
        )
        for chunk in reader:
            total_rows += len(chunk)
            if total_rows > row_limit:
                raise ValueError(f"CSV input exceeds the {row_limit}-row limit")
            if not chunk.columns.is_unique or len(chunk.columns) > column_limit:
                raise ValueError("CSV columns must be unique and within the configured limit")
            chunk = _normalized_columns(chunk, date_column, target_column)
            chunk["date"] = pd.to_datetime(chunk["date"], errors="coerce")
            chunk["target"] = pd.to_numeric(chunk["target"], errors="coerce")
            validate_frame(chunk)
            first_date = pd.Timestamp(chunk["date"].iloc[0])
            last_date = pd.Timestamp(chunk["date"].iloc[-1])
            if previous_date is not None and first_date <= previous_date:
                raise ValueError("CSV chunks must be globally chronological and non-overlapping")
            previous_date = last_date
            yield chunk
    if total_rows == 0:
        raise ValueError("CSV must contain at least one data row")


def read_future_csv(
    path: str | Path,
    *,
    feature_columns: Sequence[str] = (),
    max_bytes: int = 64 * 1024 * 1024,
    max_rows: int = 10_000,
    max_columns: int = 513,
) -> pd.DataFrame:
    byte_limit = _limit("max_bytes", max_bytes, 2**63 - 1)
    row_limit = _limit("max_rows", max_rows, 100_000)
    column_limit = _limit("max_columns", max_columns, 16_384)
    features = tuple(feature_columns)
    if any(not isinstance(value, str) or not value.strip() for value in features):
        raise ValueError("feature_columns must contain non-empty strings")
    if len(features) != len(set(features)) or "date" in features or "target" in features:
        raise ValueError("future feature columns must be unique and cannot contain date or target")
    required = {"date", *features}
    stream, metadata = _open_regular_file(path)
    with stream:
        if metadata.st_size > byte_limit:
            raise ValueError(f"future CSV input exceeds the {byte_limit}-byte limit")
        header = _validate_header(stream, column_limit)
        if set(header) != required:
            raise ValueError(f"future CSV must contain exactly {sorted(required)}")
        stream.seek(0)
        frame = pd.read_csv(
            stream,
            compression=None,
            engine="c",
            on_bad_lines="error",
            low_memory=False,
            nrows=row_limit + 1,
        )
    if len(frame) > row_limit:
        raise ValueError(f"future CSV input exceeds the {row_limit}-row limit")
    if frame.empty or not frame.columns.is_unique:
        raise ValueError("future CSV must contain rows and unique columns")
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce")
    dates = pd.DatetimeIndex(frame["date"])
    if dates.isna().any() or dates.has_duplicates or not dates.is_monotonic_increasing:
        raise ValueError("future dates must be unique, non-null, and chronological")
    for column in features:
        values = pd.to_numeric(frame[column], errors="coerce").to_numpy(dtype=np.float64)
        if not np.isfinite(values).all():
            raise ValueError(f"future feature {column!r} must contain finite numeric values")
        frame[column] = values
    return frame.loc[:, ["date", *features]].reset_index(drop=True)


__all__ = [
    "DEFAULT_CHUNK_ROWS",
    "DEFAULT_MAX_BYTES",
    "DEFAULT_MAX_COLUMNS",
    "DEFAULT_MAX_ROWS",
    "iter_csv_frames",
    "read_csv_frame",
    "read_future_csv",
]
