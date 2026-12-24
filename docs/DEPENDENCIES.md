# Dependency policy and compatibility matrix

**Reviewed:** 24 December 2026  
**Policy:** current stable releases are preferred, while package ranges remain compatible within the supported major series. CI is the executable compatibility record; this document is not a lockfile.

## Runtime matrix

| Layer | Current reference version | Project policy | Evidence / role |
|---|---:|---|---|
| Python | 3.15.3 | Python >=3.14; CI tests 3.14 and 3.15 | Primary runtime, package, training, CLI, API |
| Julia | 1.13.5 | Native audit lane | Independent metric and temporal-boundary checks |
| Rust | 1.101.0 | Edition 2024; Rust 1.85 minimum | Deterministic reference kernel |
| C++ | C++20 | C++20 required | Low-level reference kernel |
| CMake | 4.5.2 | CMake >=3.24 in project files; CI validates 4.5.2 | Native build orchestration |

Python 3.15.3 and 3.14.11 were released on 8 December 2026. Julia 1.13.5 is the current stable release as of this review; Julia 1.10.14 is its LTS line. CI explicitly runs Julia 1.13.5 and Python 3.14/3.15. The Rust CI lane requests 1.101.0; the crate's minimum language level remains Rust 1.85 because the source does not require the newest compiler.

## Core Python dependencies

| Package | Minimum version | Project use |
|---|---:|---|
| NumPy | 2.5.5 | Numerical arrays, feature and metric calculations |
| pandas | 3.1.2 | Time-indexed tabular data |
| scikit-learn | 1.10.0 | Shared evaluation utilities and estimator interface |
| LightGBM | 4.7.0 | Histogram-based gradient-boosted trees |
| XGBoost | 3.5.0 | Gradient-boosted tree comparison |
| Matplotlib | 3.11.2 | Static research figures |
| FastAPI | 0.168.4 | Demo and read-only reporting APIs |
| Pydantic | 2.14.4 | Request and response validation |
| Uvicorn | 0.58.0 | ASGI development and service runtime |

## Optional analytics stack

| Profile | Package | Minimum version | Responsibility |
|---|---|---:|---|
| lakehouse | DuckDB | 2.0.1 | Analytical SQL over Parquet |
| lakehouse | PyArrow | 27.0.0 | Arrow interchange and Parquet |
| lakehouse | Polars | 2.2.0 | Optional columnar ingestion |
| research | Optuna | 5.1.0 | Search on development-only temporal folds |
| research | SHAP | 0.54.1 | Tree attribution summaries |
| visuals | Plotly | 7.3.0 | Browser-based interactive reports |

## Installation profiles

| Extra | Install | Use |
|---|---|---|
| Core | `pip install -e .` | Training, features, validation, core APIs |
| Development | `pip install -e ".[dev]"` | Tests, lint, coverage, wheel build |
| Lakehouse | `pip install -e ".[lakehouse]"` | Parquet, DuckDB, Polars |
| Research | `pip install -e ".[research]"` | Optuna, SHAP |
| Visuals | `pip install -e ".[visuals]"` | Plotly HTML output |
| Full | `pip install -e ".[dev,full]"` | All optional analytics modules |

## Resolution and release rules

1. Version ranges declare compatibility; they do not guarantee that wheels exist for every OS, CPU architecture, or Python patch release.
2. CI installs and verifies the declared dependency groups on the stated runners.
3. Before publishing a distribution, resolve a platform-specific lock or constraints file, retain package hashes, and test the built wheel in a clean environment.
4. Do not use pre-release or development wheels for a stable release unless a documented compatibility requirement forces it.
5. Keep optional native packages outside core imports so a basic Python user is not forced to install the lakehouse or research stack.
6. Update this document only when a version is checked against an upstream release page and a corresponding CI lane or packaging test.

## Upstream release references

- [Python 3.15.3 release](https://www.python.org/downloads/release/python-3153/)
- [Python 3.14.11 release announcement](https://blog.python.org/2026/12/python-3153-31411/)
- [Julia current stable downloads](https://julialang.org/downloads/)
- [LightGBM releases](https://github.com/lightgbm-org/LightGBM/releases)
- [XGBoost releases](https://github.com/dmlc/xgboost/releases)
- [scikit-learn releases](https://scikit-learn.org/stable/whats_new.html)
- [Apache Arrow releases](https://arrow.apache.org/release/)
- [Optuna releases](https://github.com/optuna/optuna/releases)
- [SHAP releases](https://github.com/shap/shap/releases)
- [Plotly releases](https://github.com/plotly/plotly.py/releases)
- [DuckDB LTS release information](https://duckdb.org/2026/11/20/announcing-duckdb-2-0-lts)
- [Rust release notes](https://blog.rust-lang.org/releases.html)
- [CMake releases](https://cmake.org/cmake/help/latest/release/index.html)
- [actions/checkout releases](https://github.com/actions/checkout/releases)
- [actions/setup-python releases](https://github.com/actions/setup-python/releases)
- [setup-julia releases](https://github.com/julia-actions/setup-julia/releases)
