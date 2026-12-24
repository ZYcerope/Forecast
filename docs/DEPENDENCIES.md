# Dependency policy and compatibility matrix

**Last reviewed:** 24 December 2026  
**Project release metadata:** 0.2.2.1  
**Policy:** prefer supported stable releases, verify wheels on every CI target, and record exact resolved versions in benchmark artifacts.

## Runtime and native toolchain

| Component | Verified position on 24 Dec 2026 | Project policy |
|---|---|---|
| Python | 3.15.3 is the latest stable patch; 3.14.11 is also current | Test both supported minor lines |
| NumPy | 2.5.5 | Keep below the next major release |
| pandas | 3.1.2 | Pin a compatible minor range; check dtype and datetime behaviour |
| scikit-learn | 1.10.0 | Required for the Python regression stack |
| LightGBM | 4.7.0 release line | CPU histogram/tree implementation; Python wheels depend on platform |
| XGBoost | 3.5.0 | CPU histogram baseline; GPU use is a separate optional deployment decision |
| Rust | 1.100 stable channel at the time of the Rust Forge check; 1.101 was listed as beta for the 24 Dec transition | CI follows the stable channel; do not label beta as stable |
| C++ | C++20 | Compiler and standard-library versions are reported by CI |
| CMake | Supported project toolchain | Pin through the CI image/toolchain when build reproducibility requires it |
| Julia | 1.13.5 stable | Independent metric and fold conformance suite |

Python 3.15.3 was published on 8 December 2026, and the official XGBoost 3.5.0 release documents Python 3.15 package metadata. Julia 1.13.5 is the current stable patch listed by the Julia project. The Rust Forge listed 1.100 as stable and 1.101 as beta during the 24 December release transition. See the official release references below.

## Optional analytics packages

| Package | Project range | Use | Installation profile |
|---|---:|---|---|
| Polars | 2.1.x | CSV ingestion and columnar transforms | lakehouse / full |
| PyArrow | 27.x | Arrow interchange and Parquet archive writing | lakehouse / full |
| DuckDB | 2.0.x | Analytical SQL over Parquet | lakehouse / full |
| Optuna | 5.1.x | Bayesian search and pruning | research / full |
| SHAP | 0.54.x | Tree attribution summaries | research / full |
| Plotly | 7.2.x | Interactive HTML charts | visuals / full |
| Matplotlib | 3.11.x | Static, publication-oriented plots | core |

The ranges in pyproject.toml describe supported compatibility bands; they are **not** a lockfile. A deterministic release or regulated benchmark should capture the resolved dependency set, wheel hashes, operating system, architecture, Python build, and compiler versions in an environment lock or build attestation.

## Python support policy

The package minimum remains Python 3.14. CI checks 3.14 and 3.15. This gives the project a stable baseline while testing the latest stable interpreter. A package being published for Python 3.15 does not guarantee that every transitive dependency has a wheel for every operating system or CPU architecture. CI is the compatibility check; the version table is not a promise of universal wheel availability.

## Native support policy

Rust, C++, and Julia implement small reference kernels rather than alternative model-training stacks. Their results must follow the Python contract for:
- zero-based, end-exclusive fold metadata;
- non-overlapping chronological test windows;
- embargo exclusion;
- MAE and RMSE;
- MAPE row inclusion under epsilon;
- WAPE denominator policy;
- sMAPE zero-denominator policy.

A native kernel is not promoted because it is faster in a single local run. It must pass parity tests, boundary tests, sanitizer or memory checks where relevant, and a repeatable benchmark on disclosed hardware.

## Upgrade procedure

1. Check the upstream stable release notes and Python/platform classifiers.
2. Update the compatibility range only when the dependency has a supported build for the project’s target interpreters.
3. Re-resolve the core and full optional environments independently.
4. Run Ruff, Python tests, Rust tests, C++ CTest, Julia tests, and optional integration tests.
5. Capture the dependency inventory and wheel hashes for benchmark runs.
6. Update this policy with the verification date and any platform exclusions.

## Official release references

- [Python 3.15.3 release](https://www.python.org/downloads/release/python-3153/) — 8 December 2026.
- [Python 3.15.3 and 3.14.11 announcement](https://blog.python.org/2026/12/python-3153-31411/) — 8 December 2026.
- [NumPy 2.5.5 release](https://github.com/numpy/numpy/releases/tag/v2.5.5) — November 2026.
- [pandas 3.1.2 release](https://github.com/pandas-dev/pandas/releases/tag/v3.1.2) — November 2026.
- [scikit-learn 1.10.0 release](https://github.com/scikit-learn/scikit-learn/releases/tag/1.10.0) — December 2026.
- [LightGBM releases](https://github.com/lightgbm-org/LightGBM/releases) — 4.7 release line.
- [XGBoost 3.5.0 changes](https://xgboost.readthedocs.io/en/stable/changes/v3.5.0.html) — December 2026.
- [XGBoost 3.5.0 Python package metadata](https://pypi.org/project/xgboost/3.5.0/) — Python 3.15 classifier included.
- [Polars releases](https://github.com/pola-rs/polars/releases) — 2.0 major release in October 2026.
- [DuckDB releases](https://github.com/duckdb/duckdb/releases) — 2.0 LTS release line.
- [Apache Arrow 27.0 release](https://arrow.apache.org/release/27.0.0.html) — December 2026.
- [Julia 1.13.5 announcement](https://discourse.julialang.org/t/julia-v1-13-5-has-been-released/143745) — 10 December 2026.
- [Rust Forge release channels](https://forge.rust-lang.org/) — stable/beta status at the time of review.
- [SHAP releases](https://github.com/shap/shap/releases) — 0.54 release line.
- [Optuna releases](https://github.com/optuna/optuna/releases) — 5.1 release line.
- [Ruff releases](https://github.com/astral-sh/ruff/releases) — 0.17 release line.
