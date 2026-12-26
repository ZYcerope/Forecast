# Data loaders

Historical CSV input is validated for file type, size, row and column bounds, unique headers, chronological dates, and finite numeric targets. `read_csv_frame` loads one bounded dataset into pandas. `iter_csv_frames` yields validated chunks while preserving global chronological order across chunk boundaries. `read_future_csv` validates timestamp-aligned exogenous features supplied for an explicit forecast horizon.

Chunked iteration bounds CSV parsing memory, but it does not make the LightGBM or XGBoost training pipeline out-of-core. Large Parquet and CSV exploration uses the optional Polars lazy scan interface in `forecast_update.data.scan`.
