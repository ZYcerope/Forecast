# Dependency and toolchain policy

**Reviewed:** 25 December 2026  
**Python project version:** 0.2.2.2  
**Policy:** use stable versions supported by CI, resolve optional stacks independently, and preserve exact dependency inventories for release and benchmark artifacts.

## Core Python runtime

| Component | Selected compatibility range | Role |
|---|---:|---|
| Python | 3.14+ | Primary runtime; CI includes 3.14.11 and 3.15.3 |
| NumPy | 2.5.5 to below 3 | Numeric vectors and metric calculations |
| pandas | 3.1.2 to below 4 | Time-indexed tabular data |
| scikit-learn | 1.10 to below 2 | Shared preprocessing and estimator interfaces |
| LightGBM | 4.7 to below 5 | Gradient-boosted tree candidate |
| XGBoost | 3.5 to below 4 | Independent gradient-boosted tree candidate |
| FastAPI | 0.168.4 to below 1 | Local HTTP APIs |
| Pydantic | 2.14.4 to below 3 | Strict request schemas and finite numeric validation |
| Uvicorn | 0.58.0 to below 1 | ASGI application server |
| Matplotlib | 3.11.2 to below 4 | Static diagnostic charts |

## Development and optional groups

| Group | Libraries | Use |
|---|---|---|
| dev | pytest, pytest-cov, Ruff, mypy, HTTPX, Hypothesis | Unit tests, coverage, linting, typing and property checks |
| security | Bandit, pip-audit | Static security and Python advisory checks |
| release | build, twine | Wheel/sdist creation and metadata validation |
| lakehouse | DuckDB, PyArrow, Polars | Columnar workflows and Parquet archives |
| research | Optuna, SHAP | Hyperparameter search and tree attribution |
| visuals | Plotly | Interactive HTML reports |
| full | All optional feature groups | Extended analytics and research environments |

Optional libraries must remain lazy and must not make basic imports fail when their feature group is not installed. Adding an unused library is not a quality improvement: it increases installation size, dependency resolution complexity, and supply-chain surface.

## Native toolchains

| Component | Baseline | Rationale |
|---|---|---|
| Rust | 1.101.0 stable | Current stable toolchain; rustfmt and Clippy are required |
| C++ | C++23 | Reproducible baseline across supported GCC/Clang environments |
| Julia | 1.13.5 stable | Independent metric and temporal fold checks |
| CMake | 3.24+ | Build and sanitizer orchestration |

C++26 remains a future target while support differs between compiler and standard-library implementations. The project deliberately prefers a verified C++23 baseline over partial experimental features.

## Reproducibility and lock policy

Version ranges in project metadata describe compatibility bands; they are not a full environment lock. Before a release or controlled benchmark, record:
- exact resolved Python distributions and wheel hashes;
- operating system, architecture, Python build and compiler versions;
- Rust Cargo.lock and toolchain identity;
- Julia version and project/manifest files;
- source commit, dataset fingerprint, feature availability assumptions, model parameters and split geometry.

The Rust security job generates and audits a lockfile. A release workflow must test the dependency graph resolved for its release commit. Native and optional packages may have platform-specific wheel or compiler constraints; successful CI does not imply every possible platform is covered.

## Upgrade procedure

1. Verify the upstream stable release and support classifiers.
2. Avoid pre-releases unless an explicit experiment requires them.
3. Update compatibility ranges with a focused change.
4. Resolve the core Python environment and optional full environment independently.
5. Run Python, native, security and optional integration tests.
6. Preserve exact versions and hashes with the benchmark or release record.

## Official version references

- [Python 3.15.3](https://www.python.org/downloads/release/python-3153/) and [Python 3.14.11](https://www.python.org/downloads/release/python-31411/).
- [Rust 1.101.0](https://blog.rust-lang.org/2026/12/24/Rust-1.101.0/).
- [Julia downloads](https://julialang.org/downloads/).
- [NumPy 2.5.5](https://pypi.org/project/numpy/2.5.5/). NumPy 2.6.0rc1 is a pre-release, not the selected stable baseline.
- [pandas 3.1.2](https://pypi.org/project/pandas/3.1.2/).
- [scikit-learn 1.10.0](https://pypi.org/project/scikit-learn/1.10.0/).
- [LightGBM release history](https://github.com/lightgbm-org/LightGBM/releases).
- [XGBoost 3.5.0](https://xgboost.readthedocs.io/en/stable/changes/v3.5.0.html).
- [FastAPI 0.168.4](https://pypi.org/project/fastapi/0.168.4/).
- [Pydantic](https://pypi.org/project/pydantic/).
- [Uvicorn 0.58.0](https://pypi.org/project/uvicorn/0.58.0/).
- [Ruff 0.17.8](https://pypi.org/project/ruff/0.17.8/).
- [Apache Arrow 27](https://arrow.apache.org/release/27.0.0.html).
- [Plotly releases](https://github.com/plotly/plotly.py/releases).
- [GCC C++ standards support](https://gcc.gnu.org/projects/cxx-status.html).
- [Clang C++ standards support](https://clang.llvm.org/cxx_status).

These references establish upstream version information at review time. CI is still responsible for confirming that this repository's selected dependency set installs and works together.
