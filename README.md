<div align="center">

# timber

### Time-aware tabular regression research and benchmarking

[![CI](https://github.com/ZYcerope/timber/actions/workflows/quality.yml/badge.svg)](https://github.com/ZYcerope/timber/actions/workflows/quality.yml)
[![Python](https://img.shields.io/badge/python-3.14-3776AB.svg)](https://www.python.org/downloads/release/python-31411/)
[![Rust](https://img.shields.io/badge/rust-1.100.1-DEA584.svg)](https://blog.rust-lang.org/releases/latest/)
[![C++](https://img.shields.io/badge/C%2B%2B-20-00599C.svg)](https://isocpp.org/)
[![License](https://img.shields.io/badge/license-MIT-2E7D32.svg)](LICENSE)

**One data contract. Two boosting systems. Eight chronological folds. One untouched holdout.**

Repository owner: **ZYcerope** · Repository: [github.com/ZYcerope/timber](https://github.com/ZYcerope/timber)

</div>

---

## Table of contents

- [Overview](#overview)
- [Research principles](#research-principles)
- [Architecture](#architecture)
- [Validation protocol](#validation-protocol)
- [Metrics](#metrics)
- [Models](#models)
- [Native reference kernels](#native-reference-kernels)
- [Visual research artifacts](#visual-research-artifacts)
- [Quick start](#quick-start)
- [API](#api)
- [Testing and quality](#testing-and-quality)
- [Benchmark reporting](#benchmark-reporting)
- [Documentation handbook](#documentation-handbook)
- [Limitations](#limitations)
- [Roadmap](#roadmap)

## Overview

`timber` is a reproducible framework for comparing LightGBM and XGBoost on time-ordered tabular regression tasks. Python is the primary implementation language. Rust and C++ provide optional reference kernels for split-boundary generation and metric calculations; they do not duplicate the model-training stack.

The included data is synthetic. It is designed to exercise trend, weekly and annual seasonality, exogenous features, regime changes, and noise. Results are demonstrations of the software pipeline, not evidence of expected accuracy on a real market, business, or scientific dataset.

## Research principles

1. Chronology is a first-class constraint, not an afterthought.
2. Feature availability must be evaluated at prediction time.
3. Both models receive the same rows, columns, split indices, and metric code.
4. Hyperparameter selection uses development folds only.
5. Holdout performance is reported once after model selection is frozen.
6. MAPE always includes the number of non-zero rows used in its denominator.
7. A larger cross-validation design is not a promise of a larger score.
8. Synthetic benchmark results are never presented as real-world proof.
9. Every generated artifact should carry a run manifest.
10. Native kernels remain optional until parity and performance are demonstrated.

## Architecture

```mermaid
flowchart TB
  A[CSV / Data Source] --> B[Schema and Quality Gates]
  B --> C[Point-in-Time Feature Contract]
  C --> D[Temporal Split Manifest]
  D --> E[Development Folds]
  D --> H[Final Holdout: Locked]
  E --> F[LightGBM]
  E --> G[XGBoost]
  F --> I[Shared Metrics and Residuals]
  G --> I
  I --> J[Champion Selection]
  J --> K[One-Time Holdout Evaluation]
  K --> L[Reports, Artifacts, API]
  M[Rust / C++ Reference Kernels] -. parity checks .-> D
  M -. parity checks .-> I
```

The Python package owns data loading, feature generation, experiment orchestration, training, artifact serialization, and FastAPI inference. The native directories contain deliberately narrow reference implementations.

## Validation protocol

The default research configuration uses eight expanding-window folds. Each validation window contains 90 observations, each fold has a 14-observation embargo gap, and the minimum training history is 540 observations. A final chronological holdout contains 180 observations and is isolated from development by a separate 14-observation gap.

```mermaid
flowchart LR
  A[Early history] --> B[Fold 1]
  B --> C[Fold 2]
  C --> D[Fold 3]
  D --> E[... folds 4-8]
  E --> F[Embargo]
  F --> G[Locked holdout]
```

The exact fold boundaries are saved with the run. The split builder rejects unsorted timestamps and insufficient history. Overlapping validation windows are not used by default, because non-overlapping windows make pooled out-of-fold interpretation easier. For multi-entity panels, split by timestamp globally or explicitly define group-aware semantics; never silently mix entities across time.

### Why eight folds?

Four folds can provide a useful smoke test, but estimates can be highly sensitive to a small number of regimes. Eight windows provide more temporal observations and a better view of variation across the development period. This is still not a universal sample-size guarantee. Window width and fold count should reflect the forecasting horizon, seasonality, data volume, and compute budget.

### Embargo interpretation

The gap excludes observations immediately before the validation window from training. It is useful when labels overlap in time, feature construction uses trailing windows, or data availability is delayed. A gap is not a substitute for point-in-time feature generation.

## Metrics

- **MAE:** average absolute error in target units.
- **RMSE:** square-root mean squared error, with greater sensitivity to large misses.
- **MAPE:** mean absolute percentage error over rows where the absolute target exceeds epsilon.
- **MAPE rows:** denominator sample count, always reported with MAPE.
- **Median absolute error and residual quantiles:** diagnostic distribution summaries.

For zero or near-zero actual values, percentage error is undefined or unstable. Timber excludes such rows from the MAPE denominator and reports `mape_rows`; MAE and RMSE still use all rows. If every target is zero, MAPE is `null`, not a fabricated zero.

## Models

### LightGBM

LightGBM is a gradient-boosted decision-tree framework with histogram-based learning and leaf-wise growth. It can be efficient on larger tabular datasets, but leaf-wise growth needs appropriate constraints such as `num_leaves`, `min_data_in_leaf`, and regularization to control overfitting.

### XGBoost

XGBoost is a scalable gradient-boosted tree library with multiple tree methods, regularization controls, and a broad ecosystem. The project records the selected tree method and thread budget so comparisons remain interpretable.

### Fair comparison

Both models share identical train/validation row indices, numeric feature columns, target values, and scoring functions. Model-specific hyperparameters are not forced to have numerically identical values because the libraries expose different algorithms and parameter semantics.

## Native reference kernels

Rust 1.100.1 and C++20 implementations provide independently testable fold-boundary and metric primitives. Rust uses typed errors and parallel reductions. C++ uses standard containers and CMake. Neither native kernel trains LightGBM or XGBoost. This avoids pretending that adding languages automatically improves predictive quality.

## Visual research artifacts

All vector charts are committed as editable SVG source. PNG previews are also generated for environments that do not render SVG. The visual system uses a white background and a restrained primary palette: blue for LightGBM, red for XGBoost, green for validation/training state, and yellow for embargo or caution. Grid lines are light neutral gray and labels are high contrast.

![Model comparison](docs/assets/architecture.svg)

![Temporal validation](docs/assets/validation.svg)

![Holdout timeline](docs/assets/palette.svg)

## Quick start

```bash
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e '.[dev]'
python scripts/run_demo.py
pytest --cov=timber --cov-report=term-missing
```

Windows PowerShell:

```powershell
py -3.14 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev]"
python scripts/run_demo.py
pytest --cov=timber --cov-report=term-missing
```

## API

```bash
uvicorn timber.api:app --host 127.0.0.1 --port 8000
```

- `GET /health` returns process health.
- `GET /metadata` returns the active model manifest.
- `POST /predict` validates and scores one feature record.
- `POST /predict/batch` scores a bounded batch.

The demo API is not an authentication layer. Do not expose it publicly without TLS termination, authentication, request limits, observability, and a deployment-specific threat review.

## Testing and quality

The Python suite covers schema validation, feature engineering, metric edge cases, temporal split invariants, model serialization, and API request behavior. CI runs supported Python versions and independent native jobs. Native parity is a contract check, not a claim that the native implementations are already selected in production.

## Benchmark reporting

A benchmark report must include dataset fingerprint, source revision, package versions, machine metadata, seed, thread limits, fold manifest, per-fold metrics, pooled OOF metrics, final holdout metrics, timing distribution, and peak memory where measurable. The report should separate measured values from missing measurements. A missing measurement is not zero.

## Documentation handbook

The `docs/handbook/` directory contains detailed design notes covering research design, temporal splitting, metric policy, feature governance, model configuration, tuning, uncertainty, drift, explainability, API operations, artifact management, data quality, security, reproducibility, performance, visualization, deployment, failure modes, and glossary. These documents are engineering guidance and must be updated when behavior changes.

## Limitations

- Synthetic data is not an external benchmark.
- MAPE is unsuitable for many targets near zero; consider WAPE, sMAPE, MASE, or domain loss where appropriate.
- The current dataset is single-series; grouped panel validation requires explicit entity semantics.
- The API demo assumes a local trusted environment.
- Rust/C++ kernels are reference implementations, not drop-in replacements for Python training.
- Performance claims require pinned hardware and repeated measurements.

## Roadmap

1. Add panel-aware split strategies with entity-level leakage tests.
2. Add WAPE, sMAPE, MASE, pinball loss, and weighted business loss.
3. Add nested temporal hyperparameter search and an experiment budget ledger.
4. Add probabilistic forecasting and interval calibration reports.
5. Add model-card generation and data lineage manifests.
6. Add optional ONNX/Treelite inference only after export parity is demonstrated.
7. Add multi-platform native CI with sanitizers and Rust Miri.
8. Add real dataset adapters only when redistribution rights are clear.

## License

MIT. Third-party packages remain under their respective licenses.

## Engineering reference 01: Research design and benchmark governance

**Purpose.** This section gives maintainers a compact decision record for research design and benchmark governance. It links implementation, validation, and reporting rather than treating documentation as a substitute for tests.

### Required invariants

- The data contract is explicit and versioned.
- Time ordering is checked before any split or lag operation.
- Training-only statistics are fitted on training data, then applied forward.
- Validation and holdout data do not influence preprocessing fit state.
- Model artifacts include a checksum and a schema fingerprint.
- Any metric change updates unit tests and the benchmark protocol.

### Failure handling

A failed invariant must stop the affected stage with a descriptive error. Silent row dropping, automatic sorting without an audit record, or silently coercing invalid target values is not acceptable. Recovery should be explicit, logged, and reproducible.

### Evidence expected

A maintainer should be able to inspect the configuration, data manifest, split manifest, per-fold output, model manifest, and test output and reconstruct the experiment without relying on an undocumented interactive session.

### Review prompts

1. What could leak information from the future?
2. Which assumption changes between single-series and panel data?
3. What is the operational cost of a false positive or large residual?
4. Which measurement would disprove the current recommendation?
5. Is the conclusion still valid if one temporal fold is removed?


## Engineering reference 02: Temporal splitting, rolling origin, and embargo gaps

**Purpose.** This section gives maintainers a compact decision record for temporal splitting, rolling origin, and embargo gaps. It links implementation, validation, and reporting rather than treating documentation as a substitute for tests.

### Required invariants

- The data contract is explicit and versioned.
- Time ordering is checked before any split or lag operation.
- Training-only statistics are fitted on training data, then applied forward.
- Validation and holdout data do not influence preprocessing fit state.
- Model artifacts include a checksum and a schema fingerprint.
- Any metric change updates unit tests and the benchmark protocol.

### Failure handling

A failed invariant must stop the affected stage with a descriptive error. Silent row dropping, automatic sorting without an audit record, or silently coercing invalid target values is not acceptable. Recovery should be explicit, logged, and reproducible.

### Evidence expected

A maintainer should be able to inspect the configuration, data manifest, split manifest, per-fold output, model manifest, and test output and reconstruct the experiment without relying on an undocumented interactive session.

### Review prompts

1. What could leak information from the future?
2. Which assumption changes between single-series and panel data?
3. What is the operational cost of a false positive or large residual?
4. Which measurement would disprove the current recommendation?
5. Is the conclusion still valid if one temporal fold is removed?


## Engineering reference 03: Metric definitions, zero targets, and aggregation policy

**Purpose.** This section gives maintainers a compact decision record for metric definitions, zero targets, and aggregation policy. It links implementation, validation, and reporting rather than treating documentation as a substitute for tests.

### Required invariants

- The data contract is explicit and versioned.
- Time ordering is checked before any split or lag operation.
- Training-only statistics are fitted on training data, then applied forward.
- Validation and holdout data do not influence preprocessing fit state.
- Model artifacts include a checksum and a schema fingerprint.
- Any metric change updates unit tests and the benchmark protocol.

### Failure handling

A failed invariant must stop the affected stage with a descriptive error. Silent row dropping, automatic sorting without an audit record, or silently coercing invalid target values is not acceptable. Recovery should be explicit, logged, and reproducible.

### Evidence expected

A maintainer should be able to inspect the configuration, data manifest, split manifest, per-fold output, model manifest, and test output and reconstruct the experiment without relying on an undocumented interactive session.

### Review prompts

1. What could leak information from the future?
2. Which assumption changes between single-series and panel data?
3. What is the operational cost of a false positive or large residual?
4. Which measurement would disprove the current recommendation?
5. Is the conclusion still valid if one temporal fold is removed?


## Engineering reference 04: Feature contracts, leakage controls, and point-in-time correctness

**Purpose.** This section gives maintainers a compact decision record for feature contracts, leakage controls, and point-in-time correctness. It links implementation, validation, and reporting rather than treating documentation as a substitute for tests.

### Required invariants

- The data contract is explicit and versioned.
- Time ordering is checked before any split or lag operation.
- Training-only statistics are fitted on training data, then applied forward.
- Validation and holdout data do not influence preprocessing fit state.
- Model artifacts include a checksum and a schema fingerprint.
- Any metric change updates unit tests and the benchmark protocol.

### Failure handling

A failed invariant must stop the affected stage with a descriptive error. Silent row dropping, automatic sorting without an audit record, or silently coercing invalid target values is not acceptable. Recovery should be explicit, logged, and reproducible.

### Evidence expected

A maintainer should be able to inspect the configuration, data manifest, split manifest, per-fold output, model manifest, and test output and reconstruct the experiment without relying on an undocumented interactive session.

### Review prompts

1. What could leak information from the future?
2. Which assumption changes between single-series and panel data?
3. What is the operational cost of a false positive or large residual?
4. Which measurement would disprove the current recommendation?
5. Is the conclusion still valid if one temporal fold is removed?


## Engineering reference 05: LightGBM training, histogram growth, and reproducibility

**Purpose.** This section gives maintainers a compact decision record for lightgbm training, histogram growth, and reproducibility. It links implementation, validation, and reporting rather than treating documentation as a substitute for tests.

### Required invariants

- The data contract is explicit and versioned.
- Time ordering is checked before any split or lag operation.
- Training-only statistics are fitted on training data, then applied forward.
- Validation and holdout data do not influence preprocessing fit state.
- Model artifacts include a checksum and a schema fingerprint.
- Any metric change updates unit tests and the benchmark protocol.

### Failure handling

A failed invariant must stop the affected stage with a descriptive error. Silent row dropping, automatic sorting without an audit record, or silently coercing invalid target values is not acceptable. Recovery should be explicit, logged, and reproducible.

### Evidence expected

A maintainer should be able to inspect the configuration, data manifest, split manifest, per-fold output, model manifest, and test output and reconstruct the experiment without relying on an undocumented interactive session.

### Review prompts

1. What could leak information from the future?
2. Which assumption changes between single-series and panel data?
3. What is the operational cost of a false positive or large residual?
4. Which measurement would disprove the current recommendation?
5. Is the conclusion still valid if one temporal fold is removed?


## Engineering reference 06: XGBoost training, objectives, and tree-method controls

**Purpose.** This section gives maintainers a compact decision record for xgboost training, objectives, and tree-method controls. It links implementation, validation, and reporting rather than treating documentation as a substitute for tests.

### Required invariants

- The data contract is explicit and versioned.
- Time ordering is checked before any split or lag operation.
- Training-only statistics are fitted on training data, then applied forward.
- Validation and holdout data do not influence preprocessing fit state.
- Model artifacts include a checksum and a schema fingerprint.
- Any metric change updates unit tests and the benchmark protocol.

### Failure handling

A failed invariant must stop the affected stage with a descriptive error. Silent row dropping, automatic sorting without an audit record, or silently coercing invalid target values is not acceptable. Recovery should be explicit, logged, and reproducible.

### Evidence expected

A maintainer should be able to inspect the configuration, data manifest, split manifest, per-fold output, model manifest, and test output and reconstruct the experiment without relying on an undocumented interactive session.

### Review prompts

1. What could leak information from the future?
2. Which assumption changes between single-series and panel data?
3. What is the operational cost of a false positive or large residual?
4. Which measurement would disprove the current recommendation?
5. Is the conclusion still valid if one temporal fold is removed?


## Engineering reference 07: Nested tuning, search budgets, and selection bias

**Purpose.** This section gives maintainers a compact decision record for nested tuning, search budgets, and selection bias. It links implementation, validation, and reporting rather than treating documentation as a substitute for tests.

### Required invariants

- The data contract is explicit and versioned.
- Time ordering is checked before any split or lag operation.
- Training-only statistics are fitted on training data, then applied forward.
- Validation and holdout data do not influence preprocessing fit state.
- Model artifacts include a checksum and a schema fingerprint.
- Any metric change updates unit tests and the benchmark protocol.

### Failure handling

A failed invariant must stop the affected stage with a descriptive error. Silent row dropping, automatic sorting without an audit record, or silently coercing invalid target values is not acceptable. Recovery should be explicit, logged, and reproducible.

### Evidence expected

A maintainer should be able to inspect the configuration, data manifest, split manifest, per-fold output, model manifest, and test output and reconstruct the experiment without relying on an undocumented interactive session.

### Review prompts

1. What could leak information from the future?
2. Which assumption changes between single-series and panel data?
3. What is the operational cost of a false positive or large residual?
4. Which measurement would disprove the current recommendation?
5. Is the conclusion still valid if one temporal fold is removed?


## Engineering reference 08: Residual analysis, intervals, and calibration limits

**Purpose.** This section gives maintainers a compact decision record for residual analysis, intervals, and calibration limits. It links implementation, validation, and reporting rather than treating documentation as a substitute for tests.

### Required invariants

- The data contract is explicit and versioned.
- Time ordering is checked before any split or lag operation.
- Training-only statistics are fitted on training data, then applied forward.
- Validation and holdout data do not influence preprocessing fit state.
- Model artifacts include a checksum and a schema fingerprint.
- Any metric change updates unit tests and the benchmark protocol.

### Failure handling

A failed invariant must stop the affected stage with a descriptive error. Silent row dropping, automatic sorting without an audit record, or silently coercing invalid target values is not acceptable. Recovery should be explicit, logged, and reproducible.

### Evidence expected

A maintainer should be able to inspect the configuration, data manifest, split manifest, per-fold output, model manifest, and test output and reconstruct the experiment without relying on an undocumented interactive session.

### Review prompts

1. What could leak information from the future?
2. Which assumption changes between single-series and panel data?
3. What is the operational cost of a false positive or large residual?
4. Which measurement would disprove the current recommendation?
5. Is the conclusion still valid if one temporal fold is removed?


## Engineering reference 09: Data drift, concept drift, and monitoring triggers

**Purpose.** This section gives maintainers a compact decision record for data drift, concept drift, and monitoring triggers. It links implementation, validation, and reporting rather than treating documentation as a substitute for tests.

### Required invariants

- The data contract is explicit and versioned.
- Time ordering is checked before any split or lag operation.
- Training-only statistics are fitted on training data, then applied forward.
- Validation and holdout data do not influence preprocessing fit state.
- Model artifacts include a checksum and a schema fingerprint.
- Any metric change updates unit tests and the benchmark protocol.

### Failure handling

A failed invariant must stop the affected stage with a descriptive error. Silent row dropping, automatic sorting without an audit record, or silently coercing invalid target values is not acceptable. Recovery should be explicit, logged, and reproducible.

### Evidence expected

A maintainer should be able to inspect the configuration, data manifest, split manifest, per-fold output, model manifest, and test output and reconstruct the experiment without relying on an undocumented interactive session.

### Review prompts

1. What could leak information from the future?
2. Which assumption changes between single-series and panel data?
3. What is the operational cost of a false positive or large residual?
4. Which measurement would disprove the current recommendation?
5. Is the conclusion still valid if one temporal fold is removed?


## Engineering reference 10: Feature importance, SHAP, and explanation caveats

**Purpose.** This section gives maintainers a compact decision record for feature importance, shap, and explanation caveats. It links implementation, validation, and reporting rather than treating documentation as a substitute for tests.

### Required invariants

- The data contract is explicit and versioned.
- Time ordering is checked before any split or lag operation.
- Training-only statistics are fitted on training data, then applied forward.
- Validation and holdout data do not influence preprocessing fit state.
- Model artifacts include a checksum and a schema fingerprint.
- Any metric change updates unit tests and the benchmark protocol.

### Failure handling

A failed invariant must stop the affected stage with a descriptive error. Silent row dropping, automatic sorting without an audit record, or silently coercing invalid target values is not acceptable. Recovery should be explicit, logged, and reproducible.

### Evidence expected

A maintainer should be able to inspect the configuration, data manifest, split manifest, per-fold output, model manifest, and test output and reconstruct the experiment without relying on an undocumented interactive session.

### Review prompts

1. What could leak information from the future?
2. Which assumption changes between single-series and panel data?
3. What is the operational cost of a false positive or large residual?
4. Which measurement would disprove the current recommendation?
5. Is the conclusion still valid if one temporal fold is removed?


## Engineering reference 11: API lifecycle, schema validation, and operational controls

**Purpose.** This section gives maintainers a compact decision record for api lifecycle, schema validation, and operational controls. It links implementation, validation, and reporting rather than treating documentation as a substitute for tests.

### Required invariants

- The data contract is explicit and versioned.
- Time ordering is checked before any split or lag operation.
- Training-only statistics are fitted on training data, then applied forward.
- Validation and holdout data do not influence preprocessing fit state.
- Model artifacts include a checksum and a schema fingerprint.
- Any metric change updates unit tests and the benchmark protocol.

### Failure handling

A failed invariant must stop the affected stage with a descriptive error. Silent row dropping, automatic sorting without an audit record, or silently coercing invalid target values is not acceptable. Recovery should be explicit, logged, and reproducible.

### Evidence expected

A maintainer should be able to inspect the configuration, data manifest, split manifest, per-fold output, model manifest, and test output and reconstruct the experiment without relying on an undocumented interactive session.

### Review prompts

1. What could leak information from the future?
2. Which assumption changes between single-series and panel data?
3. What is the operational cost of a false positive or large residual?
4. Which measurement would disprove the current recommendation?
5. Is the conclusion still valid if one temporal fold is removed?


## Engineering reference 12: Artifact manifests, checksums, and model promotion

**Purpose.** This section gives maintainers a compact decision record for artifact manifests, checksums, and model promotion. It links implementation, validation, and reporting rather than treating documentation as a substitute for tests.

### Required invariants

- The data contract is explicit and versioned.
- Time ordering is checked before any split or lag operation.
- Training-only statistics are fitted on training data, then applied forward.
- Validation and holdout data do not influence preprocessing fit state.
- Model artifacts include a checksum and a schema fingerprint.
- Any metric change updates unit tests and the benchmark protocol.

### Failure handling

A failed invariant must stop the affected stage with a descriptive error. Silent row dropping, automatic sorting without an audit record, or silently coercing invalid target values is not acceptable. Recovery should be explicit, logged, and reproducible.

### Evidence expected

A maintainer should be able to inspect the configuration, data manifest, split manifest, per-fold output, model manifest, and test output and reconstruct the experiment without relying on an undocumented interactive session.

### Review prompts

1. What could leak information from the future?
2. Which assumption changes between single-series and panel data?
3. What is the operational cost of a false positive or large residual?
4. Which measurement would disprove the current recommendation?
5. Is the conclusion still valid if one temporal fold is removed?


## Engineering reference 13: Data quality dimensions and validation gates

**Purpose.** This section gives maintainers a compact decision record for data quality dimensions and validation gates. It links implementation, validation, and reporting rather than treating documentation as a substitute for tests.

### Required invariants

- The data contract is explicit and versioned.
- Time ordering is checked before any split or lag operation.
- Training-only statistics are fitted on training data, then applied forward.
- Validation and holdout data do not influence preprocessing fit state.
- Model artifacts include a checksum and a schema fingerprint.
- Any metric change updates unit tests and the benchmark protocol.

### Failure handling

A failed invariant must stop the affected stage with a descriptive error. Silent row dropping, automatic sorting without an audit record, or silently coercing invalid target values is not acceptable. Recovery should be explicit, logged, and reproducible.

### Evidence expected

A maintainer should be able to inspect the configuration, data manifest, split manifest, per-fold output, model manifest, and test output and reconstruct the experiment without relying on an undocumented interactive session.

### Review prompts

1. What could leak information from the future?
2. Which assumption changes between single-series and panel data?
3. What is the operational cost of a false positive or large residual?
4. Which measurement would disprove the current recommendation?
5. Is the conclusion still valid if one temporal fold is removed?


## Engineering reference 14: Threat model, dependency hygiene, and API hardening

**Purpose.** This section gives maintainers a compact decision record for threat model, dependency hygiene, and api hardening. It links implementation, validation, and reporting rather than treating documentation as a substitute for tests.

### Required invariants

- The data contract is explicit and versioned.
- Time ordering is checked before any split or lag operation.
- Training-only statistics are fitted on training data, then applied forward.
- Validation and holdout data do not influence preprocessing fit state.
- Model artifacts include a checksum and a schema fingerprint.
- Any metric change updates unit tests and the benchmark protocol.

### Failure handling

A failed invariant must stop the affected stage with a descriptive error. Silent row dropping, automatic sorting without an audit record, or silently coercing invalid target values is not acceptable. Recovery should be explicit, logged, and reproducible.

### Evidence expected

A maintainer should be able to inspect the configuration, data manifest, split manifest, per-fold output, model manifest, and test output and reconstruct the experiment without relying on an undocumented interactive session.

### Review prompts

1. What could leak information from the future?
2. Which assumption changes between single-series and panel data?
3. What is the operational cost of a false positive or large residual?
4. Which measurement would disprove the current recommendation?
5. Is the conclusion still valid if one temporal fold is removed?


## Engineering reference 15: Seeds, deterministic settings, environment capture, and reruns

**Purpose.** This section gives maintainers a compact decision record for seeds, deterministic settings, environment capture, and reruns. It links implementation, validation, and reporting rather than treating documentation as a substitute for tests.

### Required invariants

- The data contract is explicit and versioned.
- Time ordering is checked before any split or lag operation.
- Training-only statistics are fitted on training data, then applied forward.
- Validation and holdout data do not influence preprocessing fit state.
- Model artifacts include a checksum and a schema fingerprint.
- Any metric change updates unit tests and the benchmark protocol.

### Failure handling

A failed invariant must stop the affected stage with a descriptive error. Silent row dropping, automatic sorting without an audit record, or silently coercing invalid target values is not acceptable. Recovery should be explicit, logged, and reproducible.

### Evidence expected

A maintainer should be able to inspect the configuration, data manifest, split manifest, per-fold output, model manifest, and test output and reconstruct the experiment without relying on an undocumented interactive session.

### Review prompts

1. What could leak information from the future?
2. Which assumption changes between single-series and panel data?
3. What is the operational cost of a false positive or large residual?
4. Which measurement would disprove the current recommendation?
5. Is the conclusion still valid if one temporal fold is removed?


## Engineering reference 16: CPU, memory, concurrency, and benchmark protocol

**Purpose.** This section gives maintainers a compact decision record for cpu, memory, concurrency, and benchmark protocol. It links implementation, validation, and reporting rather than treating documentation as a substitute for tests.

### Required invariants

- The data contract is explicit and versioned.
- Time ordering is checked before any split or lag operation.
- Training-only statistics are fitted on training data, then applied forward.
- Validation and holdout data do not influence preprocessing fit state.
- Model artifacts include a checksum and a schema fingerprint.
- Any metric change updates unit tests and the benchmark protocol.

### Failure handling

A failed invariant must stop the affected stage with a descriptive error. Silent row dropping, automatic sorting without an audit record, or silently coercing invalid target values is not acceptable. Recovery should be explicit, logged, and reproducible.

### Evidence expected

A maintainer should be able to inspect the configuration, data manifest, split manifest, per-fold output, model manifest, and test output and reconstruct the experiment without relying on an undocumented interactive session.

### Review prompts

1. What could leak information from the future?
2. Which assumption changes between single-series and panel data?
3. What is the operational cost of a false positive or large residual?
4. Which measurement would disprove the current recommendation?
5. Is the conclusion still valid if one temporal fold is removed?


## Engineering reference 17: Research-grade figures, chart grammar, and accessible palettes

**Purpose.** This section gives maintainers a compact decision record for research-grade figures, chart grammar, and accessible palettes. It links implementation, validation, and reporting rather than treating documentation as a substitute for tests.

### Required invariants

- The data contract is explicit and versioned.
- Time ordering is checked before any split or lag operation.
- Training-only statistics are fitted on training data, then applied forward.
- Validation and holdout data do not influence preprocessing fit state.
- Model artifacts include a checksum and a schema fingerprint.
- Any metric change updates unit tests and the benchmark protocol.

### Failure handling

A failed invariant must stop the affected stage with a descriptive error. Silent row dropping, automatic sorting without an audit record, or silently coercing invalid target values is not acceptable. Recovery should be explicit, logged, and reproducible.

### Evidence expected

A maintainer should be able to inspect the configuration, data manifest, split manifest, per-fold output, model manifest, and test output and reconstruct the experiment without relying on an undocumented interactive session.

### Review prompts

1. What could leak information from the future?
2. Which assumption changes between single-series and panel data?
3. What is the operational cost of a false positive or large residual?
4. Which measurement would disprove the current recommendation?
5. Is the conclusion still valid if one temporal fold is removed?


## Engineering reference 18: Container, process, health checks, and deployment readiness

**Purpose.** This section gives maintainers a compact decision record for container, process, health checks, and deployment readiness. It links implementation, validation, and reporting rather than treating documentation as a substitute for tests.

### Required invariants

- The data contract is explicit and versioned.
- Time ordering is checked before any split or lag operation.
- Training-only statistics are fitted on training data, then applied forward.
- Validation and holdout data do not influence preprocessing fit state.
- Model artifacts include a checksum and a schema fingerprint.
- Any metric change updates unit tests and the benchmark protocol.

### Failure handling

A failed invariant must stop the affected stage with a descriptive error. Silent row dropping, automatic sorting without an audit record, or silently coercing invalid target values is not acceptable. Recovery should be explicit, logged, and reproducible.

### Evidence expected

A maintainer should be able to inspect the configuration, data manifest, split manifest, per-fold output, model manifest, and test output and reconstruct the experiment without relying on an undocumented interactive session.

### Review prompts

1. What could leak information from the future?
2. Which assumption changes between single-series and panel data?
3. What is the operational cost of a false positive or large residual?
4. Which measurement would disprove the current recommendation?
5. Is the conclusion still valid if one temporal fold is removed?


## Engineering reference 19: Failure taxonomy, recovery behavior, and incident records

**Purpose.** This section gives maintainers a compact decision record for failure taxonomy, recovery behavior, and incident records. It links implementation, validation, and reporting rather than treating documentation as a substitute for tests.

### Required invariants

- The data contract is explicit and versioned.
- Time ordering is checked before any split or lag operation.
- Training-only statistics are fitted on training data, then applied forward.
- Validation and holdout data do not influence preprocessing fit state.
- Model artifacts include a checksum and a schema fingerprint.
- Any metric change updates unit tests and the benchmark protocol.

### Failure handling

A failed invariant must stop the affected stage with a descriptive error. Silent row dropping, automatic sorting without an audit record, or silently coercing invalid target values is not acceptable. Recovery should be explicit, logged, and reproducible.

### Evidence expected

A maintainer should be able to inspect the configuration, data manifest, split manifest, per-fold output, model manifest, and test output and reconstruct the experiment without relying on an undocumented interactive session.

### Review prompts

1. What could leak information from the future?
2. Which assumption changes between single-series and panel data?
3. What is the operational cost of a false positive or large residual?
4. Which measurement would disprove the current recommendation?
5. Is the conclusion still valid if one temporal fold is removed?


## Engineering reference 20: Glossary and naming conventions

**Purpose.** This section gives maintainers a compact decision record for glossary and naming conventions. It links implementation, validation, and reporting rather than treating documentation as a substitute for tests.

### Required invariants

- The data contract is explicit and versioned.
- Time ordering is checked before any split or lag operation.
- Training-only statistics are fitted on training data, then applied forward.
- Validation and holdout data do not influence preprocessing fit state.
- Model artifacts include a checksum and a schema fingerprint.
- Any metric change updates unit tests and the benchmark protocol.

### Failure handling

A failed invariant must stop the affected stage with a descriptive error. Silent row dropping, automatic sorting without an audit record, or silently coercing invalid target values is not acceptable. Recovery should be explicit, logged, and reproducible.

### Evidence expected

A maintainer should be able to inspect the configuration, data manifest, split manifest, per-fold output, model manifest, and test output and reconstruct the experiment without relying on an undocumented interactive session.

### Review prompts

1. What could leak information from the future?
2. Which assumption changes between single-series and panel data?
3. What is the operational cost of a false positive or large residual?
4. Which measurement would disprove the current recommendation?
5. Is the conclusion still valid if one temporal fold is removed?

## Maintainer reference 01: Experiment identity

A run is identified by source revision, immutable data digest, configuration digest, environment snapshot, seed, and a unique run identifier. Two runs with different split boundaries are different experiments even when their estimator parameters are identical. Store these identifiers in every report and prediction artifact.

### Practical verification

- Define the assumption in configuration or documentation.
- Add a deterministic test for the boundary condition.
- Record the command and environment used to run the test.
- Include the result in the run manifest or CI summary.
- Review the effect on both model families and the final inference contract.

### Interpretation note

This control is a guardrail, not a guarantee. A passing test demonstrates that the tested condition held for the tested inputs and software revision. It does not establish generalization to unseen data, different sampling frequencies, new entities, or future regimes.

## Maintainer reference 02: Dataset fingerprinting

Hash the exact bytes of the source dataset and separately hash the canonicalized feature matrix. The first hash proves which input file was used; the second helps detect changes caused by parsing, type coercion, feature ordering, or preprocessing. Neither hash establishes that the data is correct or licensed for redistribution.

### Practical verification

- Define the assumption in configuration or documentation.
- Add a deterministic test for the boundary condition.
- Record the command and environment used to run the test.
- Include the result in the run manifest or CI summary.
- Review the effect on both model families and the final inference contract.

### Interpretation note

This control is a guardrail, not a guarantee. A passing test demonstrates that the tested condition held for the tested inputs and software revision. It does not establish generalization to unseen data, different sampling frequencies, new entities, or future regimes.

## Maintainer reference 03: Prediction horizon

Define whether a timestamp refers to the beginning or end of a prediction interval. A daily target for date t can represent demand during t, demand during t+1, or a trailing interval. Ambiguous target alignment makes a temporal benchmark uninterpretable.

### Practical verification

- Define the assumption in configuration or documentation.
- Add a deterministic test for the boundary condition.
- Record the command and environment used to run the test.
- Include the result in the run manifest or CI summary.
- Review the effect on both model families and the final inference contract.

### Interpretation note

This control is a guardrail, not a guarantee. A passing test demonstrates that the tested condition held for the tested inputs and software revision. It does not establish generalization to unseen data, different sampling frequencies, new entities, or future regimes.

## Maintainer reference 04: Feature availability

For every dynamic feature, record the latest timestamp at which the value becomes observable. A feature may have a timestamp earlier than the target and still be unavailable at prediction time due to delayed reporting, late-arriving events, or backfilled corrections.

### Practical verification

- Define the assumption in configuration or documentation.
- Add a deterministic test for the boundary condition.
- Record the command and environment used to run the test.
- Include the result in the run manifest or CI summary.
- Review the effect on both model families and the final inference contract.

### Interpretation note

This control is a guardrail, not a guarantee. A passing test demonstrates that the tested condition held for the tested inputs and software revision. It does not establish generalization to unseen data, different sampling frequencies, new entities, or future regimes.

## Maintainer reference 05: Target construction

Document aggregation windows, timezone, missing-day behavior, returns, cancellations, and revisions. The target definition must be stable across train, validation, and holdout windows. If historical labels are revised, record the vintage used for each experiment.

### Practical verification

- Define the assumption in configuration or documentation.
- Add a deterministic test for the boundary condition.
- Record the command and environment used to run the test.
- Include the result in the run manifest or CI summary.
- Review the effect on both model families and the final inference contract.

### Interpretation note

This control is a guardrail, not a guarantee. A passing test demonstrates that the tested condition held for the tested inputs and software revision. It does not establish generalization to unseen data, different sampling frequencies, new entities, or future regimes.

## Maintainer reference 06: Seasonality

Inspect weekly, monthly, annual, and event-driven patterns before choosing validation windows. A fold width that is shorter than the dominant cycle can produce misleadingly optimistic or unstable estimates. Seasonal-naive baselines should be included where the data supports them.

### Practical verification

- Define the assumption in configuration or documentation.
- Add a deterministic test for the boundary condition.
- Record the command and environment used to run the test.
- Include the result in the run manifest or CI summary.
- Review the effect on both model families and the final inference contract.

### Interpretation note

This control is a guardrail, not a guarantee. A passing test demonstrates that the tested condition held for the tested inputs and software revision. It does not establish generalization to unseen data, different sampling frequencies, new entities, or future regimes.

## Maintainer reference 07: Panel data

For multiple stores, products, devices, or regions, specify whether generalization is temporal, cross-sectional, or both. A global temporal split can still leak entity-specific information if future observations from an entity are present in training through another joined table.

### Practical verification

- Define the assumption in configuration or documentation.
- Add a deterministic test for the boundary condition.
- Record the command and environment used to run the test.
- Include the result in the run manifest or CI summary.
- Review the effect on both model families and the final inference contract.

### Interpretation note

This control is a guardrail, not a guarantee. A passing test demonstrates that the tested condition held for the tested inputs and software revision. It does not establish generalization to unseen data, different sampling frequencies, new entities, or future regimes.

## Maintainer reference 08: Embargo selection

Choose a gap based on target overlap, label delay, feature lookback, and operational latency. A fourteen-row gap is only a default for the demonstration dataset. It must be translated into calendar time when observations are irregular.

### Practical verification

- Define the assumption in configuration or documentation.
- Add a deterministic test for the boundary condition.
- Record the command and environment used to run the test.
- Include the result in the run manifest or CI summary.
- Review the effect on both model families and the final inference contract.

### Interpretation note

This control is a guardrail, not a guarantee. A passing test demonstrates that the tested condition held for the tested inputs and software revision. It does not establish generalization to unseen data, different sampling frequencies, new entities, or future regimes.

## Maintainer reference 09: Window selection

The validation width should approximate the operational forecast horizon or a meaningful evaluation period. Longer windows smooth short-term variance but can hide regime-specific failure. Short windows reveal local behavior but increase metric variance.

### Practical verification

- Define the assumption in configuration or documentation.
- Add a deterministic test for the boundary condition.
- Record the command and environment used to run the test.
- Include the result in the run manifest or CI summary.
- Review the effect on both model families and the final inference contract.

### Interpretation note

This control is a guardrail, not a guarantee. A passing test demonstrates that the tested condition held for the tested inputs and software revision. It does not establish generalization to unseen data, different sampling frequencies, new entities, or future regimes.

## Maintainer reference 10: Metric aggregation

Report the mean and dispersion across folds, pooled out-of-fold metrics, and the final holdout separately. Mean fold MAE weights folds equally; pooled MAE weights observations equally. These values answer different questions and should not be conflated.

### Practical verification

- Define the assumption in configuration or documentation.
- Add a deterministic test for the boundary condition.
- Record the command and environment used to run the test.
- Include the result in the run manifest or CI summary.
- Review the effect on both model families and the final inference contract.

### Interpretation note

This control is a guardrail, not a guarantee. A passing test demonstrates that the tested condition held for the tested inputs and software revision. It does not establish generalization to unseen data, different sampling frequencies, new entities, or future regimes.

## Maintainer reference 11: MAPE limitations

MAPE can become arbitrarily large near zero and is asymmetric in practical interpretation. Excluding zero targets is not a complete remedy. Consider WAPE, sMAPE, MASE, pinball loss, or a domain-specific cost function when they better represent the decision.

### Practical verification

- Define the assumption in configuration or documentation.
- Add a deterministic test for the boundary condition.
- Record the command and environment used to run the test.
- Include the result in the run manifest or CI summary.
- Review the effect on both model families and the final inference contract.

### Interpretation note

This control is a guardrail, not a guarantee. A passing test demonstrates that the tested condition held for the tested inputs and software revision. It does not establish generalization to unseen data, different sampling frequencies, new entities, or future regimes.

## Maintainer reference 12: Baseline models

A gradient-boosted model should be compared with simple baselines such as last value, seasonal naive, rolling mean, and a regularized linear model. If a sophisticated estimator cannot beat a transparent baseline, investigate the features and target before increasing model complexity.

### Practical verification

- Define the assumption in configuration or documentation.
- Add a deterministic test for the boundary condition.
- Record the command and environment used to run the test.
- Include the result in the run manifest or CI summary.
- Review the effect on both model families and the final inference contract.

### Interpretation note

This control is a guardrail, not a guarantee. A passing test demonstrates that the tested condition held for the tested inputs and software revision. It does not establish generalization to unseen data, different sampling frequencies, new entities, or future regimes.

## Maintainer reference 13: Hyperparameter budget

Record the number of trials, search space, early-stopping policy, and compute budget. Repeatedly selecting on the same folds can overfit the validation process. Nested temporal validation or a separate tuning period is appropriate for higher-stakes model selection.

### Practical verification

- Define the assumption in configuration or documentation.
- Add a deterministic test for the boundary condition.
- Record the command and environment used to run the test.
- Include the result in the run manifest or CI summary.
- Review the effect on both model families and the final inference contract.

### Interpretation note

This control is a guardrail, not a guarantee. A passing test demonstrates that the tested condition held for the tested inputs and software revision. It does not establish generalization to unseen data, different sampling frequencies, new entities, or future regimes.

## Maintainer reference 14: Early stopping

For each fold, use only that fold’s validation segment for early stopping. Never pass the final holdout as an evaluation set during training. Record the selected iteration per fold and define how the final refit iteration is chosen.

### Practical verification

- Define the assumption in configuration or documentation.
- Add a deterministic test for the boundary condition.
- Record the command and environment used to run the test.
- Include the result in the run manifest or CI summary.
- Review the effect on both model families and the final inference contract.

### Interpretation note

This control is a guardrail, not a guarantee. A passing test demonstrates that the tested condition held for the tested inputs and software revision. It does not establish generalization to unseen data, different sampling frequencies, new entities, or future regimes.

## Maintainer reference 15: Randomness

Fix random seeds where supported, but do not assume all operations become deterministic. Parallel histogram construction, floating-point reductions, and hardware-specific kernels may produce small numerical differences. Report tolerances rather than demanding bitwise equality without evidence.

### Practical verification

- Define the assumption in configuration or documentation.
- Add a deterministic test for the boundary condition.
- Record the command and environment used to run the test.
- Include the result in the run manifest or CI summary.
- Review the effect on both model families and the final inference contract.

### Interpretation note

This control is a guardrail, not a guarantee. A passing test demonstrates that the tested condition held for the tested inputs and software revision. It does not establish generalization to unseen data, different sampling frequencies, new entities, or future regimes.

## Maintainer reference 16: Thread management

Avoid oversubscribing CPU cores by combining estimator-level threads, BLAS threads, joblib workers, and API workers without a budget. Record thread limits and benchmark both throughput and tail latency under the intended concurrency pattern.

### Practical verification

- Define the assumption in configuration or documentation.
- Add a deterministic test for the boundary condition.
- Record the command and environment used to run the test.
- Include the result in the run manifest or CI summary.
- Review the effect on both model families and the final inference contract.

### Interpretation note

This control is a guardrail, not a guarantee. A passing test demonstrates that the tested condition held for the tested inputs and software revision. It does not establish generalization to unseen data, different sampling frequencies, new entities, or future regimes.

## Maintainer reference 17: Memory management

Track dataset size, feature matrix dtype, model size, peak resident memory, and prediction batch size. A model that is accurate but cannot fit the deployment memory budget is not an operationally valid champion.

### Practical verification

- Define the assumption in configuration or documentation.
- Add a deterministic test for the boundary condition.
- Record the command and environment used to run the test.
- Include the result in the run manifest or CI summary.
- Review the effect on both model families and the final inference contract.

### Interpretation note

This control is a guardrail, not a guarantee. A passing test demonstrates that the tested condition held for the tested inputs and software revision. It does not establish generalization to unseen data, different sampling frequencies, new entities, or future regimes.

## Maintainer reference 18: Residual analysis

Plot residuals against time, prediction level, key features, and entity identifiers. Inspect autocorrelation, heteroscedasticity, tail quantiles, and regime-specific bias. A single average metric can hide systematic underprediction during peaks.

### Practical verification

- Define the assumption in configuration or documentation.
- Add a deterministic test for the boundary condition.
- Record the command and environment used to run the test.
- Include the result in the run manifest or CI summary.
- Review the effect on both model families and the final inference contract.

### Interpretation note

This control is a guardrail, not a guarantee. A passing test demonstrates that the tested condition held for the tested inputs and software revision. It does not establish generalization to unseen data, different sampling frequencies, new entities, or future regimes.

## Maintainer reference 19: Model explanation

Gain-based feature importance and permutation importance are not causal explanations. Correlated features can divide or distort importance. SHAP values describe model attribution under a background distribution and should be accompanied by scope and stability caveats.

### Practical verification

- Define the assumption in configuration or documentation.
- Add a deterministic test for the boundary condition.
- Record the command and environment used to run the test.
- Include the result in the run manifest or CI summary.
- Review the effect on both model families and the final inference contract.

### Interpretation note

This control is a guardrail, not a guarantee. A passing test demonstrates that the tested condition held for the tested inputs and software revision. It does not establish generalization to unseen data, different sampling frequencies, new entities, or future regimes.

## Maintainer reference 20: Drift monitoring

Monitor input schema changes, missingness, feature distributions, prediction distributions, and delayed outcome metrics. Distinguish covariate drift from concept drift. A distribution shift does not automatically mean model quality has degraded, and stable inputs do not guarantee stable target relationships.

### Practical verification

- Define the assumption in configuration or documentation.
- Add a deterministic test for the boundary condition.
- Record the command and environment used to run the test.
- Include the result in the run manifest or CI summary.
- Review the effect on both model families and the final inference contract.

### Interpretation note

This control is a guardrail, not a guarantee. A passing test demonstrates that the tested condition held for the tested inputs and software revision. It does not establish generalization to unseen data, different sampling frequencies, new entities, or future regimes.

## Maintainer reference 21: Alert design

An alert should have a named owner, threshold rationale, persistence window, severity, and response playbook. Avoid alerting on every small metric fluctuation. Compare monitored values with a reference window and account for seasonal cycles.

### Practical verification

- Define the assumption in configuration or documentation.
- Add a deterministic test for the boundary condition.
- Record the command and environment used to run the test.
- Include the result in the run manifest or CI summary.
- Review the effect on both model families and the final inference contract.

### Interpretation note

This control is a guardrail, not a guarantee. A passing test demonstrates that the tested condition held for the tested inputs and software revision. It does not establish generalization to unseen data, different sampling frequencies, new entities, or future regimes.

## Maintainer reference 22: Artifact integrity

Store model files with SHA-256 checksums, feature schema, library versions, training timestamp, source revision, and data digest. Load artifacts only from trusted locations. Do not deserialize arbitrary untrusted pickle files.

### Practical verification

- Define the assumption in configuration or documentation.
- Add a deterministic test for the boundary condition.
- Record the command and environment used to run the test.
- Include the result in the run manifest or CI summary.
- Review the effect on both model families and the final inference contract.

### Interpretation note

This control is a guardrail, not a guarantee. A passing test demonstrates that the tested condition held for the tested inputs and software revision. It does not establish generalization to unseen data, different sampling frequencies, new entities, or future regimes.

## Maintainer reference 23: API contracts

Validate feature names, types, finite values, and maximum batch size. Reject unknown or missing columns rather than guessing. Include a model version in responses and expose health separately from readiness.

### Practical verification

- Define the assumption in configuration or documentation.
- Add a deterministic test for the boundary condition.
- Record the command and environment used to run the test.
- Include the result in the run manifest or CI summary.
- Review the effect on both model families and the final inference contract.

### Interpretation note

This control is a guardrail, not a guarantee. A passing test demonstrates that the tested condition held for the tested inputs and software revision. It does not establish generalization to unseen data, different sampling frequencies, new entities, or future regimes.

## Maintainer reference 24: API security

The local demo is not a public production service. Production deployments require authentication, TLS, request limits, safe logging, dependency updates, secrets management, network restrictions, and an operational owner.

### Practical verification

- Define the assumption in configuration or documentation.
- Add a deterministic test for the boundary condition.
- Record the command and environment used to run the test.
- Include the result in the run manifest or CI summary.
- Review the effect on both model families and the final inference contract.

### Interpretation note

This control is a guardrail, not a guarantee. A passing test demonstrates that the tested condition held for the tested inputs and software revision. It does not establish generalization to unseen data, different sampling frequencies, new entities, or future regimes.

## Maintainer reference 25: Logging policy

Log run identifiers, request IDs, model versions, latency, and status. Avoid logging raw personal or commercially sensitive feature values unless the data governance policy explicitly permits it. Define retention and access controls.

### Practical verification

- Define the assumption in configuration or documentation.
- Add a deterministic test for the boundary condition.
- Record the command and environment used to run the test.
- Include the result in the run manifest or CI summary.
- Review the effect on both model families and the final inference contract.

### Interpretation note

This control is a guardrail, not a guarantee. A passing test demonstrates that the tested condition held for the tested inputs and software revision. It does not establish generalization to unseen data, different sampling frequencies, new entities, or future regimes.

## Maintainer reference 26: Deployment readiness

A deployable artifact needs a rollback path, readiness probe, startup validation, resource limits, version pinning, and a documented compatibility matrix. A passing local test suite does not prove a container will behave correctly in every cluster.

### Practical verification

- Define the assumption in configuration or documentation.
- Add a deterministic test for the boundary condition.
- Record the command and environment used to run the test.
- Include the result in the run manifest or CI summary.
- Review the effect on both model families and the final inference contract.

### Interpretation note

This control is a guardrail, not a guarantee. A passing test demonstrates that the tested condition held for the tested inputs and software revision. It does not establish generalization to unseen data, different sampling frequencies, new entities, or future regimes.

## Maintainer reference 27: Performance measurement

Measure cold start, warm inference latency, batch throughput, fit duration, peak memory, and artifact size. Use repeated runs, warm-up, stable hardware, fixed thread counts, and report median plus interquartile range.

### Practical verification

- Define the assumption in configuration or documentation.
- Add a deterministic test for the boundary condition.
- Record the command and environment used to run the test.
- Include the result in the run manifest or CI summary.
- Review the effect on both model families and the final inference contract.

### Interpretation note

This control is a guardrail, not a guarantee. A passing test demonstrates that the tested condition held for the tested inputs and software revision. It does not establish generalization to unseen data, different sampling frequencies, new entities, or future regimes.

## Maintainer reference 28: Statistical uncertainty

Fold scores are dependent because expanding training sets overlap. Do not treat fold metrics as independent identically distributed samples for naive confidence intervals. Use appropriate block bootstrap or repeated-origin methods when uncertainty estimates are needed.

### Practical verification

- Define the assumption in configuration or documentation.
- Add a deterministic test for the boundary condition.
- Record the command and environment used to run the test.
- Include the result in the run manifest or CI summary.
- Review the effect on both model families and the final inference contract.

### Interpretation note

This control is a guardrail, not a guarantee. A passing test demonstrates that the tested condition held for the tested inputs and software revision. It does not establish generalization to unseen data, different sampling frequencies, new entities, or future regimes.

## Maintainer reference 29: Benchmark validity

A benchmark is valid only relative to its data, task definition, split strategy, metrics, hardware, and software versions. A leaderboard number without those details is not a reproducible result.

### Practical verification

- Define the assumption in configuration or documentation.
- Add a deterministic test for the boundary condition.
- Record the command and environment used to run the test.
- Include the result in the run manifest or CI summary.
- Review the effect on both model families and the final inference contract.

### Interpretation note

This control is a guardrail, not a guarantee. A passing test demonstrates that the tested condition held for the tested inputs and software revision. It does not establish generalization to unseen data, different sampling frequencies, new entities, or future regimes.

## Maintainer reference 30: Change management

Any change to feature code, target construction, split policy, metric implementation, or dependency major version should trigger a new experiment identity and regression tests. Preserve historical artifacts so changes can be compared.

### Practical verification

- Define the assumption in configuration or documentation.
- Add a deterministic test for the boundary condition.
- Record the command and environment used to run the test.
- Include the result in the run manifest or CI summary.
- Review the effect on both model families and the final inference contract.

### Interpretation note

This control is a guardrail, not a guarantee. A passing test demonstrates that the tested condition held for the tested inputs and software revision. It does not establish generalization to unseen data, different sampling frequencies, new entities, or future regimes.

## Maintainer reference 31: Release discipline

A release candidate should pass Python tests, lint, type checks, native tests, packaging checks, documentation links, and artifact integrity checks. Publish only after the repository state and version tag are immutable.

### Practical verification

- Define the assumption in configuration or documentation.
- Add a deterministic test for the boundary condition.
- Record the command and environment used to run the test.
- Include the result in the run manifest or CI summary.
- Review the effect on both model families and the final inference contract.

### Interpretation note

This control is a guardrail, not a guarantee. A passing test demonstrates that the tested condition held for the tested inputs and software revision. It does not establish generalization to unseen data, different sampling frequencies, new entities, or future regimes.

## Maintainer reference 32: Research integrity

Do not claim superiority from a synthetic benchmark, a single holdout, or an unreported hyperparameter search. State uncertainty, disclose failed experiments, and separate measured evidence from hypotheses.

### Practical verification

- Define the assumption in configuration or documentation.
- Add a deterministic test for the boundary condition.
- Record the command and environment used to run the test.
- Include the result in the run manifest or CI summary.
- Review the effect on both model families and the final inference contract.

### Interpretation note

This control is a guardrail, not a guarantee. A passing test demonstrates that the tested condition held for the tested inputs and software revision. It does not establish generalization to unseen data, different sampling frequencies, new entities, or future regimes.

---

## Westminster Temporal Trust Foundation workspace

The repository includes a separate governance reference module under `timber.foundation`. It is designed as a control plane for programme administration, not as a claim that a legal trust or company has been incorporated. The software does not hold funds, provide fiduciary services, issue payments, or execute contracts.

![Westminster governance workflow](docs/assets/foundation-governance.svg)

### Governance lifecycle

A programme is registered with a reporting period, currency, budget ceiling, per-award limit, permitted categories, and active status. Applications progress through a risk-based approval path. The policy can require programme, finance, risk, and trustee decisions. Submitters cannot review their own applications; conflicted reviewers must abstain; a single reviewer cannot satisfy multiple approval stages.

Revision requests return to the original applicant without deleting the earlier decision record. Budget amendments are separate workflows and require independent finance-controller and trustee approval. Final application approval checks total approved commitments inside a SQLite write transaction.

The audit journal records state-changing events as canonical JSON with UTC timestamps, previous-event hashes, and SHA-256 digests. SQLite triggers prevent ordinary updates and deletes to event and decision records. This is **tamper-evident, not tamper-proof**: a privileged database administrator could still rewrite the underlying file and its controls. Production use requires signed exports, separately administered immutable storage, identity management, and recovery procedures.

### Architecture diagram

![Timber layered technology architecture](docs/assets/stack.svg)

### Installation profiles

The full analytics profile is substantial and deliberately optional. Core users do not need to download all data-engineering and research packages.

```bash
# Core modelling and governance workflow
python -m pip install -e ".[dev]"

# Full analytics, tuning, explainability and visualisation stack
python -m pip install -e ".[dev,full]"
```

The full extra adds Polars, PyArrow, DuckDB, Optuna, SHAP, and Plotly. These are connected to dedicated modules rather than imported at package startup:

| Module | Function |
|---|---|
| `timber.polars_bridge` | CSV ingestion and point-in-time quality checks with Polars |
| `timber.warehouse` | Parquet audit archive and DuckDB analytical queries |
| `timber.tuning` | Optuna search using expanding-window validation and an embargo gap |
| `timber.explainability` | SHAP tree-attribution summaries |
| `timber.visualization` | Interactive Plotly governance views |
| `timber.foundation.reporting` | Static Matplotlib budget and proposal reports |

### Westminster command line

```bash
timber-foundation --database ./workspace.sqlite3 init
timber-foundation --database ./workspace.sqlite3 register-program \
  --program-id community-2027 --name "Community Research" --period 2027 \
  --budget-limit 250000 --max-single-award 50000 --currency USD \
  --categories research,education,community
timber-foundation --database ./workspace.sqlite3 verify-audit
timber-foundation --database ./workspace.sqlite3 report --program-id community-2027
timber-foundation --database ./workspace.sqlite3 dashboard \
  --program-id community-2027 --output artifacts/westminster.png
```

The full service-layer walkthrough is in [examples/westminster_demo.py](examples/westminster_demo.py). The reporting API is read-only. It deliberately does not expose unauthenticated proposal-approval or budget-mutation endpoints.

### Technology marks and attribution

<div align="center">
<a href="https://www.python.org/"><img alt="Python" src="https://cdn.simpleicons.org/python/3776AB" height="38"></a>
<a href="https://github.com/lightgbm-org/LightGBM"><img alt="LightGBM" src="https://raw.githubusercontent.com/lightgbm-org/LightGBM/main/docs/logo/LightGBM_logo_black_text.svg" height="38"></a>
<a href="https://github.com/dmlc/xgboost"><img alt="XGBoost" src="https://xgboost.ai/images/logo/xgboost-logo-trimmed.png" height="38"></a>
<a href="https://www.sqlite.org/"><img alt="SQLite" src="https://cdn.simpleicons.org/sqlite/003B57" height="38"></a>
<a href="https://duckdb.org/">DuckDB</a>
<a href="https://arrow.apache.org/"><img alt="Apache Arrow" src="https://arrow.apache.org/img/arrow-logo_horizontal_black-txt_white-bg.svg" height="38"></a>
<a href="https://plotly.com/python/"><img alt="Plotly" src="https://cdn.simpleicons.org/plotly/3F4F75" height="38"></a> <a href="https://pola.rs/"><img alt="Polars" src="https://raw.githubusercontent.com/pola-rs/polars-static/master/logos/polars_logo_blue.svg" height="38"></a> <a href="https://optuna.org/"><img alt="Optuna" src="https://raw.githubusercontent.com/optuna/optuna/master/docs/image/optuna-logo.png" height="38"></a>
<a href="https://www.rust-lang.org/"><img alt="Rust" src="https://cdn.simpleicons.org/rust/000000" height="38"></a>
<a href="https://isocpp.org/"><img alt="C++" src="https://cdn.simpleicons.org/cplusplus/00599C" height="38"></a>
</div>

Third-party marks remain the property of their respective owners. Display does not imply endorsement. Simple Icons is a catalogue, not a blanket licence for every included mark; individual icon terms must be checked before redistribution. See [docs/ASSET_POLICY.md](docs/ASSET_POLICY.md). The project diagrams are original SVG source files, not stock images.

### Foundation documentation

- [Governance architecture and delegation model](docs/handbook/21_foundation_governance.md)
- [Audit, data integrity, and records policy](docs/handbook/22_audit_and_records.md)
- [Foundation operations guide](docs/guides/foundation_operations.md)
