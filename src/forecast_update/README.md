# Forecast Update Python package

This directory contains the canonical importable package. Python is the
authoritative runtime for ingestion, contracts, features, temporal validation,
model comparison, metrics, diagnostics, APIs, and governance reference logic.

| Module | Responsibility |
|---|---|
| api.py | Authenticated local inference demonstration |
| artifacts/ | Run manifests and integrity checks |
| config.py | Experiment and temporal-plan validation |
| data/ | Dataset contracts, CSV loaders, synthetic data and features |
| diagnostics/ | Residual and distribution-shift summaries |
| evaluation/ | Metric and chronological validation interfaces |
| experiments/ | Validated experiment profiles and configuration digests |
| explainability.py | Estimator-native tree feature-importance summaries |
| foundation/ | Local governance reference engine, CLI and read-only reports |
| metrics.py | Numerically guarded regression metrics |
| training.py | Shared LightGBM/XGBoost temporal evaluation |
| validation.py | Expanding-window and holdout geometry |
| visualization.py | Optional Plotly HTML reporting |
| warehouse.py | Optional columnar and Parquet adapters |
| tuning.py | Optional Optuna hyperparameter search |

Optional dependencies load only when their feature is requested. Importing the
package does not download models, connect to a service, initialise a database,
or scan the filesystem. Start from the repository root and run the relevant
unit and integration tests before changing any public API.
