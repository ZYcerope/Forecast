# Forecast Update

**Time-aware forecasting, temporal evaluation, and model-quality evidence.**

Forecast Update is a Python-first engineering toolkit for reproducible tabular forecasting. It combines strict data contracts, chronological validation, model comparison, diagnostic metrics, experiment profiles, and inspectable evidence records. Rust, C++23, and Julia provide independent reference checks for selected numerical and temporal contracts.

![Forecast Update architecture and evaluation pipeline](docs/assets/forecast-update-pipeline.svg)

[Project at a glance](#project-at-a-glance) · [Capabilities](#capabilities) · [Architecture](#architecture) · [Installation](#installation) · [Quick start](#quick-start) · [Validation](#validation-and-quality-gates) · [Release](#release-and-package-publishing)

## Project at a glance

| Property | Project contract |
|---|---|
| Product | Forecast Update |
| GitHub repository | [ZYcerope/Forecast](https://github.com/ZYcerope/Forecast) |
| Python distribution | \`forecast-update\` |
| Canonical Python import | \`forecast_update\` |
| CLI | \`forecast-update\` |
| Governance CLI | \`forecast-update-foundation\` |
| Project version | **0.3.0.0** |
| Version date | **25 December 2026** |
| Release state | Engineering candidate; not yet published to PyPI or GitHub Releases |
| License | MIT |
| Primary runtime | Python 3.14+ |
| Python CI matrix | Python 3.14.11 and 3.15.3 |
| Native reference toolchains | Rust 1.101.0, C++23, Julia 1.13.5 |
| Estimators | LightGBM and XGBoost |
| Validation | Expanding-window folds, explicit embargo, sealed final holdout |
| Metrics | MAE, RMSE, MAPE, WAPE, sMAPE, and training-reference MASE |
| Optional research | Optuna |
| Optional analytics | Polars, PyArrow, DuckDB, and Plotly |
| Evidence | Dataset fingerprint, configuration digest, environment, fold plan, metrics, and timing |

The version is the source project's engineering version. It does not imply that a package upload, release tag, GitHub Release, or signed artifact already exists.

## Capabilities

### Data contracts and ingestion

Input checks reject malformed data early rather than letting failures emerge deep inside model fitting. They cover required timestamp and target columns, chronological uniqueness, finite values, bounded CSV ingestion, duplicate headers, and regular-file checks.

### Point-in-time feature construction

Feature builders provide calendar, lag, and rolling-window predictors. Each feature should document when its source value becomes available. A feature that is not known at the forecast origin is not valid merely because it exists in the historical dataframe.

### Chronological model evaluation

The default evaluation protocol uses expanding training windows and non-overlapping test windows. An explicit embargo separates training and validation periods. Model candidates share the same feature matrix, fold plan, metric implementation, and development-only selection rule. Rolling-origin out-of-fold predictions from development folds calibrate symmetric prediction intervals, which are scored once against the sealed holdout.

### Model comparison and baselines

LightGBM and XGBoost are evaluated against last-value and seasonal-naive baselines. Baselines are reported separately from learned estimators so added model complexity must demonstrate an actual improvement.

### Quality diagnostics

Reports include absolute and percentage error metrics, fold and holdout residual diagnostics, population-stability drift scores, calibrated prediction-interval coverage and width, and estimator-native feature-importance summaries. Feature importance is model metadata, not a causal explanation. Drift scores indicate distribution change, not model failure by themselves.

### Reproducible evidence

A run can record the source revision, environment, dataset schema and fingerprint, canonical experiment configuration and digest, fold boundaries, candidate parameters, seeds, metrics, elapsed time, and artifact integrity metadata. A digest identifies content; it is not a digital signature.

## Architecture

\`\`\`mermaid
flowchart TD
    A[Input data] --> B[Schema and time validation]
    B --> C[Point-in-time feature builders]
    C --> D[Chronological split planner]
    D --> E[Shared evaluation contract]
    E --> F[LightGBM candidate]
    E --> G[XGBoost candidate]
    E --> H[Naive baselines]
    F --> I[Metrics and diagnostics]
    G --> I
    H --> I
    I --> J[Experiment evidence]
    J --> K[Review and final holdout]
    L[Rust / C++ / Julia reference checks] --> I
\`\`\`

Python is authoritative for ingestion, features, estimators, reporting, APIs, and packaging. Native components implement narrow reference routines; they do not duplicate the model-training stack.

### Evaluation rules

| Concern | Rule |
|---|---|
| Timestamp | Parseable, unique, and chronological |
| Target | Numeric, finite, and never passed as a direct predictor |
| Feature availability | Known at the forecast origin for the requested horizon |
| Development folds | Expanding, chronological, non-overlapping test intervals |
| Embargo | Explicit gap between training and test windows |
| Tuning | Development folds only |
| Final holdout | Sealed during candidate selection and evaluated once |
| Candidate comparison | Same features, splits, and scoring contract |
| Evidence | Record parameters, environment, split geometry, and data fingerprint |

## Metrics

All metrics use aligned, finite actual and predicted vectors.

| Metric | Definition and policy |
|---|---|
| MAE | Mean absolute error |
| RMSE | Root mean squared error |
| MAPE | Mean absolute percentage error; near-zero actual values are excluded and the eligible-row count is reported |
| WAPE | Aggregate absolute error divided by the sum of absolute actual values |
| sMAPE | Symmetric percentage error; rows with a near-zero combined denominator are excluded |
| MASE | MAE divided by a seasonal-naive scale calculated from training history only |
| Prediction interval coverage | Empirical fraction of holdout observations inside calibrated bounds |
| Mean interval width | Average distance between calibrated upper and lower bounds |
| Winkler interval score | Proper interval score that penalizes wide ranges and missed observations |

Percentage metrics are expressed in percentage points. A zero or invalid denominator is represented as \`null\`, not fabricated as zero. Arithmetic overflow and non-finite intermediate results are rejected.

## Installation

The first package release has not yet been published. For development, clone the repository and install the local project:

\`\`\`bash
git clone https://github.com/ZYcerope/Forecast.git
cd Forecast
python -m pip install -e ".[dev]"
\`\`\`

Optional profiles:

\`\`\`bash
python -m pip install -e ".[lakehouse]"
python -m pip install -e ".[research]"
python -m pip install -e ".[visuals]"
python -m pip install -e ".[full]"
\`\`\`

Dependency ranges are compatibility constraints, not a lockfile. For controlled benchmarks and production deployments, preserve exact resolved versions, wheel hashes, platform, and compiler metadata.

After the first approved publication, the intended consumer command will be:

\`\`\`bash
python -m pip install forecast-update
\`\`\`

## Quick start

\`\`\`python
from forecast_update.validation import expanding_window_folds
from forecast_update.metrics import regression_metrics

folds = expanding_window_folds(
    2_184,
    n_splits=8,
    test_size=90,
    gap=14,
    min_train_size=540,
)
print(folds[0].to_dict())

scores = regression_metrics([10.0, 20.0], [12.0, 18.0])
print(scores["mae"], scores["rmse"])
\`\`\`

Run a reproducible model comparison:

\`\`\`bash
forecast-update benchmark --seed 20261225 --n-estimators 700 --n-jobs 4
forecast-update benchmark --output artifacts/benchmark.json

# Run against a real CSV with explicit date/target and numeric predictor columns
forecast-update benchmark --input-csv data/your-series.csv --date-column timestamp --target-column demand --feature-columns price,promotion,temperature --interval-alpha 0.1 --selection-metric mae --output artifacts/benchmark.json
forecast-update version
\`\`\`

The CLI uses the bounded CSV loader. Input data must have unique chronological timestamps and a finite numeric target. The default interval is an empirical 90% target, not a coverage guarantee. Schema 3 JSON reports include aligned holdout actuals, point forecasts, interval bounds, residual diagnostics, PSI drift scores, feature importance where supported, and a configuration digest.

The built-in inference endpoint is a transparent mean-baseline demonstration. It does not load a trained production model.

## Repository structure

| Path | Responsibility |
|---|---|
| \`src/forecast_update/\` | Canonical Python implementation |
| \`src/forecast_quality_engine/\` | Earlier import namespace retained as a migration shim |
| \`configs/\` | Versioned defaults and model experiment profiles |
| \`data/\` | Synthetic fixtures and feature catalogues |
| \`examples/\` | Runnable quick-start and research workflows |
| \`scripts/\` | Version checks, dependency audits, demos, and release validation |
| \`native/rust/\` | Rust temporal and numerical reference kernels |
| \`native/cpp/\` | Installable C++23 reference library and sanitizer tests |
| \`native/julia/\` | Independent Julia conformance package |
| \`docs/\` | Architecture, benchmark protocol, security, and operational guides |
| \`tests/\` | Unit, regression, property, integration, and structure tests |
| \`.github/workflows/\` | Quality, security, and release workflows |

## CLI, APIs, and security boundaries

The Python CLI exposes version and benchmark commands. The governance CLI manages the local governance reference workflow. Both commands validate arguments and emit JSON that rejects non-finite numeric values.

The local inference API and read-only governance reporting API require distinct bearer tokens for protected data routes. Tokens are read at request time and compared in constant time. Unconfigured services fail closed.

\`\`\`text
FORECAST_UPDATE_API_TOKEN=<unique high-entropy secret>
FORECAST_UPDATE_FOUNDATION_API_TOKEN=<different high-entropy secret>
\`\`\`

Do not commit real credentials. Before exposing a service beyond localhost, use HTTPS, a trusted gateway, network restrictions, request-size limits, rate limiting, monitoring, secret rotation, and a deployment-specific review. A bearer token is not an identity provider, role-based authorization system, or tenant-isolation boundary.

## Native reference implementations

| Language | Baseline | Scope | Quality gate |
|---|---|---|---|
| Rust | 1.101.0 stable | Checked temporal fold geometry and metric reference calculations | rustfmt, Clippy, tests, advisory scan |
| C++ | C++23 | Metric and split reference routines using non-owning `std::span` inputs | CMake, CTest, ASan, UBSan, installed consumer |
| Julia | 1.13.5 stable | Independent metric and temporal-boundary conformance | Julia package tests |

C++23 is used instead of experimental C++26 features so the native baseline remains practical across supported compilers and standard libraries.

## Validation and quality gates

\`\`\`bash
python -m pip install -e ".[dev,security]"
python -m pip check
python -m compileall -q src tests examples scripts
python scripts/check_folder_docs.py
python scripts/check_version.py
ruff check .
pytest --cov --cov-report=term-missing --cov-fail-under=80
\`\`\`

Rust:

\`\`\`bash
cargo fmt --all -- --check --manifest-path native/rust/Cargo.toml
cargo clippy --all-targets --all-features --manifest-path native/rust/Cargo.toml -- -D warnings
cargo test --all-targets --all-features --manifest-path native/rust/Cargo.toml
\`\`\`

C++:

\`\`\`bash
cmake -S native/cpp -B build/native -DCMAKE_BUILD_TYPE=Debug -DFUP_ENABLE_SANITIZERS=ON
cmake --build build/native --parallel
ctest --test-dir build/native --output-on-failure
cmake --install build/native --prefix build/install
\`\`\`

Julia:

\`\`\`bash
julia --project=native/julia -e 'using Pkg; Pkg.test()'
\`\`\`

A green workflow is evidence for the exact commit, runner, dependency resolution, and test matrix that completed. It is not proof of zero defects on every system or dataset.

## Dependency security and known upstream advisory

The dependency graph no longer includes Matplotlib or SHAP. Interactive diagnostics use Plotly; tree importance summaries use estimator-native metadata. This removes the Pillow dependency path that triggered the ImageMath advisory in the previous full installation.

LightGBM 4.7.0 remains the latest published stable LightGBM package found in this review. The upstream advisory CVE-2026-92786 has no patched PyPI release listed at review time. The affected route involves loading a crafted model and requesting native feature-contribution prediction. Forecast Update does not load untrusted serialized models, and the LightGBM summary path uses gain-importance metadata rather than native contribution prediction. CI suppresses only this one advisory ID and continues auditing every other declared dependency. This is a temporary, documented exception, not a claim that LightGBM is vulnerability-free. Remove the exception immediately after an upstream patched release is available and tested.

## Release and package publishing

The tag-driven release workflow verifies the project version, reruns quality and security gates, builds a wheel and source distribution, validates metadata, smoke-tests the installed wheel, publishes through PyPI Trusted Publishing with GitHub OIDC, and creates a matching GitHub Release.

The publishing job is isolated from the build job and receives write/OIDC permissions only after verification succeeds. Before publication, configure the PyPI Trusted Publisher for owner \`ZYcerope\`, repository \`Forecast\`, workflow \`release.yml\`, and GitHub environment \`pypi\`. Do not publish while an unreviewed security exception remains.

No release tag, package upload, or GitHub Release is claimed for version 0.3.0.0.2.

## Documentation

- [Architecture](docs/architecture.md)
- [Benchmark protocol](docs/BENCHMARK_PROTOCOL.md)
- [Dependency and toolchain policy](docs/DEPENDENCIES.md)
- [Identity and migration policy](docs/identity-and-migration.md)
- [Native reference contract](docs/NATIVE.md)
- [Security engineering](docs/security/README.md)
- [Operational guides](docs/guides/README.md)
- [Engineering handbook](docs/handbook/README.md)
- [Research references](docs/REFERENCES.md)
- [Changelog](CHANGELOG.md)
- [Citation metadata](CITATION.cff)

## License

MIT. See [LICENSE](LICENSE).
