# Forecast Update

**Forecasting should be evaluated in time order, with evidence you can inspect.**

Forecast Update is a Python-first toolkit for reproducible time-aware tabular forecasting. It brings dataset contracts, chronological validation, gradient-boosted model comparison, forecast diagnostics, and reviewable experiment records into one workflow. Rust, C++ and Julia provide independent reference checks for selected numerical and temporal contracts.

![Forecast Update architecture](docs/assets/forecast-update-pipeline.svg)

[Project at a glance](#project-at-a-glance) · [Architecture](#architecture) · [Install](#installation) · [Quick start](#quick-start) · [Quality gates](#quality-and-verification) · [Release](#release-and-package-publishing)

## Project at a glance

| Property | Current project contract |
|---|---|
| Project name | **Forecast Update** |
| Repository owner | ZYcerope |
| Intended GitHub repository slug | **Forecast** (owner action still required in repository settings) |
| Current connected repository URL | github.com/ZYcerope/timber |
| Python distribution | forecast-update |
| Canonical Python import | forecast_update |
| Compatibility imports | forecast_quality_engine and timber |
| Command-line entry point | forecast-update |
| Foundation command | forecast-update-foundation |
| Project version | **0.2.2.2** |
| Version date | **25 December 2026** |
| Current lifecycle state | Engineering candidate; not yet published to PyPI or GitHub Releases |
| License | MIT |
| Primary runtime | Python 3.14+ |
| Python CI matrix | 3.14.11 and 3.15.3 |
| Native reference toolchains | Rust 1.101.0, C++23, Julia 1.13.5 |
| Core estimators | LightGBM and XGBoost |
| Temporal policy | Expanding-window validation with an explicit embargo and sealed final holdout |
| Core evidence | Dataset fingerprint, configuration, fold records, metrics, timing and environment metadata |
| Optional research tools | Optuna, SHAP and Plotly |
| Optional columnar tools | Polars, PyArrow and DuckDB |
| API boundary | Authenticated local demonstration and read-only governance reporting |
| CI / security | Python matrix, Rust lint and tests, C++ sanitizers, Julia conformance, dependency and secret scanning |

The version shown here is the engineering version being prepared for 25 December 2026. It is not a claim that a package index upload, GitHub Release, or signed release artifact already exists.

## What the project is designed to do

Forecast Update supports a repeatable research path:

1. **Validate the input.** Check required columns, chronological ordering, unique timestamps, finite targets, and bounded CSV ingestion.
2. **Construct predictors.** Combine approved numeric source fields with calendar features and optional lag or rolling features.
3. **Plan evaluation in time order.** Generate expanding-window folds with a declared embargo. Random shuffling is not used for the default forecast evaluation.
4. **Compare model candidates fairly.** LightGBM and XGBoost share the same feature matrix, fold plan, scoring implementation, and development-only selection metric.
5. **Measure against simple baselines.** Last-value and seasonal-naive results are reported separately so a more complex model is not mistaken for progress merely because it ran.
6. **Inspect forecast quality.** Report absolute and percentage errors, residual summaries, distribution-shift indicators, and optional tree explanations.
7. **Preserve the evidence.** Store model parameters, software versions, dataset fingerprint, timing summaries, fold boundaries, and a machine-readable artifact manifest.
8. **Review the final holdout once.** Use the final holdout only after model selection is frozen.

### Core evaluation contract

| Contract | Rule |
|---|---|
| Observation grain | One row per observation timestamp for the default single-series workflow |
| Date column | Required, parseable, unique, and chronological |
| Target | Required, numeric, finite, and excluded from predictors |
| Source predictors | Numeric or explicitly encoded before training |
| Predictor availability | Must be known at the forecast origin for the requested horizon |
| Feature leakage | Timestamp and target are not passed directly to estimators |
| Development folds | Expanding windows, non-overlapping test windows |
| Embargo | Explicitly excluded between training and test partitions |
| Model selection | Development folds only |
| Final holdout | Sealed during tuning and candidate selection; evaluated after selection |
| Baselines | Diagnostic references, not booster candidates |
| Percentage metrics | Undefined denominators are returned as null, not fabricated zeros |
| Reproducibility | Seed, parameters, versions, platform, source frame fingerprint and split metadata are recorded |

### Metric semantics

| Metric | Interpretation | Boundary policy |
|---|---|---|
| MAE | Mean absolute error in target units | Requires a non-empty finite vector |
| RMSE | Square root of mean squared error | Requires finite arithmetic |
| MAPE | Mean absolute percentage error | Excludes target rows whose absolute value is at or below epsilon |
| WAPE | Aggregate absolute error divided by aggregate absolute target magnitude | Undefined when its aggregate denominator is at or below epsilon |
| sMAPE | Symmetric percentage error | Excludes rows where both absolute values are effectively zero |
| MASE | MAE divided by a seasonal-naive training scale | Scale is derived from the training prefix only |

Percentage values are reported in percentage points. The metric implementation returns eligible-row counts and denominators where they affect interpretation. MASE is intentionally calculated from training history only; validation or holdout targets must never be used to estimate its scale.

## Architecture

The source tree separates data contracts, features, validation, training, diagnostics, artifacts, command-line orchestration, and governance. Python remains the authoritative training runtime. Native implementations are narrow reference routines, not separate estimator stacks.

![Forecast Update quality pipeline](docs/assets/forecast-update-pipeline.svg)

| Layer | Responsibility | Main implementation |
|---|---|---|
| Data intake | Bounded CSV loading and input schema validation | src/timber/data/ |
| Feature engineering | Calendar, lag and rolling features | src/timber/data/features/ |
| Evaluation | Error metrics and temporal fold geometry | src/timber/metrics.py and src/timber/validation.py |
| Model fitting | Shared LightGBM / XGBoost evaluation | src/timber/training.py |
| Diagnostics | Residual and drift summaries | src/timber/diagnostics/ |
| Experiments | Validated experiment profiles and stable configuration digests | src/timber/experiments/ |
| Artifacts | SHA-256 manifest generation and verification | src/timber/artifacts/ |
| Optional analytics | Columnar analytics, tuning and explanation | warehouse.py, polars_bridge.py, tuning.py, explainability.py |
| API | Authenticated inference demonstration and read-only governance reports | src/timber/api.py and src/timber/foundation/ |
| Native conformance | Fold and metric reference implementations | native/rust/, native/cpp/, native/julia/ |
| Quality automation | Tests, lint, coverage, security and release workflows | .github/workflows/ |

## Installation

Python 3.14 or newer is required. The distribution is being prepared under the name forecast-update. Until its first PyPI release is published, install from a local checkout.

    git clone https://github.com/ZYcerope/timber.git
    cd timber
    python -m venv .venv
    source .venv/bin/activate
    python -m pip install --upgrade pip
    python -m pip install -e ".[dev]"

On Windows PowerShell, activate the environment with:

    .venv\Scripts\Activate.ps1

After the package has actually been published, the intended end-user installation will be:

    python -m pip install forecast-update

### Optional dependency profiles

Keep the default environment focused. Optional integrations are installed only when their features are required.

| Extra | Packages | Use |
|---|---|---|
| dev | pytest, pytest-cov, Ruff, mypy, HTTPX, Hypothesis | Tests, linting, typing and property checks |
| security | Bandit, pip-audit | Static security checks and dependency advisories |
| release | build, twine | Build and validate distribution artifacts |
| lakehouse | DuckDB, PyArrow, Polars | Columnar ingestion and analytical archives |
| research | Optuna, SHAP | Hyperparameter search and model attribution |
| visuals | Plotly | Interactive HTML reports |
| full | lakehouse + research + visuals | Complete optional research environment |

The optional full profile is intentionally heavier and can include compiled dependencies. It is not required for core package imports. Adding a library without a concrete runtime use would increase installation and supply-chain costs without making the forecasting workflow better.

## Quick start

### Inspect temporal folds

    from forecast_update.validation import expanding_window_folds

    folds = expanding_window_folds(
        rows=2_184,
        n_splits=8,
        test_size=90,
        gap=14,
        min_train_size=540,
    )

    for fold in folds:
        print(fold.to_dict())

Fold positions are zero-based and end-exclusive in Python. The embargo gap is excluded from both the training prefix and the subsequent test window.

### Calculate forecast metrics

    from forecast_update.metrics import regression_metrics

    result = regression_metrics(
        y_true=[120.0, 132.0, 0.0, 149.0],
        y_pred=[123.0, 128.0, 4.0, 151.0],
    )

    print(result["mae"])
    print(result["rmse"])
    print(result["wape_pct"])

### Run the benchmark

    forecast-update benchmark --seed 20261225 --n-estimators 700 --n-jobs 4

Write the report to a file:

    forecast-update benchmark --seed 20261225 --output artifacts/benchmark.json

Print the installed version:

    forecast-update version

### Run the examples

    python examples/quickstart.py
    python examples/research/feature_audit.py
    python examples/westminster_demo.py

The default synthetic benchmark exists to test software behaviour. Synthetic results are not evidence that a model will perform well on a real operational dataset.

## APIs and security boundaries

The inference API is a local demonstration. It computes a mean baseline and explicitly reports that no trained production model is loaded. It is not a hosted forecast service.

The governance API is a read-only reporting surface for the project's local Westminster reference workflow. It is not a bank, payment processor, legal trust administration system, or identity provider.

### Runtime credentials

Inference:

    FORECAST_UPDATE_API_TOKEN=<unique-high-entropy-secret>

Governance reporting:

    FORECAST_UPDATE_FOUNDATION_API_TOKEN=<different-unique-secret>

Use distinct secrets per environment and inject them through a secret manager or protected runtime configuration. The previous 0.2.x variable names remain accepted temporarily for migration. Never commit real credentials or publish them in logs.

Before exposing an API beyond localhost, deployments need HTTPS at a trusted proxy or gateway, network restrictions, request/body limits, rate limiting, monitoring, secret rotation, access controls, and a deployment-specific security review. A bearer token alone is not user identity, role-based access control, or tenant isolation.

See [API deployment security](docs/security/API_DEPLOYMENT.md), [the threat model](docs/security/THREAT_MODEL.md), and [the supply-chain policy](docs/security/SUPPLY_CHAIN.md).

## Native reference implementations

| Language | Baseline | Scope | Verification |
|---|---|---|---|
| Rust | 1.101.0 stable | Parallel numerical reference calculations and temporal fold boundaries | rustfmt, Clippy, Cargo tests, cargo-audit |
| C++ | C++23 | Small reference kernels for fold geometry and metric parity | CMake, CTest, AddressSanitizer, UndefinedBehaviorSanitizer |
| Julia | 1.13.5 stable | Independent metric and temporal-boundary checks | Pkg.test() |

Python remains the primary training, feature, reporting and API runtime. The C++ baseline is C++23 rather than experimental C++26 features because compiler and standard-library support remains partial across platforms. Rust and Julia use established libraries and standard facilities only where they add concrete value; the project does not collect dependencies as decoration.

## Quality and verification

The pull request CI matrix is intended to check:

- Python 3.14.11 and 3.15.3 installation, dependency consistency, compilation, folder documentation, Ruff, and pytest coverage.
- Rust formatting, Clippy warnings-as-errors, and unit tests.
- C++ compilation and CTest with AddressSanitizer and UndefinedBehaviorSanitizer.
- Julia numerical and temporal conformance.
- The optional analytics stack as a separate installation and integration job.
- Gitleaks, Python dependency auditing, Bandit, and Cargo advisory checks.

Run the Python checks locally:

    python -m pip install -e ".[dev,security]"
    python -m pip check
    python -m compileall -q src tests
    python scripts/check_folder_docs.py
    python scripts/check_version.py
    ruff check .
    pytest --cov=timber --cov-report=term-missing

Run Rust checks:

    cargo fmt --all -- --check --manifest-path native/rust/Cargo.toml
    cargo clippy --all-targets --all-features --manifest-path native/rust/Cargo.toml -- -D warnings
    cargo test --all-targets --all-features --manifest-path native/rust/Cargo.toml

Run C++ checks:

    cmake -S native/cpp -B build/native -DCMAKE_BUILD_TYPE=Debug -DFUP_ENABLE_SANITIZERS=ON
    cmake --build build/native --parallel
    ctest --test-dir build/native --output-on-failure

Run Julia checks:

    julia --project=native/julia -e 'using Pkg; Pkg.test()'

A passing CI run is evidence about the exact commit, runner, dependency resolution and test matrix that ran. It is not a proof of zero defects on every operating system, dataset or deployment.

## Repository map

| Path | Purpose |
|---|---|
| src/timber/data/ | Data intake, schema contracts and synthetic sources |
| src/timber/data/features/ | Calendar, lag and rolling feature construction |
| src/timber/evaluation/ | Stable import layer for metrics and temporal validation |
| src/timber/diagnostics/ | Residual and distribution-shift analysis |
| src/timber/experiments/ | Experiment profile loading and configuration identity |
| src/timber/artifacts/ | Artifact manifests and digest verification |
| src/timber/foundation/ | Local governance reference service and reporting API |
| src/forecast_update/ | Canonical Python import namespace |
| src/forecast_quality_engine/ | Compatibility import namespace |
| configs/ | Default settings and named model profiles |
| data/ | Synthetic fixtures and feature catalogues |
| examples/ | Reproducible minimal and research examples |
| scripts/ | Version checks, packaging validation and runnable demos |
| native/rust/ | Rust reference kernels |
| native/cpp/ | C++23 reference kernels and sanitizer tests |
| native/julia/ | Julia audit package and conformance tests |
| docs/ | Architecture, benchmark protocol, guides, handbook and security |
| tests/ | Unit, integration, regression and contract tests |
| .github/workflows/ | Quality, security and release automation |

Every active project directory should have a concise README that describes its role, expected contents and local verification command. The CI folder-documentation check guards that convention.

## Release and package publishing

The intended release sequence is tag-driven and gated:

1. Update the version contract and dated changelog entry.
2. Run all quality and security workflows on the exact release commit.
3. Build wheel and source distribution in a clean environment.
4. Validate metadata and artifacts before any upload.
5. Publish to PyPI through a configured Trusted Publisher using GitHub OIDC.
6. Create the corresponding GitHub Release with the same version tag and generated release notes.

The publishing workflow is prepared in .github/workflows/release.yml. It requires the PyPI project and its Trusted Publisher relationship to be configured by the owner. For the current repository location, configure owner ZYcerope, repository timber, workflow release.yml, and environment pypi. After renaming the GitHub repository to Forecast, update the trusted-publisher repository field to Forecast as well.

No package upload or GitHub Release is claimed by this engineering branch. Release automation must be configured and then deliberately triggered by a reviewed version tag.

## Migration and naming

Forecast Update is the canonical project title and forecast-update is the intended Python distribution. The canonical import path is forecast_update. The older timber and forecast_quality_engine import paths remain during the 0.2.x migration series.

The requested GitHub repository slug is Forecast. The connected GitHub integration can inspect and update branches, files, commits and pull requests, but it does not expose the repository-settings rename operation. The slug therefore remains timber until the owner renames it in GitHub repository Settings → General → Repository name. GitHub documents that the old repository URL and Git operations redirect after a rename, but existing local clones should still update their origin URL.

The names Forecast and Forecast Update are descriptive, not evidence of trademark clearance or permanent package-name availability. Review relevant trademark and distribution-index records before commercial use.

## Documentation

- [Architecture](docs/architecture.md)
- [Identity and migration](docs/identity-and-migration.md)
- [Benchmark protocol](docs/BENCHMARK_PROTOCOL.md)
- [Dependency policy](docs/DEPENDENCIES.md)
- [Native reference contract](docs/NATIVE.md)
- [Security engineering](docs/security/README.md)
- [Operational guides](docs/guides/README.md)
- [Engineering handbook](docs/handbook/README.md)
- [Research references](docs/REFERENCES.md)
- [Changelog](CHANGELOG.md)
- [Citation metadata](CITATION.cff)

## License

MIT. See [LICENSE](LICENSE).
