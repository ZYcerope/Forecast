# Changelog

## 0.3.2 — 2026-12-26

**Scope: machine learning, data science, time-series forecasting, and large-data workflows.**

| Area | Upgrade | Engineering evidence |
|---|---|---|
| Future forecasting | Add recursive multi-step future forecasts over regular timestamp frequencies with calendar, lag, rolling, and optional known-future exogenous features | Forecasting unit and backend smoke tests |
| Forecast intervals | Calibrate empirical symmetric bounds on a separate final training window and expose calibration metadata and limitations | Calibration output and forecast contract tests |
| Rolling-origin evaluation | Add repeated forecast-origin backtesting with configurable horizon, embargo, minimum history, and horizon-step error profiles | Rolling-origin test suite |
| Baselines | Compare each backtest fold with last-value and seasonal-naive baselines | Fold-level baseline metrics |
| Native model artifacts | Save LightGBM text and XGBoost UBJ models with a JSON schema manifest and SHA-256 integrity verification; avoid pickle serialization | Save/load round-trip and tamper-rejection tests |
| Inference API | Add authenticated future-forecast API with horizon limits, strict request contracts, security headers, and sanitized errors | FastAPI security and response tests |
| CLI | Add forecast, predict, and backtest commands alongside benchmark and version | CLI contract tests |
| Large data | Add bounded chunked CSV iteration, future-feature CSV validation, and optional lazy Polars CSV/Parquet scans | Chunk-boundary and optional scan tests |
| Product focus | Clarify the product goal around ML forecasting, data-science evaluation, future horizons, reproducibility, and scale boundaries | README and operational documentation |
| Versioning | Align Python, Rust, C++23, Julia, citation, distribution validation, and release workflow metadata on 0.3.2 | Version-contract checks |
| Security disclosure | Document the temporary LightGBM CVE-2026-92786 exception, trusted-artifact requirement, and production-release blocker | Dependency audit exception remains scoped to one advisory |

### Model and data boundaries

The 0.3.2 forecasting estimator uses a recursive one-step model for multi-step predictions. Prediction errors can accumulate with horizon length. Calibration uses a separate single-origin recursive holdout window and reports empirical bounds without a formal coverage guarantee. Exogenous features are accepted only when corresponding future values are supplied and aligned to forecast timestamps.

Chunked CSV reading and Polars lazy scans improve input and analysis workflows. The LightGBM/XGBoost feature matrix remains in-memory; 0.3.2 is not a distributed or out-of-core trainer.

### Release state

This is an engineering release increment on a development branch. Package publication and a version tag remain separate release actions.

---

## 0.3.0.0 — 2026-12-25

**Status: engineering candidate.** This major feature increment remains separate from a published package or GitHub Release.

| Area | Change | Verification evidence |
|---|---|---|
| Prediction uncertainty | Calibrate symmetric intervals from champion-only expanding-window out-of-fold absolute errors; report order-statistic rank, calibration size, empirical coverage, width, and Winkler score | Dedicated numeric tests and temporal training contracts |
| Holdout integrity | Preserve the sealed holdout for one-time final evaluation; neither champion selection nor interval calibration reads holdout targets | Training contract assertions |
| Diagnostics | Add fold and holdout residual bias/dispersion/quantiles, per-feature PSI drift comparison, and estimator-native top-feature importance | Training and real-booster smoke tests |
| CSV workflow | Expose the bounded CSV loader and forecasting configuration through the CLI, including explicit date/target and feature selection | CLI ingestion contract tests |
| Hyperparameter search | Allow matching MAE or RMSE objectives and retain both fold metrics for review | Optional Optuna integration test |
| Visualization | Extend benchmark HTML with actuals, point forecasts, and the empirical holdout prediction band | Plotly integration test |
| Reproducibility | Record canonical run configuration and SHA-256 configuration digest in schema version 3 benchmark reports | Benchmark report contract tests |
| Release metadata | Align Python, CMake, Rust, Julia, citation metadata, and CI artifact verification on 0.3.0.0 | Version contract and distribution checks |

**Statistical limitation:** the interval calibration is empirical. Temporal dependence, non-stationarity, structural changes, and covariate shift can invalidate exchangeability assumptions; no distribution-free coverage guarantee is claimed.

**Release gate:** no package upload, version tag, or GitHub Release is created by this engineering branch.

---


## 0.2.2.2 — 2026-12-25

**Status: engineering candidate.** This version contract is prepared for the 25 December 2026 milestone. The GitHub Release and package publication remain separate, gated actions.

| Area | Change | Verification evidence |
|---|---|---|
| Project identity | Adopt Forecast Update as the canonical project title and forecast-update as the Python distribution name | Distribution metadata and namespace tests |
| Python API | Sanitize validation responses, avoid echoing submitted values, use the new bearer-token variable and retain migration fallbacks | Inference API regression and security tests |
| CSV intake | Correct the column-limit regression fixture and retain collision, path and symlink boundary checks | CSV loader security tests |
| Python namespace | Add forecast_update while retaining forecast_quality_engine and timber imports during 0.2.x | Public namespace tests |
| CLI | Add forecast-update benchmark and version commands, argument validation and atomic JSON report writes | CLI tests |
| Configurations | Add dated default project settings and deterministic LightGBM/XGBoost profiles with registry tests | Experiment profile tests |
| Metrics | Reject float64 arithmetic overflow instead of returning infinity or NaN | Numeric boundary and regression metric tests |
| Reproducibility | Include column names and dtypes in dataset fingerprints | Fingerprint contract tests |
| Native build | Keep C++23, add an installable CMake package and a downstream consumer test | CMake, CTest and find_package consumer |
| Native packaging | Add Rust crate metadata and a Julia ForecastUpdateAudit module wrapper | Cargo and Julia conformance tests |
| Quality gates | Add property-based temporal tests and verify wheel/sdist metadata | Python property tests and distribution validation |
| Security | Skip only the local editable project in pip-audit; continue auditing declared runtime requirements | pip-audit, Bandit, Gitleaks and cargo-audit |
| Release engineering | Add tag-triggered wheel/sdist validation, OIDC Trusted Publishing and GitHub Release automation | Dedicated release workflow |

**Protected compatibility:** the existing timber source modules, CLI aliases, governance workflow, and historical forecast_quality_engine import namespace remain available during the 0.2.x migration series.

**Release gate:** no package upload, release tag or GitHub Release is created by the engineering branch. The package name must be confirmed available and the PyPI Trusted Publisher configured before publishing.

---

# Changelog

## Unreleased engineering · 25 December 2026

| Area | Change | Verification evidence |
|---|---|---|
| Project identity | Introduce Forecast Quality Engine as the canonical distribution and Python import namespace | Public namespace compatibility tests |
| Python API | Apply the new project identity, keep the demo-model disclosure explicit, and support the dedicated API token name with temporary legacy fallback | Inference API security tests |
| Governance API | Standardise the new environment variable while temporarily accepting the previous token variable | Governance API authentication tests |
| Native build | Set C++23 as the supported baseline, keep the historical CMake target alias, and retain sanitizer-enabled tests | CMake and CTest sanitizer job |
| Rust | Pin stable Rust 1.101.0 and add rustfmt and Clippy gates before tests | rustfmt, Clippy, Cargo test jobs |
| CI | Add compile checks, make the coverage gate explicit, and preserve independent matrix results | GitHub Actions quality workflow |
| Documentation | Add migration policy, deployment security guidance, and an architecture visual | Documentation checks and linked SVG |
| Release policy | Record the 0.2.2.1 engineering baseline without creating a package release | No release tag or publication was created by that earlier baseline |

**Compatibility note:** the historic timber Python import path, CLI commands, C++ namespace, Julia audit module, and existing API token variables remain supported during the 0.2.x migration window. The root README.md is deliberately untouched. The GitHub repository slug remains unchanged because this workflow cannot edit repository settings.

---

# Changelog

## Previous engineering baseline · 24 December 2026

| Area | Change | Verification |
|---|---|---|
| Governance API | Bearer-token authentication for programme, proposal, and audit data; fail-closed when unset; token may be injected through `TIMBER_FOUNDATION_API_TOKEN` | Authentication and response-header tests |
| SQLite | Owner-only database file permissions on POSIX; symlink rejection; secure SQLite pragmas | Database security tests |
| Audit journal | Bounded-batch hash-chain verification | Audit verification regression tests |
| CSV ingestion | Byte, row, and column caps; duplicate-header checks; symlink/regular-file validation | CSV boundary tests |
| Native kernels | Numeric overflow checks and consistent MAPE/WAPE/SMAPE denominator handling | Rust and C++ reference tests |
| CI supply chain | Full action SHA pins, read-only workflow permissions, dependency and secret scanning | Security workflow |
| Native build | C++ AddressSanitizer and UndefinedBehaviorSanitizer | Sanitizer-enabled CTest job |

**Security scope note:** these changes strengthen repository-level controls. They do not provide hosted identity management, TLS termination, tenant isolation, rate limiting, encrypted backups, or a third-party penetration test.

All dates use ISO 8601 format. Version identifiers use four numeric components as requested for this project archive.

> Historical note: entries dated before the current repository's initial public implementation are reconstructed engineering milestones for the project timeline. They describe the intended sequence of development, not proof that an artefact was published to a package index or that a Git tag existed on every listed date. Public releases must be represented by their actual repository tags and distribution records.

## Engineering details from the preceding baseline

This section records engineering work that followed the 0.2.2.1 baseline. It is historical context; the 0.2.2.2 version candidate is recorded above.

| Area | Engineering change | Evidence |
|---|---|---|
| Feature matrix | Preserve numeric source variables and combine them with calendar features | Training contract tests |
| Metrics | Add WAPE, sMAPE, and training-reference MASE; define zero-denominator behaviour | Metric fixture tests |
| Temporal validation | Validate index types and fold-plan invariants strictly | Validation boundary tests |
| Model selection | Keep LightGBM and XGBoost on the same folds and selection score | Training pipeline tests |
| Baselines | Report last-value and seasonal-naive reference performance | Fold and holdout baseline records |
| Runtime | Separate fold fit time from prediction time | Benchmark timing summaries |
| Search | Add Optuna pruning and fold-level trial diagnostics | Optional research integration tests |
| Explainability | Handle common multi-output SHAP array layouts | Shape-specific attribution tests |
| Native parity | Align MAE, RMSE, MAPE, WAPE, and sMAPE semantics in Rust, C++, and Julia | Native conformance jobs |
| Audit archive | Read Parquet archives in bounded pages instead of silently stopping at 10,000 events | Paged export integration test |
| Visual evidence | Add interactive Plotly benchmark quality/timing view | HTML rendering test |
| Toolchain | Test Python 3.14.11 and 3.15.3, with a separate full optional stack | GitHub Actions matrix |

<details>
<summary><strong>Expand: data and feature contract</strong></summary>

- Numeric source fields enter the model matrix alongside timestamp-derived calendar fields.
- Target and timestamp columns are never passed to the estimator.
- Non-finite source features fail explicitly. The trainer does not fit imputers on all rows.
- Source-feature availability remains the dataset owner's responsibility. A feature observed after the prediction origin is not valid for that forecast horizon.
- Dataset reports include a dataframe fingerprint, date range, row count, feature names, and target name.
</details>

<details>
<summary><strong>Expand: metric and temporal evaluation</strong></summary>

- MAPE excludes near-zero targets and reports its eligible-row count.
- WAPE uses aggregate absolute error divided by aggregate absolute target magnitude.
- sMAPE excludes rows where both target and prediction are within the configured epsilon.
- MASE uses a scale calculated from the training prefix and a declared seasonal period.
- The final holdout remains sealed until the champion is selected on development folds.
- Last-value and seasonal-naive baselines are diagnostic references, not competing booster candidates.
</details>

<details>
<summary><strong>Expand: runtime and benchmark evidence</strong></summary>

- Fit and prediction measurements are stored separately per fold.
- Timing summaries include count, total, mean, median, p95, minimum, and maximum.
- Reports disclose software versions and platform metadata.
- Plotly output complements the JSON report; it does not replace the underlying evidence.
- Comparisons across different hosts are not presented as controlled speedups.
</details>

<details>
<summary><strong>Expand: compatibility and release policy</strong></summary>

- Python 3.14 remains the minimum supported minor line.
- CI checks the current 3.14 and 3.15 maintenance releases.
- Full optional dependencies remain a separate CI job.
- The preceding baseline used version 0.2.2.1; the 0.2.2.2 candidate is documented in the entry above.
- The root README is intentionally unchanged in this engineering cycle.
</details>

---

## Milestone index

| Version | Date | Engineering milestone |
|---|---|---|
| 0.1.1.0 | 2024-08-12 | Initial time-indexed regression concept and target/date contract |
| 0.1.1.1 | 2024-09-02 | CSV intake rules and duplicate-timestamp rejection |
| 0.1.1.2 | 2024-10-17 | Seeded synthetic series for deterministic checks |
| 0.1.2.0 | 2024-12-05 | Calendar feature construction and explicit target exclusion |
| 0.1.2.1 | 2025-01-18 | First chronological holdout design |
| 0.1.3.0 | 2025-03-12 | Expanding-window split builder and embargo parameter |
| 0.1.3.1 | 2025-04-29 | MAE, RMSE, and zero-safe MAPE semantics |
| 0.1.4.0 | 2025-06-21 | LightGBM baseline and shared training interface |
| 0.1.4.1 | 2025-07-12 | Shared fold summaries and model-comparison result records |
| 0.1.4.2 | 2025-08-03 | XGBoost baseline and fold-parity checks |
| 0.1.5.0 | 2025-10-11 | Named experiment profiles and fixed random seeds |
| 0.1.5.1 | 2025-12-02 | Read-only inference demonstration with request validation |
| 0.1.6.0 | 2026-01-20 | Feature-availability rules and point-in-time checks |
| 0.1.7.0 | 2026-03-09 | Residual summaries and distribution-shift diagnostics |
| 0.1.8.0 | 2026-04-25 | Optional Polars ingestion adapter |
| 0.1.9.0 | 2026-06-17 | Parquet archive and DuckDB analysis path |
| 0.1.10.0 | 2026-08-08 | Optuna tuning and SHAP attribution integrations |
| 0.1.11.0 | 2026-09-23 | Plotly HTML reporting and dashboard outputs |
| 0.1.12.0 | 2026-10-31 | Westminster governance workflow design and policy model |
| 0.2.0.0 | 2026-11-16 | Transactional programme and proposal service |
| 0.2.0.1 | 2026-11-21 | Risk-stage selection and due-diligence gates |
| 0.2.1.0 | 2026-12-01 | Budget amendments, reviewer separation, and commit ceilings |
| 0.2.1.1 | 2026-12-08 | Append-only decisions and SHA-256 audit chain |
| 0.2.2.0 | 2026-12-18 | Optional full analytics profile and structured foundation reporting |
| **0.2.2.1** | **2026-12-24** | Modular source tree, directory documentation, Julia parity checks, visual refresh, and README revision |

## Detailed milestone notes

<details>
<summary><strong>2024 · Project definition and data contracts</strong></summary>

### 0.1.1.0 — 2024-08-12
- Established the project concept around time-indexed tabular regression.
- Defined an initial observation grain with a timestamp and numeric target.
- Documented that the prediction target must remain outside the predictor matrix.

### 0.1.1.1 — 2024-09-02
- Added CSV intake assumptions.
- Rejected duplicate timestamps rather than aggregating them silently.
- Required a deterministic date ordering before feature construction.

### 0.1.1.2 — 2024-10-17
- Introduced a seeded synthetic generator.
- Added trend, seasonal components, and stochastic noise.
- Used the same seed to reproduce test fixtures.

### 0.1.2.0 — 2024-12-05
- Added calendar features for weekday, day-of-year, month, and ISO week.
- Explicitly removed the timestamp and target from the generated feature matrix.
</details>

<details>
<summary><strong>2025 · Validation and model baselines</strong></summary>

### 0.1.2.1 — 2025-01-18
- Added a chronological train/holdout boundary.
- Documented why random shuffling is inappropriate for the default forecasting task.

### 0.1.3.0 — 2025-03-12
- Added the expanding-window fold builder.
- Made the embargo gap configurable.
- Added rejection for configurations with insufficient training history.

### 0.1.3.1 — 2025-04-29
- Added MAE and RMSE.
- Defined MAPE to exclude zero and near-zero targets under an explicit epsilon.
- Added included-row counts to percentage-error reporting.

### 0.1.4.0 — 2025-06-21
- Added the first LightGBM training path.
- Recorded random state and estimator parameters in experiment configuration.
- Kept the model interface separate from synthetic data generation.

### 0.1.4.1 — 2025-07-12
- Added a shared fold-result record for comparable model summaries.
- Standardised the experiment identifier and metric fields used in reports.
- Kept model-specific parameters separate from common evaluation metadata.

### 0.1.4.2 — 2025-08-03
- Added the XGBoost baseline.
- Aligned model inputs and evaluation windows.
- Added checks that both candidates use identical fold boundaries.

### 0.1.5.0 — 2025-10-11
- Introduced named JSON experiment profiles.
- Added fixed seed fields and documented parameter ownership.
- Separated tuning objectives from final holdout evaluation.

### 0.1.5.1 — 2025-12-02
- Added the local FastAPI demonstration endpoint.
- Rejected extra request fields and non-finite feature values.
- Labelled the mean-based fallback as a demo rather than a loaded production model.
</details>

<details>
<summary><strong>2026 · Research operations and governance</strong></summary>

### 0.1.6.0 — 2026-01-20
- Added explicit feature-availability checks to the data and feature documentation.
- Defined lag and rolling windows as historical-only calculations.

### 0.1.7.0 — 2026-03-09
- Added residual bias and quantile summaries.
- Added a population-stability index helper for comparing reference and current windows.

### 0.1.8.0 — 2026-04-25
- Added an optional Polars CSV ingestion path.
- Kept Polars out of the core import path.

### 0.1.9.0 — 2026-06-17
- Added Parquet audit export with PyArrow.
- Added DuckDB queries for archived event summaries.

### 0.1.10.0 — 2026-08-08
- Added Optuna tuning on chronological development folds.
- Added SHAP summaries for tree estimators.
- Kept final holdout rows out of search objectives.

### 0.1.11.0 — 2026-09-23
- Added Plotly HTML charts for interactive report review.
- Kept SVG diagrams as editable source assets for repository documentation.

### 0.1.12.0 — 2026-10-31
- Defined the Westminster programme-governance data model.
- Documented reviewer roles, separation of duties, and financial-control boundaries.
- Marked the workflow as a software reference rather than legal trust formation.

### 0.2.0.0 — 2026-11-16
- Added transactional programme registration and proposal intake.
- Added policy-based review-stage calculation.

### 0.2.0.1 — 2026-11-21
- Added risk-specific approval requirements.
- Required due diligence before high-risk approval.
- Added conflict declarations and reviewer abstention.

### 0.2.1.0 — 2026-12-01
- Added budget amendment requests.
- Required separate finance and trustee decisions.
- Checked aggregate approved commitments before final approval.

### 0.2.1.1 — 2026-12-08
- Added append-only decision tables and SQLite triggers.
- Added canonical JSON audit events linked by SHA-256.
- Added audit-chain verification and read-only reporting endpoints.

### 0.2.2.0 — 2026-12-18
- Grouped optional analytics dependencies into explicit installation profiles.
- Added operational documentation for governance and archive workflows.
- Added tests for the full optional analytics stack.

### 0.2.2.1 — 2026-12-24
- Reorganised source modules into documented subpackages while retaining public import paths; canonical feature builders now live under data/features.
- Added validated CSV ingestion, lag/rolling features, residual and PSI diagnostics, experiment-profile hashing, and artifact manifests.
- Added Julia as an independent audit language for regression metrics and temporal-fold boundaries.
- Added a folder-documentation check to continuous integration.
- Rebuilt the README around navigable tables, diagrams, logo attribution, and concise research summaries.
</details>
