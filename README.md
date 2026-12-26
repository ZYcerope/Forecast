# Forecast Update

**Machine-learning forecasting and data-science evaluation for real future horizons.**

Forecast Update is a Python-first toolkit for data scientists, machine-learning engineers, and analysts who need to train, validate, backtest, and run time-series forecasts. Its purpose is explicit: turn historical, timestamped data into reproducible future-horizon predictions with defensible evaluation, controlled data handling, and inspectable model artifacts.

![Forecast Update pipeline](docs/assets/forecast-update-pipeline.svg)

[Purpose](#purpose) · [Capabilities](#capabilities) · [Quick start](#quick-start) · [Future forecasting](#future-forecasting) · [Backtesting](#rolling-origin-backtesting) · [Large datasets](#large-datasets) · [Validation](#quality-and-validation)

## Project status

| Property | Value |
|---|---|
| Product | Forecast Update |
| Version | **0.3.2** |
| Release track | ML forecasting engineering candidate |
| Python distribution | \`forecast-update\` |
| Canonical import | \`forecast_update\` |
| Runtime | Python 3.14+ |
| Estimators | LightGBM and XGBoost |
| Core data stack | NumPy and pandas |
| Large-data query stack | Optional Polars, PyArrow, and DuckDB |
| Research and tuning | Optional Optuna |
| Visual reporting | Optional Plotly |
| License | MIT |

Version 0.3.2 is prepared on a development branch. The version is not yet published to PyPI or tagged as a GitHub Release.

## Purpose

Forecast Update is designed around four connected jobs:

1. **Prepare reliable time-indexed data.** Validate timestamp order, uniqueness, target values, feature availability, and input size before training.
2. **Train and compare machine-learning models.** Build calendar, lag, and rolling features; train LightGBM or XGBoost; compare the result with simple forecasting baselines.
3. **Evaluate the future, not the past.** Run rolling-origin backtests at the same forecast horizon used by a real deployment. Report error by fold and by horizon step.
4. **Create reproducible forecast artifacts.** Save models in their native LightGBM or XGBoost format, verify artifact checksums, reload the model, and serve forecasts through a protected API.

The project is not a weather service, a general-purpose AutoML black box, or a promise that a model will predict every dataset accurately. Predictive quality depends on the dataset, horizon, feature availability, structural stability, and evaluation design.

## Capabilities

### Future-horizon forecasting

- Recursive multi-step forecasts for daily, weekly, monthly, hourly, and other regular frequencies supported by pandas.
- Calendar encodings for weekday, annual position, and month.
- Historical target lags and rolling mean, standard deviation, minimum, and maximum.
- Optional numeric exogenous predictors.
- Strict future-feature input: every exogenous predictor used during training must be supplied for every future timestamp.
- Empirical symmetric prediction intervals calibrated on a separate final training window.
- Native model artifact saving and loading without Python pickle serialization.

### Model evaluation and data science

- LightGBM and XGBoost estimators.
- Expanding-window temporal validation with a configurable embargo.
- Rolling-origin backtesting across repeated forecast origins.
- Per-fold metrics and horizon-step error profiles.
- Last-value and seasonal-naive baselines.
- MAE, RMSE, MAPE, WAPE, sMAPE, and MASE in the benchmark engine.
- Residual diagnostics, feature drift, estimator-native feature importance, and reproducible run metadata in the benchmark engine.

### Large data workflows

- Bounded CSV reading with file, row, and column limits.
- Chunked CSV iteration that validates global chronological order across batches.
- Lazy Polars scans for CSV and Parquet with projection pushdown.
- Streaming collection for supported Polars operations.
- DuckDB and PyArrow as optional tools for analytical queries and Parquet workflows.

**Important scale boundary:** chunked ingestion and lazy scans reduce the amount of data materialized during reading and exploration. The LightGBM/XGBoost training path in 0.3.2 still constructs an in-memory pandas feature matrix. It is not an out-of-core distributed trainer.

## Architecture

\`\`\`mermaid
flowchart TD
    A[CSV or Parquet data] --> B[Schema and chronology checks]
    B --> C[Calendar, lag and rolling features]
    C --> D[Temporal fold planner]
    D --> E[LightGBM or XGBoost]
    E --> F[Rolling-origin backtest]
    F --> G[Baseline and horizon comparison]
    G --> H[Forecast quality report]
    E --> I[Native model artifact]
    I --> J[Future forecast API or CLI]
    K[Polars lazy scans and DuckDB queries] --> B
\`\`\`

Python owns data ingestion, feature construction, estimation, backtesting, artifact handling, and the inference API. Rust, C++23, and Julia remain independent reference implementations for selected numeric and temporal contracts, not alternate model-training stacks.

## Installation

Python 3.14 or newer is required by the current dependency contract.

\`\`\`bash
git clone https://github.com/ZYcerope/Forecast.git
cd Forecast
python -m pip install -e ".[dev]"
\`\`\`

Optional capability groups:

\`\`\`bash
python -m pip install -e ".[lakehouse]"
python -m pip install -e ".[research]"
python -m pip install -e ".[visuals]"
python -m pip install -e ".[full]"
\`\`\`

Exact dependency versions and hashes should be locked for controlled experiments and deployments. The ranges in project metadata define supported compatibility boundaries, not a reproducible environment lock.

## Quick start

Load a historical series, train a forecasting model, and generate a future horizon:

\`\`\`python
from forecast_update import fit_forecaster
from forecast_update.data import make_series

history = make_series(rows=2184, seed=42)
model = fit_forecaster(
    history,
    model="lightgbm",
    lags=(1, 7, 14, 28),
    rolling_windows=(7, 14, 28),
    calibration_size=56,
    interval_alpha=0.1,
    n_estimators=500,
    n_jobs=4,
)

forecast = model.forecast(horizon=30)
print(forecast.head())
model.save("artifacts/demand-model")
\`\`\`

The output contains the future timestamp, forecast step, point prediction, and empirical lower and upper bounds. An interval is omitted as \`null\` when no calibration window was configured.

## Future forecasting

The Python API is the main future-forecasting interface.

\`\`\`python
from forecast_update import fit_forecaster

model = fit_forecaster(
    history,
    model="xgboost",
    feature_columns=("planned_price", "promotion_plan"),
    frequency="D",
    calibration_size=56,
)

future_features = future_plan[["date", "planned_price", "promotion_plan"]]
forecast = model.forecast(
    horizon=30,
    future_features=future_features,
)
\`\`\`

Exogenous variables must be available at the forecast origin. Planned prices and approved promotion schedules may be known in advance. Actual future temperature, realized sales, or any field measured after the prediction time is not valid input unless it comes from a separate forecast or planning system. The API checks that future dates and feature columns match the requested horizon exactly.

Forecasting is recursive: each prediction becomes part of the history used for the next step. This allows arbitrary horizons within the configured limit, but error can accumulate as the horizon grows. Always inspect error by horizon step and compare the model with a seasonal-naive baseline.

### Native model artifacts

\`\`\`python
from forecast_update import ForecastingModel

restored = ForecastingModel.load("artifacts/demand-model")
future = restored.forecast(30)
\`\`\`

Artifacts store a native model file and a JSON manifest with model identity, feature schema, frequency, recent target history, interval calibration metadata, and a SHA-256 model digest. The loader verifies the digest before loading the model. A digest detects accidental or unauthorized file changes when the manifest is trusted; it is not a digital signature or a proof of who created the artifact. Only load artifacts from trusted sources.

## Rolling-origin backtesting

A single train/test split can conceal how performance changes across forecast origins. The backtest repeats the full forecast process from multiple historical origins and evaluates a consistent future horizon.

\`\`\`python
from forecast_update import backtest_forecaster

report = backtest_forecaster(
    history,
    model="lightgbm",
    horizon=30,
    n_splits=6,
    gap=7,
    min_train_size=540,
    seasonal_period=7,
    n_estimators=300,
    n_jobs=4,
)
\`\`\`

The report includes fold metrics, a model summary, last-value and seasonal-naive baseline summaries, and a horizon error profile. The horizon error profile is particularly important: a model that performs well one day ahead may be unreliable several weeks ahead.

## Command-line workflows

Train and forecast:

\`\`\`bash
forecast-update forecast \
  --input-csv data/history.csv \
  --date-column date \
  --target-column demand \
  --model lightgbm \
  --horizon 30 \
  --calibration-size 56 \
  --model-output artifacts/demand-model \
  --output reports/forecast.json
\`\`\`

Train with known future exogenous features:

\`\`\`bash
forecast-update forecast \
  --input-csv data/history.csv \
  --feature-columns planned_price,promotion_plan \
  --future-csv data/future-plan.csv \
  --horizon 30 \
  --model xgboost \
  --model-output artifacts/planned-demand-model
\`\`\`

Backtest the forecast workflow:

\`\`\`bash
forecast-update backtest \
  --input-csv data/history.csv \
  --model lightgbm \
  --horizon 30 \
  --n-splits 6 \
  --gap 7 \
  --output reports/backtest.json
\`\`\`

Reload a saved model and forecast:

\`\`\`bash
forecast-update predict \
  --model-artifact artifacts/demand-model \
  --horizon 30 \
  --output reports/forecast.json

forecast-update version
\`\`\`

## Large datasets

Chunk through bounded CSV data:

\`\`\`python
from forecast_update.data.loaders import iter_csv_frames

for batch in iter_csv_frames("data/history.csv", chunksize=250_000):
    process(batch)
\`\`\`

Create a lazy CSV or Parquet scan with Polars:

\`\`\`python
from forecast_update.data import collect_dataset, scan_dataset

query = scan_dataset(
    "data/partitioned/*.parquet",
    columns=["date", "region", "demand"],
)
result = collect_dataset(query, streaming=True)
\`\`\`

Lazy scans allow column selection and supported filters to be optimized before full materialization. DuckDB can query Parquet directly and push filters and projections into scans. Row-group sizing, file partitioning, and query shape still matter.

Large-data support is not synonymous with unlimited data size. Forecast feature engineering and model fitting remain bounded by available memory. For datasets that exceed memory, filter and aggregate with Polars or DuckDB before constructing the model matrix, or use a distributed training system outside the current package.

## Authenticated forecasting API

A FastAPI application can be created around a loaded model:

\`\`\`python
from forecast_update import ForecastingModel
from forecast_update.forecasting_api import create_forecasting_app

model = ForecastingModel.load("artifacts/demand-model")
app = create_forecasting_app(model, max_horizon=365)
\`\`\`

Set a high-entropy bearer token in the deployment environment using \`FORECAST_UPDATE_FORECAST_API_TOKEN\`. Protected metadata and forecast routes fail closed when authentication is not configured. Expose the service only behind HTTPS, a trusted gateway, request-size limits, rate limits, monitoring, and a deployment-specific security review.

The earlier \`/predict\` endpoint remains a clearly labelled mean-baseline demonstration. It is not the production future-forecasting path.

## Quality and validation

\`\`\`bash
python -m pip install -e ".[dev,security]"
python -m pip check
python -m compileall -q src tests examples scripts
python scripts/check_folder_docs.py
python scripts/check_version.py
ruff check .
pytest --cov --cov-report=term-missing --cov-fail-under=80
\`\`\`

The GitHub Actions matrix also validates Python, Rust, C++23, Julia, optional analytics dependencies, package construction, and security checks. A passing CI run is evidence for the exact commit, environment, and test matrix that completed; it is not proof of accuracy on every future dataset.

## Statistical limitations

- A prediction interval calibrated from a finite historical window is empirical, not a guaranteed coverage statement.
- Temporal dependence, seasonality changes, covariate drift, and structural breaks can invalidate calibration assumptions.
- Recursive forecasts can accumulate error across the requested horizon.
- Feature importance describes model reliance and is not a causal effect.
- Synthetic datasets verify software behaviour; they do not establish real-world model performance.
- Backtest results must be compared with simple baselines and monitored after deployment.

## Research and technical references

- [scikit-learn temporal cross-validation](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html)
- [sktime forecasting horizons and backtesting](https://www.sktime.org/en/stable/examples/01_forecasting.html)
- [Nixtla MLForecast lag transformations](https://nixtla.github.io/mlforecast/docs/how-to-guides/lag_transforms_guide.html)
- [Nixtla future exogenous features](https://nixtla.github.io/mlforecast/docs/how-to-guides/transforming_exog.html)
- [Polars lazy and streaming execution](https://docs.pola.rs/user-guide/lazy/execution/)
- [DuckDB Parquet scans](https://duckdb.org/docs/stable/data/parquet/overview)

## Known dependency security exception

The dependency review on 26 December 2026 found that the latest LightGBM package release listed on PyPI is 4.7.0. LightGBM versions through 4.7.0 are affected by CVE-2026-92786, an out-of-bounds write advisory involving crafted text model files during SHAP feature-contribution prediction. A patched upstream source change may exist, but a patched PyPI release was not available in the package index at this review.

Forecast Update's current LightGBM path uses ordinary prediction and estimator-native feature-importance metadata; it does not request SHAP feature-contribution predictions. The artifact loader still reads native LightGBM model files, so only load models produced by this trusted training workflow or obtained from a source whose provenance has been independently verified. Do not load arbitrary external LightGBM model files.

The CI and release dependency audit suppress only CVE-2026-92786 so all other findings remain visible. This is a temporary documented exception, not a statement that the dependency is vulnerability-free. A production release remains blocked until a patched published dependency is available and tested, or the LightGBM dependency and artifact path are replaced by a verified mitigation.

Sources: [PyPI LightGBM release history](https://pypi.org/project/lightgbm/), [CVE-2026-92786 advisory](https://advisories.gitlab.com/pypi/lightgbm/CVE-2026-92786/), [OSV record](https://osv.dev/vulnerability/GHSA-fhjh-xqqj-cjf5).

## License

MIT. See [LICENSE](LICENSE).
