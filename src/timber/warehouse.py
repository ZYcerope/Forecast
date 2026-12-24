"""Optional paged Parquet audit exports and DuckDB query helpers."""
from __future__ import annotations

import os
from pathlib import Path
import tempfile
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from timber.foundation.engine import FoundationEngine

_AUDIT_COLUMNS = (
    "sequence",
    "event_id",
    "event_type",
    "aggregate_id",
    "payload_json",
    "occurred_at",
    "previous_hash",
    "event_hash",
)


def _audit_schema(pa):
    return pa.schema([
        ("sequence", pa.int64()),
        ("event_id", pa.string()),
        ("event_type", pa.string()),
        ("aggregate_id", pa.string()),
        ("payload_json", pa.string()),
        ("occurred_at", pa.string()),
        ("previous_hash", pa.string()),
        ("event_hash", pa.string()),
    ])


def export_audit_parquet(
    engine: FoundationEngine,
    destination: str | Path,
    *,
    page_size: int = 5000,
) -> Path:
    """Export every audit event in bounded pages using an atomic destination swap.

    The on-disk schema stores canonical payload JSON as a string. This keeps the
    Parquet schema stable even when different event types have different payload
    keys. Pagination prevents the service's maximum API page size from silently
    truncating long audit journals.
    """
    if isinstance(page_size, bool) or not isinstance(page_size, int) or not 1 <= page_size <= 10000:
        raise ValueError("page_size must be an integer between 1 and 10000")
    try:
        import pyarrow as pa
        import pyarrow.parquet as pq
    except ImportError as exc:
        raise RuntimeError("Install timber[full] for PyArrow exports") from exc

    target = Path(destination).expanduser().resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    schema = _audit_schema(pa)
    temporary_path: Path | None = None
    offset = 0
    exported = 0

    try:
        with tempfile.NamedTemporaryFile(
            prefix=f".{target.name}.",
            suffix=".parquet.tmp",
            dir=target.parent,
            delete=False,
        ) as temporary:
            temporary_path = Path(temporary.name)

        with pq.ParquetWriter(temporary_path, schema, compression="zstd") as writer:
            while True:
                page = engine.list_audit_events(limit=page_size, offset=offset)
                if not page:
                    break
                records = [
                    {column: event[column] for column in _AUDIT_COLUMNS}
                    for event in page
                ]
                table = pa.Table.from_pylist(records, schema=schema)
                writer.write_table(table, row_group_size=page_size)
                page_count = len(page)
                offset += page_count
                exported += page_count
                if page_count < page_size:
                    break

        with temporary_path.open("rb") as stream:
            os.fsync(stream.fileno())
        temporary_path.replace(target)
        return target
    except Exception:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
        raise


def query_audit_parquet(
    path: str | Path,
    sql: str = (
        "SELECT event_type, COUNT(*) AS n "
        "FROM read_parquet(?) GROUP BY event_type ORDER BY n DESC"
    ),
) -> list[dict[str, Any]]:
    """Run an explicit DuckDB query against a Parquet archive."""
    try:
        import duckdb
    except ImportError as exc:
        raise RuntimeError("Install timber[full] for DuckDB analytics") from exc
    source = Path(path).expanduser().resolve()
    if not source.is_file():
        raise FileNotFoundError(source)
    with duckdb.connect(":memory:") as database:
        return database.execute(sql, [str(source)]).fetchdf().to_dict(orient="records")
