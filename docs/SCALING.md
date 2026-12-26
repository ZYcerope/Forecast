# Large-data workflow and scale boundaries

## Available data paths

| Path | Use case | Memory behaviour |
|---|---|---|
| \`read_csv_frame\` | Load one validated CSV table | Materializes a bounded pandas DataFrame |
| \`iter_csv_frames\` | Process a large CSV in ordered batches | Yields one pandas chunk at a time |
| \`read_future_csv\` | Validate a known future feature table | Materializes a bounded forecast-horizon table |
| \`scan_dataset\` | Build a lazy Polars query over CSV or Parquet | Defers reading until query execution |
| \`collect_dataset\` | Execute a Polars lazy query | Uses Polars streaming execution by default |
| DuckDB | Filter, aggregate, join, and inspect Parquet datasets | Uses vectorized execution and can stream intermediate data |

## Chunked CSV ingestion

\`\`\`python
from forecast_update.data.loaders import iter_csv_frames

for chunk in iter_csv_frames(
    "data/events.csv",
    chunksize=250_000,
    max_rows=10_000_000,
    max_bytes=2_000_000_000,
):
    update_incremental_statistics(chunk)
\`\`\`

The loader checks the file is a regular non-symlink file, enforces byte/row/column limits, validates headers and required fields, checks finite targets, and verifies that dates remain unique and globally chronological across chunk boundaries.

Chunked iteration does not automatically make an operation incremental. The consumer must avoid concatenating every chunk back into one large DataFrame if the goal is to bound memory.

## Lazy Polars scans

\`\`\`python
import polars as pl

from forecast_update.data import collect_dataset, scan_dataset

query = scan_dataset(
    "data/partitioned/*.parquet",
    columns=["date", "store_id", "demand"],
)
filtered = query.filter(pl.col("store_id") != "")
result = collect_dataset(filtered, streaming=True)
\`\`\`

Use lazy \`scan_*\` sources rather than eager \`read_*\` when a query can project or filter data before materialization. Polars can optimize source reads and execute supported operations in streaming batches. Streaming support depends on the operator and Polars execution engine; inspect the query plan and test the specific workload.

## Parquet and DuckDB

DuckDB can query Parquet files directly and apply projection and filter pushdown. Parquet row-group statistics allow many queries to skip irrelevant row groups. Partition layouts and row-group sizes affect parallelism and scan performance; measure the workload rather than treating one layout as universally optimal.

\`\`\`python
import duckdb

connection = duckdb.connect()
summary = connection.execute(
    """
    SELECT store_id, COUNT(*) AS observations, AVG(demand) AS mean_demand
    FROM read_parquet('data/partitioned/**/*.parquet')
    WHERE date >= DATE '2025-01-01'
    GROUP BY store_id
    ORDER BY store_id
    """
).fetchdf()
\`\`\`

For file collections with repeated joins and queries, benchmarking a persistent DuckDB table against direct Parquet scans may be worthwhile. Direct Parquet querying can reduce storage duplication, while a loaded table can improve repeated join-heavy workloads.

## Training memory boundary

Forecast Update 0.3.2 still builds a pandas feature matrix before calling LightGBM or XGBoost. CSV chunk iteration and lazy analytics do not change that estimator contract. The current implementation is suitable when the final feature matrix fits available memory.

For a dataset larger than memory:

- use Polars or DuckDB to filter, aggregate, partition, and select only useful columns;
- reduce feature cardinality and retain only the training grain needed for the model;
- use Parquet to avoid repeated text parsing;
- measure peak resident memory during feature construction and fit;
- train on representative time-preserving samples only when the sampling design preserves the deployment problem;
- use an out-of-core or distributed trainer when the complete feature matrix cannot fit safely in memory.

Do not claim distributed training or unlimited scale from the existence of a streaming reader.

## Operational measurements

Record data rows, columns, file size, partition count, row-group layout, selected columns, query plan, wall time, peak memory, CPU thread count, and library versions. Compare performance under controlled hardware and repeat runs. A single small synthetic benchmark is not evidence of large-dataset throughput.
