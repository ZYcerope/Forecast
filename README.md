
<div align="center">
  <p>
    <img src="https://img.shields.io/badge/FORECAST%20UPDATE-v0.3.0.0-2563EB?style=for-the-badge&logo=python&logoColor=white" alt="Forecast Update logo and source version" />
  </p>

  <p><strong>Time-aware forecasting. Honest evaluation. Evidence you can inspect.</strong></p>
  <p>
    A Python-first toolkit for comparing forecasting models with chronological validation,
    calibrated empirical intervals, diagnostics, and reproducible reports.
  </p>
  <p>
    <a href="https://github.com/ZYcerope/Forecast/actions/workflows/quality.yml">
      <img src="https://img.shields.io/github/actions/workflow/status/ZYcerope/Forecast/quality.yml?branch=main&label=quality&logo=githubactions&logoColor=white" alt="Quality workflow" />
    </a>
    <a href="https://github.com/ZYcerope/Forecast/actions/workflows/security.yml">
      <img src="https://img.shields.io/github/actions/workflow/status/ZYcerope/Forecast/security.yml?branch=main&label=security&logo=githubactions&logoColor=white" alt="Security workflow" />
    </a>
    <img src="https://img.shields.io/badge/Python-3.14%2B-3776AB?logo=python&logoColor=white" alt="Python 3.14 or newer" />
    <a href="https://github.com/ZYcerope/Forecast/blob/main/LICENSE">
      <img src="https://img.shields.io/github/license/ZYcerope/Forecast?color=16A34A" alt="MIT license" />
    </a>
    <img src="https://img.shields.io/badge/status-alpha-F59E0B" alt="Alpha project status" />
  </p>
  <p>
    <a href="#quick-start">Quick start</a> ·
    <a href="#run-on-your-data">Use your data</a> ·
    <a href="#what-the-report-contains">Reports</a> ·
    <a href="#documentation">Documentation</a> ·
    <a href="https://github.com/ZYcerope/Forecast/issues">Issues</a>
  </p>
</div>

# Forecast Update

---

## Project at a glance

| Property | Value |
|---|---|
| Product | **Forecast Update** |
| Source version | **0.3.0.0** |
| Python distribution | `forecast-update` |
| Python import | `forecast_update` |
| CLI | `forecast-update` and `forecast-update-foundation` |
| Python requirement | 3.14+ |
| Native references | Rust 1.101.0 · C++23 · Julia 1.13.5 |
| License | MIT |
| Release state | Source version only; package is not yet published to PyPI or GitHub Releases |

## ✨ What is Forecast Update?

Forecast Update is an engineering toolkit for **time-series forecasting evaluation**, not a claim that one model wins on every dataset.

It gives model candidates the same input features, chronological folds, scoring rules, and final holdout policy. The default benchmark compares **LightGBM** and **XGBoost** with last-value and seasonal-naive baselines, then records the results in a machine-readable report.

| Capability | What it does |
|---|---|
| 📥 **Data contracts** | Validates timestamps, targets, numeric predictors, and bounded CSV input. |
| 🕒 **Temporal validation** | Uses expanding windows, explicit embargo gaps, and a sealed final holdout. |
| ⚖️ **Model comparison** | Compares LightGBM and XGBoost against simple forecasting baselines. |
| 📐 **Prediction intervals** | Calibrates empirical intervals from rolling-origin out-of-fold errors. |
| 🔎 **Diagnostics** | Reports residual behaviour, feature drift indicators, and model-native feature importance. |
| 📦 **Reproducible evidence** | Records dataset fingerprints, configuration digests, environment details, metrics, and timing. |

## 🧭 How the evaluation works

The diagram uses one consistent four-colour key on a white background: blue for training history, yellow for the embargo, green for development validation, and red for the sealed holdout.

<p align="center">
  <img src="docs/assets/validation.svg" alt="White-background temporal validation diagram with blue training history, yellow embargo, green validation windows, and a red locked holdout" width="100%" />
</p>

The default benchmark settings are:

| Setting | Default |
|---|---:|
| Development folds | 8 |
| Test window per fold | 90 rows |
| Embargo gap | 14 rows |
| Minimum training history | 540 rows |
| Final holdout | 180 rows |
| Selection metric | MAE |
| Nominal interval target | 90% |

Model selection and interval calibration use development-fold predictions. The final holdout is kept out of both steps and evaluated once after the champion is selected.

## 🚀 Quick start

**Requirements:** Python 3.14 or newer. The first PyPI package release has not been published, so install from the repository for now.

~~~bash
git clone https://github.com/ZYcerope/Forecast.git
cd Forecast

python -m pip install -e .
python examples/quickstart.py
forecast-update version
~~~

Run the built-in synthetic benchmark and save its JSON report:

~~~bash
forecast-update benchmark \
  --seed 20261225 \
  --n-estimators 700 \
  --n-jobs 4 \
  --output artifacts/benchmark.json
~~~

The synthetic dataset is for testing the workflow and software contracts. Its scores are **not** evidence of performance on external data.

## 📂 Run on your data

The CLI accepts a local CSV with a date column, a numeric target, and optional numeric predictor columns. Map your source column names explicitly:

<details>
<summary><strong>Show the CSV benchmark command</strong></summary>

~~~bash
forecast-update benchmark \
  --input-csv data/demand.csv \
  --date-column timestamp \
  --target-column demand \
  --feature-columns price,promotion,temperature \
  --n-splits 8 \
  --test-size 90 \
  --gap 14 \
  --min-train-size 540 \
  --holdout-size 180 \
  --selection-metric mae \
  --interval-alpha 0.1 \
  --output artifacts/demand-benchmark.json
~~~

**Input contract**

- Timestamps must be parseable, unique, and in chronological order.
- The target must be numeric and finite.
- Selected predictors must be numeric and finite. Encode or impute values before training; the benchmark does not fit an imputer on the complete dataset.
- Every predictor must be available at the forecast origin. A historical column is not automatically a valid future predictor.
- The chosen fold and holdout settings must fit the number of observations in the file.

</details>

## 📊 What the report contains

The benchmark writes **schema version 3 JSON**. It includes:

- Candidate and baseline metrics for each chronological fold.
- Champion selection, final holdout metrics, and fit/prediction timing.
- Actual values, point forecasts, and lower/upper holdout interval bounds.
- Empirical interval coverage, coverage gap, interval width, and Winkler score.
- Residual summaries, per-feature PSI drift scores, and feature importance when the estimator exposes it.
- Dataset SHA-256 fingerprint, configuration SHA-256 digest, and environment metadata.

<details>
<summary><strong>See the main metric definitions</strong></summary>

| Metric | Meaning |
|---|---|
| MAE | Mean absolute error, in target units. |
| RMSE | Root mean squared error; larger misses receive more weight. |
| MAPE | Mean absolute percentage error on eligible non-near-zero target rows. |
| WAPE | Total absolute error divided by total absolute actual values. |
| sMAPE | Symmetric percentage error with near-zero denominator rows excluded. |
| MASE | MAE divided by a seasonal-naive scale calculated from training history only. |
| Interval coverage | Fraction of holdout actuals inside the reported bounds. |
| Mean interval width | Average distance between the lower and upper bounds. |
| Winkler score | Interval score that penalises both wide intervals and misses. |

Percentage metrics are reported in percentage points. Undefined denominators remain null rather than being replaced with zero.

</details>

<details>
<summary><strong>Render the optional interactive HTML dashboard</strong></summary>

Install the Plotly extra and render an HTML view from a saved schema-v3 report:

~~~bash
python -m pip install -e ".[visuals]"
~~~

~~~python
import json

from forecast_update.visualization import save_benchmark_html

with open("artifacts/benchmark.json", encoding="utf-8") as report_file:
    report = json.load(report_file)

save_benchmark_html(report, "artifacts/benchmark.html")
~~~

The HTML dashboard visualises fold-level quality and timing, plus actuals, point forecasts, and the empirical holdout interval.

</details>

## 🧩 Technology

**Core Python stack**

<p>
  <img src="https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/NumPy-013243?style=flat-square&logo=numpy&logoColor=white" alt="NumPy" />
  <img src="https://img.shields.io/badge/pandas-150458?style=flat-square&logo=pandas&logoColor=white" alt="pandas" />
  <img src="https://img.shields.io/badge/scikit--learn-F7931E?style=flat-square&logo=scikitlearn&logoColor=white" alt="scikit-learn" />
  <img src="https://img.shields.io/badge/LightGBM-2E8B57?style=flat-square" alt="LightGBM" />
  <img src="https://img.shields.io/badge/XGBoost-EC6B23?style=flat-square" alt="XGBoost" />
  <img src="https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white" alt="FastAPI" />
</p>

**Optional integrations**

| Extra | Libraries | Purpose |
|---|---|---|
| `lakehouse` | Polars, PyArrow, DuckDB | DataFrame and columnar/Parquet workflows |
| `research` | Optuna | Hyperparameter search on development folds |
| `visuals` | Plotly | Interactive HTML diagnostics |
| `full` | All optional analytics integrations | Full research and analytics environment |

Install only what you need:

~~~bash
python -m pip install -e ".[lakehouse]"
python -m pip install -e ".[research]"
python -m pip install -e ".[visuals]"
# Or install all optional integrations
python -m pip install -e ".[full]"
~~~

**Native reference implementations**

| Language | Toolchain | Responsibility |
|---|---|---|
| Rust | 1.101.0 | Reference metric calculations and chronological fold boundaries |
| C++ | C++23 | Installable metric and split-geometry reference kernel |
| Julia | 1.13.5 | Independent numerical and temporal conformance checks |

Python remains the primary runtime for data processing, training, APIs, and reports. Native code checks selected contracts; it does not duplicate the model-training stack.

## 🛠 Development and quality

Install the developer and security tools:

~~~bash
python -m pip install -e ".[dev,security]"
python -m pip check
ruff check .
pytest --cov --cov-report=term-missing --cov-fail-under=80
~~~

The repository quality workflow also checks Python 3.14 and 3.15, Rust formatting/tests/Clippy, C++23 with sanitizers, Julia conformance, optional integrations, and wheel/source-distribution metadata.

## 🔐 API and security boundaries

<details>
<summary><strong>Local API demonstration</strong></summary>

The inference API exposes `/health` and `/metadata`, plus protected `/predict` and `/predict/batch` routes. The current implementation is an authenticated **mean-baseline demonstration**. It does not load a trained production model.

The separate Foundation API provides authenticated, read-only governance reports and audit queries. Neither API should be mistaken for a hosted forecasting service.

</details>

<details>
<summary><strong>Known dependency advisory</strong></summary>

The security workflow retains one explicit, exact-ID exception for the upstream LightGBM advisory `CVE-2026-92786`, documented in the dependency policy. This is a temporary exception, not a claim of zero known vulnerabilities. Re-check the advisory and dependency policy before using the project in a deployment.

See [Dependency policy](docs/DEPENDENCIES.md) and [Security policy](SECURITY.md).

</details>

## 📚 Documentation

| Resource | Description |
|---|---|
| [Architecture](docs/architecture.md) | Runtime boundaries and evaluation design |
| [Benchmark protocol](docs/BENCHMARK_PROTOCOL.md) | Split geometry, metrics, and holdout policy |
| [Native components](docs/NATIVE.md) | Rust, C++23, and Julia reference contracts |
| [Dependency policy](docs/DEPENDENCIES.md) | Core and optional packages, toolchains, and advisories |
| [Operational guides](docs/guides/README.md) | CI and release procedures |
| [Engineering handbook](docs/handbook/README.md) | Design principles and technical policies |
| [Examples](examples/README.md) | Runnable code samples |
| [Changelog](CHANGELOG.md) | Project history |
| [Security](SECURITY.md) | Vulnerability reporting and scope |
| [License](LICENSE) | MIT |

---

<div align="center">
  <p><strong>Forecast Update · 0.3.0.0</strong></p>
  <p>Made for careful forecasting, fair comparisons, and evidence that can be reviewed.</p>
  <p>
    <a href="https://github.com/ZYcerope/Forecast">Repository</a> ·
    <a href="https://github.com/ZYcerope/Forecast/issues">Issues</a> ·
    <a href="https://github.com/ZYcerope/Forecast/pulls">Pull requests</a>
  </p>
  <sub>Source version only · package is not yet published to PyPI or GitHub Releases</sub>
</div>
