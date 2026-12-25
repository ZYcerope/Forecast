# Forecast Quality Engine

**A reproducible framework for time-aware tabular forecasting, temporal validation, model comparison, and model-quality evidence.**

Forecast Quality Engine provides a Python-first workflow for research and engineering teams that need evaluation they can inspect and reproduce. It combines strict dataset contracts, chronological model evaluation, LightGBM and XGBoost baselines, quality diagnostics, and portable evidence records. Small Rust, C++, and Julia reference implementations support selected metric and split-conformance checks.

> The root README.md is intentionally maintained as a separate project overview. This file is the distribution-facing package description.

![Forecast Quality Engine pipeline](https://raw.githubusercontent.com/ZYcerope/timber/main/docs/assets/quality-pipeline.svg)

## What it provides

- **Temporal validation:** expanding-window folds, chronological holdouts, and explicit embargo gaps.
- **Feature discipline:** numeric source features, calendar features, lag and rolling features, and point-in-time availability rules.
- **Model comparison:** LightGBM and XGBoost candidates evaluated on the same feature matrix and split plan.
- **Quality metrics:** MAE, RMSE, MAPE, WAPE, sMAPE, and training-reference MASE with explicit zero-denominator semantics.
- **Diagnostics:** residual analysis, drift indicators, and explainability integrations.
- **Reproducible records:** experiment configuration, dataset fingerprints, environment metadata, and artifact manifests.
- **Optional analytics:** Polars, PyArrow, DuckDB, Optuna, SHAP, and Plotly are installed only when their feature groups are needed.
- **Native conformance:** Rust and C++ kernels plus an independent Julia audit layer for selected numerical contracts.

## Installation

The distribution is named `forecast-quality-engine`. Python 3.14 or later is required.

```bash
python -m pip install forecast-quality-engine
```

For development and tests:

```bash
python -m pip install "forecast-quality-engine[dev]"
```

Optional feature groups:

```bash
python -m pip install "forecast-quality-engine[lakehouse]"
python -m pip install "forecast-quality-engine[research]"
python -m pip install "forecast-quality-engine[visuals]"
python -m pip install "forecast-quality-engine[full]"
```

The dependency ranges in project metadata are compatibility constraints, not a resolved lockfile. Reproducible deployment should resolve and preserve platform-specific versions and hashes.

## Basic usage

```python
from forecast_quality_engine.validation import expanding_window_folds

folds = expanding_window_folds(
    rows=2_184,
    n_splits=8,
    test_size=90,
    gap=14,
    min_train_size=540,
)

for fold in folds:
    print(fold.to_dict())
```

The canonical Python import namespace is `forecast_quality_engine`. The existing `timber` import namespace and CLI entry points remain available during the 0.2.x compatibility migration. Use one namespace consistently within a Python process; avoid mixing classes imported from both namespaces.

## Security and API usage

The local inference and governance reporting APIs require bearer credentials for protected data routes and fail closed when credentials are not configured.

- Inference API: `FORECAST_QUALITY_ENGINE_API_TOKEN`
- Governance API: `FORECAST_QUALITY_ENGINE_FOUNDATION_API_TOKEN`

Generate a unique high-entropy token for each environment and inject it through a secret manager. Do not commit real secrets. Put internet-facing deployments behind HTTPS, a trusted proxy or API gateway, network restrictions, rate limiting, body-size limits, and monitoring.

The inference endpoint is explicitly a demonstration using a mean baseline. It does not load a trained production model. The governance API is a read-only reporting surface, not a banking, payment, fiduciary, identity-management, or tenant-isolation service.

See [API deployment security](docs/security/API_DEPLOYMENT.md) and [the threat model](docs/security/THREAT_MODEL.md).

## Validation and evidence

The project uses chronological splits and an embargo gap to reduce leakage risk. Model candidates must share features, folds, and selection metrics. The final holdout is reserved for evaluation after model selection and is not used for tuning.

Synthetic fixtures support deterministic software checks; they are not evidence of real-world predictive performance. Benchmark reports should include data provenance, feature-availability assumptions, software versions, compute environment, and measurement protocol.

## Documentation

- [Architecture and quality pipeline](docs/architecture.md)
- [Project identity and migration policy](docs/identity-and-migration.md)
- [Benchmark protocol](docs/BENCHMARK_PROTOCOL.md)
- [Dependency and toolchain policy](docs/DEPENDENCIES.md)
- [Security engineering](docs/security/README.md)
- [Native conformance](docs/NATIVE.md)
- [Operational guides](docs/guides/README.md)
- [Engineering handbook](docs/handbook/README.md)
- [Research references](docs/REFERENCES.md)

## Native toolchains

- Python 3.14+ is the primary runtime.
- Rust 1.101.0 is pinned in `rust-toolchain.toml`.
- C++23 is the native reference baseline.
- Julia 1.13.5 is used for independent conformance tests.

C++26 features are not required while compiler and standard-library support remains partial. Native kernels are reference implementations and do not replace Python model training.

## Compatibility and release status

The package metadata version remains `0.2.2.1` in the current engineering branch. The branch does not publish a release or create a release tag. The repository owner should review the draft pull request and CI results before merging or publishing.

The GitHub repository slug remains `ZYcerope/timber` until separately renamed in repository settings. A descriptive project name is not legal trademark clearance; perform jurisdiction-specific trademark and package-name checks before commercial use.

## License

MIT. See [LICENSE](LICENSE).
