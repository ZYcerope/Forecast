# Julia numerical audit layer

Julia is an independent verification language for metric and temporal-boundary parity. It does not train LightGBM or XGBoost and does not replace the Python package.

| File | Purpose |
|---|---|
| Project.toml | Minimal Julia package and test environment |
| src/TimberAudit.jl | Legacy audit module with MAE, RMSE, MAPE, WAPE, sMAPE, and expanding-window boundaries |
| test/runtests.jl | Metric denominator and fold boundary tests |

The module name is retained during the 0.2.x compatibility migration. The implementation uses Julia standard libraries only. CI runs with Julia 1.13.5.

    julia --project=native/julia -e 'using Pkg; Pkg.test()'

Julia ranges are one-based and inclusive. Boundary metadata is included so tests can compare it with Python's zero-based, end-exclusive split positions.
