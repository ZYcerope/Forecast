# Native component contract

## Runtime boundary

Python is the canonical application runtime for data ingestion, feature generation, LightGBM/XGBoost training, experiment orchestration, APIs, and reports. Rust, C++20, and Julia are small reference implementations. They do not duplicate the tree trainers.

| Language | Implementation | Contract |
|---|---|---|
| Python | Canonical data, metrics, folds, models | Authoritative behaviour |
| Rust | Native metric and fold reference | Same zero-safe MAPE and half-open boundary semantics |
| C++20 | Native metric and fold reference | Same zero-safe MAPE and half-open boundary semantics |
| Julia | Independent numerical audit | MAE/RMSE/MAPE denominator and fold range verification |

## Shared metric contract

- Inputs must be one-dimensional, non-empty, equal length, and finite.
- Epsilon must be finite and non-negative.
- MAE and RMSE use all rows.
- MAPE includes only rows where absolute actual value is greater than epsilon.
- MAPE is reported in percentage points.
- If no denominator rows remain, MAPE is undefined (null, None, or missing) and the denominator count is zero.
- Arithmetic overflow is an error, not an infinite score.

## Shared temporal contract

Fold values are reported as zero-based, end-exclusive boundaries. For a fold:
- training is [0, train_end);
- embargo is [train_end, test_start);
- validation is [test_start, test_end).

Native array/range APIs may use language-specific indexing internally, but their named boundary fields must match the Python contract. Julia's UnitRange is one-based and inclusive, so its named boundary fields are deliberately separate from its actual Julia ranges.

## Promotion gate

A native routine is not a production optimisation merely because it compiles. Before replacing any Python path, require:
1. Contract parity on the same fixtures and tolerances.
2. Negative tests for malformed inputs, zero targets, NaN/Infinity, and overflow.
3. Profiling on pinned hardware with at least five repetitions.
4. A documented end-to-end benefit, not only a microbenchmark win.
5. A stable fallback to the Python implementation.
6. Review of compiler, runtime, memory-safety, and dependency updates.

Rust and C++ are optional for Python-only users. CI runs their reference tests independently so native failures remain isolated from Python packaging.
