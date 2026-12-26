# Forecast Update Python package

The canonical Python package provides temporal data contracts, point-in-time features, machine-learning training, future-horizon forecasting, rolling-origin backtesting, uncertainty estimates, diagnostics, reproducible experiment evidence, authenticated inference, and native model artifacts.

The public future-forecasting interface is exposed through `forecast_update.fit_forecaster`, `forecast_update.ForecastingModel`, and `forecast_update.backtest_forecaster`. The API server is created with `forecast_update.forecasting_api.create_forecasting_app`.

Core training uses pandas with LightGBM or XGBoost. Large-file ingestion can use chunked CSV iteration or optional Polars lazy scans. The model-training matrix is currently in-memory; streaming ingestion does not imply out-of-core estimator fitting.
