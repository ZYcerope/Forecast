"""Optional Parquet audit archive and DuckDB query helpers."""
from pathlib import Path
from typing import TYPE_CHECKING,Any
if TYPE_CHECKING:
    from timber.foundation.engine import FoundationEngine

def export_audit_parquet(engine: FoundationEngine,destination: str|Path)->Path:
    try:
        import pyarrow as pa
        import pyarrow.parquet as pq
    except ImportError as exc:
        raise RuntimeError("Install timber[full] for PyArrow exports") from exc
    target=Path(destination); target.parent.mkdir(parents=True,exist_ok=True)
    rows=engine.list_audit_events(limit=10000)
    if rows:
        table=pa.Table.from_pylist(rows)
    else:
        table=pa.table({"sequence":pa.array([],type=pa.int64()),
            "event_id":pa.array([],type=pa.string()),"event_type":pa.array([],type=pa.string()),
            "aggregate_id":pa.array([],type=pa.string()),"payload_json":pa.array([],type=pa.string()),
            "occurred_at":pa.array([],type=pa.string()),"previous_hash":pa.array([],type=pa.string()),
            "event_hash":pa.array([],type=pa.string()),"payload":pa.array([],type=pa.string())})
    pq.write_table(table,target,compression="zstd")
    return target

def query_audit_parquet(path: str|Path,sql: str="SELECT event_type, COUNT(*) AS n FROM read_parquet(?) GROUP BY event_type ORDER BY n DESC")->list[dict[str,Any]]:
    try: import duckdb
    except ImportError as exc: raise RuntimeError("Install timber[full] for DuckDB analytics") from exc
    with duckdb.connect(":memory:") as db:
        return db.execute(sql,[str(Path(path).resolve())]).fetchdf().to_dict(orient="records")
