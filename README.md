<div align="center">
  <a href="docs/assets/timber-mark.svg"><img src="docs/assets/timber-mark.svg" alt="Timber project mark" width="88"></a>
  <h1>timber</h1>
  <p><strong>Time-aware tabular regression research, validation, and evidence.</strong></p>
  <p>Python · LightGBM · XGBoost · Rust · C++ · Julia</p>
  <p>
    <a href="https://github.com/ZYcerope/timber/actions/workflows/quality.yml"><img alt="Quality workflow" src="https://github.com/ZYcerope/timber/actions/workflows/quality.yml/badge.svg"></a>
    <img alt="Version 0.2.2.1" src="https://img.shields.io/badge/version-0.2.2.1-2563EB">
    <img alt="Python 3.14+" src="https://img.shields.io/badge/python-3.14%2B-3776AB">
    <img alt="Julia 1.13+" src="https://img.shields.io/badge/julia-1.13%2B-9558B2">
    <img alt="C++20" src="https://img.shields.io/badge/C%2B%2B-20-00599C">
    <img alt="MIT" src="https://img.shields.io/badge/license-MIT-16A34A">
  </p>
  <p><a href="#navigation">Navigate</a> · <a href="#research-design">Research design</a> · <a href="#visual-gallery">Visual gallery</a> · <a href="#quick-start">Quick start</a> · <a href="CHANGELOG.md">Changelog</a></p>
</div>

---

## Navigation

| Section | What it contains | Open |
|---|---|---|
| Overview | Project scope, research contract, and system boundaries | [Overview](#overview) |
| Research design | Data lineage, chronological splits, metrics, model controls | [Design](#research-design) |
| Visual gallery | Architecture, validation, metric, and governance diagrams | [Gallery](#visual-gallery) |
| Runtime and logos | Language and dependency roles, with upstream marks | [Stack](#runtime-and-technology-stack) |
| Installation | Core, full analytics, and native verification profiles | [Install](#installation-profiles) |
| Source tree | Purpose of every major package and directory | [Structure](#source-and-directory-map) |
| Governance | Westminster workflow reference and limitations | [Governance](#westminster-governance-workspace) |
| Documentation | Handbooks, guides, schemas, references, and citation | [Docs](#documentation-and-citation) |
| Release history | Chronological engineering milestones | [History](CHANGELOG.md) |

## Overview

Timber is a research-oriented framework for evaluating time-ordered tabular regression systems under explicit temporal constraints. It provides a consistent route from raw observations to feature contracts, chronological validation, model comparison, residual analysis, and reproducible evidence. The primary model families are LightGBM and XGBoost. They receive the same feature matrix, split boundaries, evaluation functions, and reporting conventions so comparisons do not quietly change the experiment underneath the score.

The default benchmark generator creates deterministic synthetic daily data with trend, weekly and annual cycles, exogenous fields, promotion events, regime changes, and noise. Synthetic data is useful for verifying software behaviour, split boundaries, and reporting. It is not a substitute for an empirical dataset and must never be presented as real-world performance. External data must pass the same timestamp, target, schema, availability, and leakage checks before model fitting.

Python owns the main package, CLI, API, experiment orchestration, and model training. Rust and C++ provide narrow reference implementations for lower-level numerical and boundary checks. Julia adds independent metric and temporal-fold verification. These languages deliberately do not duplicate the LightGBM or XGBoost trainers. Optional Polars, PyArrow, DuckDB, Optuna, SHAP, and Plotly modules extend ingestion, analytical storage, search, interpretability, and visual reporting without being imported at ordinary package startup.

The repository also contains a separate Westminster Temporal Trust Foundation governance workspace. That package demonstrates programme registration, staged proposal decisions, conflict declarations, budget amendments, and an auditable local workflow. It is a software reference, not a statement that a trust or company has been legally incorporated; it does not custody funds, execute payments, or provide fiduciary services.

## Project at a glance

| Dimension | Current design |
|---|---|
| Project version | **0.2.2.1** |
| Primary runtime | Python 3.14+ |
| Model families | LightGBM and XGBoost |
| Validation | 8 expanding folds · 90-row test windows · 14-row embargo |
| Minimum training history | 540 observations |
| Final holdout | 180 chronological observations, evaluated after selection |
| Native references | Rust, C++20, Julia 1.13+ |
| Optional analytics | Polars, PyArrow, DuckDB, Optuna, SHAP, Plotly |
| Governance module | Westminster programme workflow reference |
| License | MIT for this repository; third-party marks and dependencies retain their own terms |

## Research design

The workflow treats chronology and information availability as data contracts, not optional settings. Input validation rejects duplicate or unsorted timestamps and non-finite targets. Calendar features are derived from timestamps. Lagged and rolling features live in the nested timber.data.features package and shift the target before calculating windows, preventing the current target from appearing in its own predictors. The earlier timber.features import path remains as a compatibility re-export. Experiment profiles are parsed and hashed before training. Fold boundaries are fixed and shared between model families.

<div align="center">
  <a href="docs/assets/data-lineage.svg"><img src="docs/assets/data-lineage.svg" alt="Timber data lineage" width="96%"></a>
</div>

### Validation contract

| Control | Default | Interpretation |
|---|---:|---|
| Fold strategy | Expanding window | Training history grows over time |
| Folds | 8 | Non-overlapping validation windows |
| Validation width | 90 rows | Same evaluation horizon per fold |
| Embargo | 14 rows | Excludes observations immediately before each test window |
| Minimum history | 540 rows | Rejects undersized split requests |
| Final holdout | 180 rows | Kept outside tuning and champion selection |
| Holdout gap | 14 rows | Separates development from final evaluation |

<div align="center">
  <a href="docs/assets/temporal-scorecard.svg"><img src="docs/assets/temporal-scorecard.svg" alt="Temporal validation scorecard" width="96%"></a>
</div>

### Regression scorecard

| Metric | Measures | Read with |
|---|---|---|
| MAE | Average absolute error in target units | Typical miss size |
| RMSE | Square-root mean squared error | Sensitivity to large misses |
| MAPE | Percentage error on non-zero targets | Included-row count and target scale |
| Bias | Mean signed residual | Direction of systematic error |
| Residual quantiles | Shape of prediction errors | Regime and time-window diagnostics |
| PSI | Distribution shift between reference and current samples | Binning policy and sample windows |

<div align="center">
  <a href="docs/assets/metric-panels.svg"><img src="docs/assets/metric-panels.svg" alt="Regression metric interpretation panel" width="96%"></a>
</div>

MAPE excludes zero and near-zero target values under a documented epsilon. The output includes the included-row count. A single aggregate score is not enough to establish model quality; inspect residual distribution, temporal variation, data shift, and holdout boundaries.

### Model comparison rules

| Control | LightGBM | XGBoost |
|---|---|---|
| Input rows | Shared | Shared |
| Feature columns | Shared | Shared |
| Split boundaries | Shared | Shared |
| Metric implementation | Shared | Shared |
| Search objective | Mean development-fold MAE | Mean development-fold MAE |
| Holdout access | After selection is frozen | After selection is frozen |

## Visual gallery

The diagrams below are original SVG source assets created for this repository. Select a figure to open its full-resolution vector source.

| Visual | Purpose | Source |
|---|---|---|
| <a href="docs/assets/architecture.svg"><img src="docs/assets/architecture.svg" alt="Research pipeline" width="320"></a> | Main research architecture | [SVG](docs/assets/architecture.svg) |
| <a href="docs/assets/validation.svg"><img src="docs/assets/validation.svg" alt="Expanding-window split" width="320"></a> | Chronological split geometry | [SVG](docs/assets/validation.svg) |
| <a href="docs/assets/data-lineage.svg"><img src="docs/assets/data-lineage.svg" alt="Data lineage" width="320"></a> | Data and artefact lineage | [SVG](docs/assets/data-lineage.svg) |
| <a href="docs/assets/metric-panels.svg"><img src="docs/assets/metric-panels.svg" alt="Metric interpretation" width="320"></a> | Regression metric semantics | [SVG](docs/assets/metric-panels.svg) |
| <a href="docs/assets/stack.svg"><img src="docs/assets/stack.svg" alt="Technology stack" width="320"></a> | Software layers | [SVG](docs/assets/stack.svg) |
| <a href="docs/assets/foundation-governance.svg"><img src="docs/assets/foundation-governance.svg" alt="Foundation governance" width="320"></a> | Governance lifecycle | [SVG](docs/assets/foundation-governance.svg) |
| <a href="docs/assets/palette.svg"><img src="docs/assets/palette.svg" alt="Chart palette" width="320"></a> | Chart colour contract | [SVG](docs/assets/palette.svg) |

<details>
<summary><strong>Open the visual conventions</strong></summary>

| Colour | Role | Use |
|---|---|---|
| Blue | Primary model / source | LightGBM, core package, source data |
| Red | Secondary model / hard boundary | XGBoost, rejected or terminal state |
| Green | Validated state | Successful validation, accepted workflow |
| Yellow | Boundary / embargo | Temporal gap, review gate |
| Orange | Caution / review | Risk stage and attention markers |
| White | Canvas | Diagram backgrounds and report surfaces |

All diagrams include text labels so colour is not the only way to distinguish states. SVG source is preferred over raster screenshots because labels remain legible when enlarged.
</details>

## Runtime and technology stack

The logos are linked from upstream technology sources. The table describes each dependency's role in this repository; a logo is not a claim of sponsorship or endorsement. DuckDB is shown as a text link rather than a graphical mark because its current trademark rules distinguish factual references from logo use.

| Technology | Logo / link | Role in timber |
|---|---|---|
| Python | <a href="https://www.python.org/"><img alt="Python logo" src="https://cdn.simpleicons.org/python/3776AB" height="32"></a> | Primary runtime, package, CLI, API, training |
| LightGBM | <a href="https://github.com/lightgbm-org/LightGBM"><img alt="LightGBM logo" src="https://raw.githubusercontent.com/lightgbm-org/LightGBM/main/docs/logo/LightGBM_logo_black_text.svg" height="32"></a> | Gradient-boosted tree baseline |
| XGBoost | <a href="https://github.com/dmlc/xgboost"><img alt="XGBoost logo" src="https://xgboost.ai/images/logo/xgboost-logo-trimmed.png" height="32"></a> | Second tree-boosting baseline |
| Rust | <a href="https://www.rust-lang.org/"><img alt="Rust logo" src="https://cdn.simpleicons.org/rust/000000" height="32"></a> | Native reference routines |
| C++20 | <a href="https://isocpp.org/"><img alt="C++ logo" src="https://cdn.simpleicons.org/cplusplus/00599C" height="32"></a> | Native reference routines |
| CMake | <a href="https://cmake.org/"><img alt="CMake logo" src="https://cdn.simpleicons.org/cmake/064F8C" height="32"></a> | C++ build and test orchestration |
| Julia | <a href="https://julialang.org/"><img alt="Julia logo" src="https://cdn.simpleicons.org/julia/9558B2" height="32"></a> | Independent numeric and split audit |
| Polars | <a href="https://pola.rs/"><img alt="Polars logo" src="https://cdn.simpleicons.org/polars/CD792C" height="32"></a> | Optional large-table ingestion |
| Plotly | <a href="https://plotly.com/python/"><img alt="Plotly logo" src="https://cdn.simpleicons.org/plotly/3F4F75" height="32"></a> | Interactive HTML visual reports |
| DuckDB | <a href="https://duckdb.org/">DuckDB documentation</a> | Analytical SQL over Parquet archives |
| PyArrow / Apache Arrow | <a href="https://arrow.apache.org/visual_identity/"><img alt="Apache Arrow official logo" src="https://arrow.apache.org/img/arrow-logo_horizontal_black-txt_white-bg.svg" height="30"></a> | Columnar interchange and Parquet |
| Optuna / SHAP | <a href="https://optuna.org/">Optuna</a> · <a href="https://shap.readthedocs.io/">SHAP</a> | Search and tree attribution |

<details>
<summary><strong>Dependency profiles and installation weight</strong></summary>

| Profile | Includes | When to install |
|---|---|---|
| Core | NumPy, pandas, scikit-learn, LightGBM, XGBoost, Matplotlib, FastAPI | Standard modelling and governance |
| dev | pytest, pytest-cov, Ruff, mypy, HTTPX | Testing and maintenance |
| lakehouse | DuckDB, PyArrow, Polars | Large files and analytical archives |
| research | Optuna, SHAP | Search and explanation |
| visuals | Plotly | Interactive HTML charts |
| full | lakehouse + research + visuals | Complete optional research environment |

The full profile is intentionally heavy and includes several native or compiled dependencies. It is optional. Core imports do not load the full analytics stack.
</details>

## Installation profiles

Core development install:

    python -m venv .venv
    source .venv/bin/activate
    python -m pip install --upgrade pip
    python -m pip install -e ".[dev]"

Full analytics install:

    python -m pip install -e ".[dev,full]"

The package requires Python 3.14 or newer. The Julia audit layer requires Julia 1.13 or newer. Rust and C++ reference tests are optional for Python-only users.

## Quick start

Run the default benchmark:

    timber benchmark --seed 20261224

Run the modular feature and diagnostic example:

    python examples/research/feature_audit.py

Run the Westminster governance demonstration:

    python examples/westminster_demo.py

Initialise a local programme workspace:

    timber-foundation --database ./workspace.sqlite3 init

Run the test suite:

    ruff check .
    pytest --cov=timber --cov-report=term-missing
    python scripts/check_folder_docs.py

Run Julia's independent numerical checks:

    julia --project=native/julia -e 'using Pkg; Pkg.test()'

Build and test the C++ reference routines:

    cmake -S native/cpp -B build/native -DCMAKE_BUILD_TYPE=Release
    cmake --build build/native --parallel
    ctest --test-dir build/native --output-on-failure

## Source and directory map

| Directory | Responsibility | Entry point |
|---|---|---|
| src/timber/data/ | Synthetic data, CSV loading, input contracts | [Data README](src/timber/data/README.md) |
| src/timber/data/features/ | Canonical calendar, lag, and rolling feature implementations | [Feature README](src/timber/data/features/README.md) |
| src/timber/features/ | Backward-compatible feature imports | [Compatibility README](src/timber/features/README.md) |
| src/timber/evaluation/ | Metric and temporal validation interfaces | [Evaluation README](src/timber/evaluation/README.md) |
| src/timber/diagnostics/ | Distribution drift and residual reports | [Diagnostics README](src/timber/diagnostics/README.md) |
| src/timber/artifacts/ | SHA-256 evidence manifests | [Artifacts README](src/timber/artifacts/README.md) |
| src/timber/experiments/ | Experiment profile validation and hashes | [Experiments README](src/timber/experiments/README.md) |
| src/timber/foundation/ | Westminster governance reference workflow | [Foundation README](src/timber/foundation/README.md) |
| src/timber/ | Public package interfaces and orchestration | [Package README](src/timber/README.md) |
| native/rust/ | Rust reference routines | [Rust README](native/rust/README.md) |
| native/cpp/ | C++20 / CMake reference routines | [C++ README](native/cpp/README.md) |
| native/julia/ | Julia metric and temporal parity checks | [Julia README](native/julia/README.md) |
| data/ | Synthetic fixture metadata and feature catalogue | [Data README](data/README.md) |
| configs/experiments/ | Model and search profiles | [Config README](configs/experiments/README.md) |
| docs/ | Handbooks, guides, schemas, references, SVGs | [Docs README](docs/README.md) |
| tests/ | Python tests and governance contracts | [Tests README](tests/README.md) |

Every project directory contains a local README describing its role and expected contents. CI checks that rule.

## Westminster governance workspace

The foundation package is intentionally separate from model training. Its local workflow demonstrates programme registration, category allowlists, per-award caps, risk-based review stages, submitter separation, conflicts and abstention, revision history, independent finance/trustee budget amendments, committed-budget checks, and a SHA-256-linked audit journal.

<div align="center">
  <a href="docs/assets/foundation-governance.svg"><img src="docs/assets/foundation-governance.svg" alt="Westminster governance workflow" width="96%"></a>
</div>

| Capability | Implemented boundary |
|---|---|
| Programme and proposal records | SQLite transactional service |
| Review path | Programme, finance, risk, trustee roles |
| Conflicts | Declared before decision; conflicted reviewer abstains |
| Revision | Original applicant resubmits; decision history retained |
| Budget amendment | Independent finance and trustee decisions |
| Commitment ceiling | Checked atomically on final approval |
| Audit | Canonical JSON events linked with SHA-256 hashes |
| Reporting | Read-only FastAPI routes and Matplotlib / Plotly reports |

The audit chain is tamper-evident, not tamper-proof. It does not prove who made a declaration, whether a statement is true, or whether money moved. This is not a legal trust administration system, a bank, a payment processor, or a fiduciary service. Live use would require legal review, identity and authorisation systems, signed independent archives, privacy controls, backups, monitoring, and reconciliation with authoritative financial records.

## Documentation and citation

| Resource | Scope |
|---|---|
| [Handbooks](docs/handbook/README.md) | Design principles, validation, controls, and operational policy |
| [Guides](docs/guides/README.md) | Installation and repeatable workflows |
| [References](docs/REFERENCES.md) | Research papers and method citations |
| [Asset policy](docs/ASSET_POLICY.md) | Logo sources, licenses, and trademark boundaries |
| [Citation metadata](CITATION.cff) | Machine-readable citation information |
| [Changelog](CHANGELOG.md) | Versioned engineering milestone history |

To cite this repository, use the metadata in CITATION.cff. Algorithm and methodology references are listed in docs/REFERENCES.md.

## README interaction model

This page uses linked visual assets, anchor navigation, comparison tables, and collapsible sections. GitHub renders Markdown and safe HTML but does not execute arbitrary JavaScript embedded in a README. The actual interactive research charts are generated as Plotly HTML by the optional visualization module; open those report files in a browser after generating them. Static SVG diagrams remain directly zoomable and have links to their source.

## Asset and license notes

The repository source is MIT-licensed. Third-party libraries and vendor marks keep their own licenses and trademark terms. Simple Icons is a catalogue, not a blanket license for every brand mark it contains; individual icon terms must be checked before redistribution. Remote marks are used for identification, not endorsement. The Timber mark and diagrams in docs/assets are original project artwork. See [the complete asset policy](docs/ASSET_POLICY.md).

## Current limitations

- Included benchmark datasets are synthetic.
- Panel fixtures are present, but the default trainer is a single-series workflow.
- The inference API includes an explicit demo fallback and does not claim that a production model artifact is loaded.
- The governance API is read-only; privileged mutation is performed through the local service layer.
- Audit hashes detect many accidental or partial edits but are not a substitute for digital signatures and independent storage.
- Performance claims require measured hardware, repeatable runs, and disclosed configurations.

## Release

Current engineering version: **0.2.2.1** · 24 December 2026.

See [CHANGELOG.md](CHANGELOG.md) for the dated milestone sequence.
