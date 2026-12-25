# Dependency and toolchain policy

**Reviewed:** 25 December 2026  
**Project version:** 0.2.2.2  
**Policy:** stable upstream releases only; minimal core install; optional integrations isolated; every declared dependency is included in the audit manifest.

## Core Python runtime

| Component | Compatibility range | Selected stable baseline |
|---|---:|---:|
| Python | 3.14+ | 3.15.3, with 3.14.11 compatibility CI |
| NumPy | 2.5.x | 2.5.5 |
| pandas | 3.1.x | 3.1.2 |
| scikit-learn | 1.10.x | 1.10.0 |
| LightGBM | 4.x | 4.7.0 |
| XGBoost | 3.x | 3.5.0 |
| FastAPI | 0.168.x | 0.168.4 |
| Pydantic | 2.14.x | 2.14.4 |
| Uvicorn | 0.58.x | 0.58.0 |

The default install intentionally does not include image-processing or plotting frameworks. This keeps the service and evaluation runtime lighter.

## Optional groups

| Group | Libraries | Use |
|---|---|---|
| dev | pytest 9.2, pytest-cov 7, Ruff 0.17.8, mypy 2.5, HTTPX 0.29, Hypothesis 6.179 | Tests, coverage, lint, typing, property-based checks |
| security | Bandit, pip-audit | Static source and dependency audit |
| release | build 1.6, twine 7.0.0 | Wheel/sdist build and metadata validation |
| lakehouse | DuckDB 2.0.1, PyArrow 27.0.0, Polars 2.2.0 | Columnar and Parquet workflows |
| research | Optuna 5.1 | Hyperparameter search |
| visuals | Plotly 7.3.0 | Interactive HTML diagnostics |
| full | All optional groups | Complete research and analytics environment |

**Removed from the graph:** Matplotlib, SHAP, and the Pillow dependency path. The project now renders interactive diagnostics with Plotly and derives tree feature importance from model-native metadata. This reduces installation size and closes the Pillow advisory path discovered in the previous full dependency audit.

## Native toolchains

| Component | Baseline | Rationale |
|---|---|---|
| Rust | 1.101.0 stable | Current stable compiler, rustfmt and Clippy |
| C++ | C++23 | Broad compiler and standard-library support |
| Julia | 1.13.5 stable | Independent metric and temporal conformance |
| CMake | 3.24+ | Native build, install and consumer test |

C++26 remains out of the production baseline while cross-compiler support is incomplete.

## Security advisory exception

As of 25 December 2026, the latest published PyPI LightGBM release found in this review is 4.7.0. GitHub Advisory CVE-2026-92786 lists no patched version. Its affected path involves crafted model loading combined with native feature-contribution prediction.

Forecast Update does not load untrusted serialized models. Its LightGBM feature summary uses fitted Booster gain-importance metadata rather than the affected native contribution-prediction route. The security workflow suppresses only CVE-2026-92786 by exact advisory ID; all other dependencies remain audited. This is a temporary risk exception, not a clean bill of health. Remove it when a patched upstream release is published and has passed this repository's tests.

The previous Pillow advisory CVE-2026-137940 affected Pillow through 13.0.0 and had no patched version listed. The project removes Matplotlib and SHAP, and the current dependency set no longer resolves Pillow. The relevant application feature path is not used.

## Reproducibility and lock policy

Version ranges describe compatibility bands, not a lockfile. For releases and controlled benchmarks, preserve:
- exact resolved distribution versions and wheel hashes;
- OS, architecture, Python build and compiler versions;
- Cargo.lock and Rust toolchain identity;
- Julia manifest and package versions;
- source commit, dataset fingerprint, feature-availability assumptions, model parameters and fold geometry.

## Upgrade procedure

1. Verify the upstream stable release and its security advisories.
2. Do not treat dev, alpha, beta, rc, or nightly builds as stable dependencies.
3. Change one dependency group at a time and refresh the audit manifest.
4. Resolve core and optional stacks independently.
5. Run Python, native, security and optional integration workflows.
6. Save exact versions and hashes with any benchmark evidence.

## Upstream release references

- [Python 3.15.3](https://www.python.org/downloads/release/python-3153/) and [3.14.11](https://www.python.org/downloads/release/python-31411/).
- [Rust 1.101.0](https://blog.rust-lang.org/2026/12/24/Rust-1.101.0/).
- [Julia 1.13.5](https://discourse.julialang.org/t/julia-v1-13-5-has-been-released/143745).
- [NumPy 2.5.5](https://pypi.org/project/numpy/2.5.5/).
- [pandas 3.1.2](https://pypi.org/project/pandas/3.1.2/).
- [scikit-learn 1.10.0](https://pypi.org/project/scikit-learn/1.10.0/).
- [LightGBM release history](https://pypi.org/project/lightgbm/).
- [XGBoost 3.5.0](https://pypi.org/project/xgboost/3.5.0/).
- [FastAPI 0.168.4](https://pypi.org/project/fastapi/0.168.4/).
- [Pydantic 2.14.4](https://pypi.org/project/pydantic/2.14.4/).
- [Uvicorn 0.58.0](https://pypi.org/project/uvicorn/0.58.0/).
- [Ruff 0.17.8](https://pypi.org/project/ruff/0.17.8/).
- [DuckDB 2.0.1](https://pypi.org/project/duckdb/2.0.1/).
- [PyArrow 27.0.0](https://pypi.org/project/pyarrow/27.0.0/).
- [Polars 2.2.0](https://pypi.org/project/polars/2.2.0/).
- [Optuna 5.1.0](https://pypi.org/project/optuna/5.1.0/).
- [Plotly 7.3.0](https://pypi.org/project/plotly/7.3.0/).
- [Pillow CVE-2026-137940](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9).
- [GCC C++ standards support](https://gcc.gnu.org/projects/cxx-status.html) and [Clang standards support](https://clang.llvm.org/cxx_status).

Upstream release listings establish what was published at review time. CI is still responsible for proving that the selected versions work together in this repository.
