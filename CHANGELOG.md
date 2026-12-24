# Changelog

## Unreleased · 24 December 2026

| Area | Change | Verification |
|---|---|---|
| Feature matrix | Preserve numeric source predictors while adding calendar cycles | Leakage and feature-retention tests |
| Metrics | Strict dimensional, finite-value, epsilon, and overflow checks | Python and native edge-case tests |
| Validation | Validate integer types, fold boundaries, and holdout capacity | Temporal contract tests |
| Experiment profiles | Reject duplicate keys and non-standard numeric constants; normalise legacy folds | Registry tests |
| Benchmark | Repeated development CV, pooled OOF metrics, timing median/IQR, baseline and one final holdout | Training and CLI tests |
| Audit archive | Paginated Parquet export with a stable schema and atomic replacement | Optional integration tests |
| Artefacts | Atomic SHA-256 manifests with path, duplicate, metadata, and tamper checks | Artifact integrity tests |
| Native parity | Rust, C++20, and Julia reject invalid inputs and overflow | Three native CI lanes |
| CI | Python 3.14/3.15, wheel build, current native toolchains, and full analytics | GitHub Actions |

<details>
<summary><strong>Source contracts and feature engineering</strong></summary>

- Numeric source predictors are retained by the canonical data feature builder; only date and target are excluded.
- Calendar encodings include weekday, day-of-year, month, quarter, weekend, and cyclic components.
- Generated calendar-name collisions are rejected instead of silently overwriting source fields.
- Metrics require one-dimensional, finite, equal-length vectors and reject invalid epsilon values.
- Metric arithmetic overflow is surfaced as an error instead of returning Infinity.
- Fold boundaries validate integer types, end-exclusive geometry, and minimum history.
</details>

<details>
<summary><strong>Training, benchmark and experiment registry</strong></summary>

- Benchmark reports include a dataset fingerprint, runtime metadata, package versions, feature names, estimator parameters, and validation geometry.
- A training-window mean baseline is reported beside both boosted-tree candidates.
- Repeated CV uses development folds only; the final holdout is fitted and evaluated once after champion selection.
- Repeated timing reports median and interquartile range instead of presenting one noisy runtime as a universal speed result.
- Experiment profiles reject duplicate JSON keys, NaN/Infinity constants, oversized files, unknown validation fields, and inconsistent fold aliases.
</details>

<details>
<summary><strong>Audit, artefact integrity, native code and CI</strong></summary>

- Audit event reads now support bounded pagination and an exact event count.
- Parquet exports use a fixed schema, JSON-encoded payloads, page-sized writes, and an atomic destination replacement.
- SHA-256 manifests reject duplicate inputs, path escapes, self-references, and non-finite metadata; verification detects same-size content tampering.
- Rust, C++, and Julia reference kernels check non-finite inputs, epsilon, arithmetic overflow, and fold capacity.
- CI covers Python 3.14 and 3.15, package builds, the full optional stack, Rust, C++20/CMake, and Julia.
</details>

All dates use ISO 8601 format. Version identifiers use four numeric components as requested for this project archive.

> Historical note: entries dated before the current repository's initial public implementation are reconstructed engineering milestones for the project timeline. They describe the intended sequence of development, not proof that an artefact was published to a package index or that a Git tag existed on every listed date. Public releases must be represented by their actual repository tags and distribution records.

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
