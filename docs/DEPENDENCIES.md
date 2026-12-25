# Dependency policy and compatibility matrix

**Last reviewed:** 25 December 2026  
**Project metadata:** 0.2.2.1 (engineering branch; not a release)  
**Policy:** prefer supported stable releases, verify wheels on every CI target, and record exact resolved versions in benchmark artifacts.

## Runtime and native toolchain

| Component | Stable position verified on 25 Dec 2026 | Project policy |
|---|---|---|
| Python | 3.15.3; 3.14.11 maintenance line | Support Python 3.14+, test 3.14.11 and 3.15.3 |
| NumPy | 2.5.5 stable; 2.6.0rc1 is a pre-release | Stay on stable 2.x until the next major compatibility review |
| pandas | 3.1.2 | Keep below the next major release; test dtype and datetime behaviour |
| scikit-learn | 1.10.0 | Required for the Python regression stack |
| LightGBM | 4.7 release line | CPU histogram/tree implementation; validate platform wheel availability |
| XGBoost | 3.5.0 | CPU histogram baseline; GPU use is a separate deployment decision |
| FastAPI | 0.168.4 | Core API framework; keep under the next major release |
| Pydantic | 2.14.4 | Strict request schemas and finite numeric validation |
| Uvicorn | 0.58.0 | ASGI runtime; deploy behind a trusted TLS proxy |
| Ruff | 0.17.8 | Lint gate for the Python source and tests |
| Rust | 1.101.0 stable | Pin the stable compiler and rustfmt/Clippy components |
| C++ | C++23 supported baseline | Require a compiler and standard library that pass CI; do not force partial C++26 features |
| Julia | 1.13.5 stable | Independent metric and fold conformance suite |

Python 3.15.3 was published on 8 December 2026. Rust 1.101.0 became stable on 24 December 2026. Julia 1.13.5 is the stable release listed by the Julia project. NumPy 2.6.0rc1 is a release candidate, so the project continues using the latest verified stable release rather than adopting a pre-release dependency.

C++26 support is advancing but compiler/library coverage remains partial. C++23 is therefore the reproducible project baseline; C++26 should be introduced only after the CI compiler matrix and standard-library implementations are verified.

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

Python 3.14 remains the minimum supported minor line while CI also checks the current Python 3.15 patch. A package classifier for a new interpreter does not guarantee that every transitive dependency has a compatible wheel for every OS and CPU architecture. CI is the compatibility check; the version table is not a promise of universal wheel availability.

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

1. Check upstream stable release notes and Python/platform classifiers.
2. Update the compatibility range only when the dependency has supported builds for target interpreters.
3. Re-resolve core and full optional environments independently.
4. Run Ruff, Python tests, Rust formatting/lints/tests, C++ CTest, Julia tests, and optional integration tests.
5. Capture the dependency inventory and wheel hashes for benchmark runs.
6. Update this policy with the verification date and any platform exclusions.

## Official release references

- [Python 3.15.3 release](https://www.python.org/downloads/release/python-3153/) — 8 December 2026.
- [Python 3.15.3 and 3.14.11 announcement](https://blog.python.org/2026/12/python-3153-31411/) — 8 December 2026.
- [NumPy 2.5.5 on PyPI](https://pypi.org/project/numpy/2.5.5/) — stable release; 2.6.0rc1 is a pre-release.
- [pandas 3.1.2 on PyPI](https://pypi.org/project/pandas/3.1.2/) — 30 November 2026.
- [scikit-learn 1.10.0 on PyPI](https://pypi.org/project/scikit-learn/1.10.0/) — 9 December 2026.
- [FastAPI 0.168.4 on PyPI](https://pypi.org/project/fastapi/0.168.4/) — 21 December 2026.
- [Pydantic on PyPI](https://pypi.org/project/pydantic/) — current 2.14.4 release line.
- [XGBoost 3.5.0 on PyPI](https://pypi.org/project/xgboost/3.5.0/) — 21 December 2026.
- [Uvicorn 0.58.0 on PyPI](https://pypi.org/project/uvicorn/0.58.0/) — 16 December 2026.
- [Ruff 0.17.8 on PyPI](https://pypi.org/project/ruff/0.17.8/) — 17 December 2026.
- [Julia 1.13.5 official download page](https://julialang.org/downloads/) — 10 December 2026.
- [Rust 1.101.0 announcement](https://blog.rust-lang.org/2026/12/24/Rust-1.101.0/) — 24 December 2026.
- [GCC C++ standards support](https://gcc.gnu.org/projects/cxx-status.html) — C++26 implementation status and experimental support notes.
- [Clang C++ standards support](https://clang.llvm.org/cxx_status) — current implementation status.
- [LightGBM releases](https://github.com/lightgbm-org/LightGBM/releases).
- [Polars releases](https://github.com/pola-rs/polars/releases).
- [DuckDB releases](https://github.com/duckdb/duckdb/releases).
- [Apache Arrow releases](https://arrow.apache.org/release/).
- [SHAP releases](https://github.com/shap/shap/releases).
- [Optuna releases](https://github.com/optuna/optuna/releases).
