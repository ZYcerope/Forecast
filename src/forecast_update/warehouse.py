"""Paged Parquet audit archive and parameterised DuckDB query helpers."""
from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from forecast_update.foundation.engine import FoundationEngine


def export_audit_parquet(
    engine: FoundationEngine,
    destination: str | Path,
    *,
    batch_size: int = 10_000,
) -> Path:
    """Export every audit event in bounded pages without truncating at one query limit.

    Event-specific payloads are preserved as canonical JSON text in payload_json.
    The decoded payload dictionary is removed before Arrow schema inference so
    heterogeneous event payload keys cannot create incompatible row-group schemas.
    """
    if isinstance(batch_size, bool) or not isinstance(batch_size, int):
        raise ValueError("batch_size must be an integer")
    if not 1 <= batch_size <= 10_000:
        raise ValueError("batch_size must be between 1 and 10000")
    try:
        import pyarrow as pa
        import pyarrow.parquet as pq
    except ImportError as exc:
        raise RuntimeError("Install forecast_update[lakehouse] for PyArrow exports") from exc

    target = Path(destination)
    target.parent.mkdir(parents=True, exist_ok=True)
    writer = None
    schema = None
    offset = 0

    try:
        while True:
            rows = engine.list_audit_events(limit=batch_size, offset=offset)
            if not rows:
                break
            records = [
                {key: value for key, value in row.items() if key != "payload"}
                for row in rows
            ]
            table = pa.Table.from_pylist(records)
            if writer is None:
                schema = table.schema
                writer = pq.ParquetWriter(target, schema, compression="zstd")
            elif table.schema != schema:
                table = table.cast(schema)
            writer.write_table(table)
            offset += len(rows)
            if len(rows) < batch_size:
                break
    finally:
        if writer is not None:
            writer.close()

    if writer is None:
        table = pa.table({
            "sequence": pa.array([], type=pa.int64()),
            "event_id": pa.array([], type=pa.string()),
            "event_type": pa.array([], type=pa.string()),
            "aggregate_id": pa.array([], type=pa.string()),
            "payload_json": pa.array([], type=pa.string()),
            "occurred_at": pa.array([], type=pa.string()),
            "previous_hash": pa.array([], type=pa.string()),
            "event_hash": pa.array([], type=pa.string()),
        })
        pq.write_table(table, target, compression="zstd")
    return target


def query_audit_parquet(
    path: str | Path,
    sql: str = (
        "SELECT event_type, COUNT(*) AS n FROM read_parquet(?) "
        "GROUP BY event_type ORDER BY n DESC"
    ),
) -> list[dict[str, Any]]:
    """Run a read-only DuckDB query with the file path bound as a parameter."""
    try:
        import duckdb
    except ImportError as exc:
        raise RuntimeError("Install forecast_update[lakehouse] for DuckDB analytics") from exc
    with duckdb.connect(":memory:") as database:
        return database.execute(
            sql,
            [str(Path(path).expanduser().resolve())],
        ).fetchdf().to_dict(orient="records")
