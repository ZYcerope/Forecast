# Forecast Update Julia audit layer

ForecastUpdateAudit is an independent verification package for selected metric and temporal-boundary contracts. It does not train LightGBM or XGBoost and does not replace the Python package.

The existing TimberAudit implementation is retained as an internal compatibility module and re-exported by ForecastUpdateAudit.

| File | Purpose |
|---|---|
| Project.toml | Julia package metadata and test environment |
| src/ForecastUpdateAudit.jl | Canonical package module and exports |
| src/TimberAudit.jl | Historical numerical implementation |
| test/runtests.jl | Metric denominator, input boundary and fold checks |

CI uses Julia 1.13.5.

    julia --project=native/julia -e 'using Pkg; Pkg.test()'

Julia ranges are one-based and inclusive. Boundary metadata is included so tests can compare it with Python zero-based, end-exclusive split positions.
