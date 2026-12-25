"""Bounded CSV ingestion for time-indexed tabular data."""
from __future__ import annotations

import csv
import os
from numbers import Integral
from pathlib import Path
import stat

import pandas as pd

from ..contracts.schema import validate_frame

DEFAULT_MAX_BYTES = 256 * 1024 * 1024
DEFAULT_MAX_ROWS = 2_000_000
DEFAULT_MAX_COLUMNS = 512


def _limit(name: str, value: object, maximum: int) -> int:
    if isinstance(value, bool) or not isinstance(value, Integral):
        raise ValueError(f"{name} must be an integer")
    result = int(value)
    if not 1 <= result <= maximum:
        raise ValueError(f"{name} must be between 1 and {maximum}")
    return result


def _open_regular_file(path: str | Path):
    """Open a local regular file without following a final-component symlink."""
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
    """Read bounded CSV data with strict schema, file, and header checks.

    Automatic decompression is disabled. This avoids archive expansion surprises.
    Trusted local callers may explicitly raise the default limits when needed.
    """
    byte_limit = _limit("max_bytes", max_bytes, 2**63 - 1)
    row_limit = _limit("max_rows", max_rows, 100_000_000)
    column_limit = _limit("max_columns", max_columns, 16_384)
    if (
        not isinstance(date_column, str)
        or not date_column.strip()
        or not isinstance(target_column, str)
        or not target_column.strip()
        or date_column == target_column
    ):
        raise ValueError("date_column and target_column must be distinct non-empty strings")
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

    rename_map = {}
    if date_column != "date":
        rename_map[date_column] = "date"
    if target_column != "target":
        rename_map[target_column] = "target"
    normalized = [rename_map.get(column, column) for column in frame.columns]
    if len(normalized) != len(set(normalized)):
        raise ValueError("column renaming would create duplicate date/target fields")
    frame = frame.rename(columns=rename_map)

    if parse_dates:
        frame["date"] = pd.to_datetime(frame["date"], errors="coerce")
    frame["target"] = pd.to_numeric(frame["target"], errors="coerce")
    validate_frame(frame)
    return frame
