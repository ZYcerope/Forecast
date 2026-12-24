# Julia numerical audit layer

Julia is an independent verification language for numerical parity checks. It does not train LightGBM or XGBoost and does not replace the Python package.

| File | Purpose |
|---|---|
| Project.toml | Minimal Julia package and test environment |
| src/TimberAudit.jl | MAE, RMSE, zero-safe MAPE, and expanding-window boundaries |
| test/runtests.jl | Metric parity and fold boundary tests |

The implementation uses Julia standard libraries only. Run it with Julia 1.13 or newer:

    julia --project=native/julia -e 'using Pkg; Pkg.test()'

Julia's ranges are one-based and inclusive. The returned boundary fields are included so a test harness can compare them with Python's zero-based, end-exclusive split indices.
