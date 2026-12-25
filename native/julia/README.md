# Forecast Update Julia audit layer

ForecastUpdateAudit independently checks selected metric arithmetic and chronological split boundaries. It does not train estimators or replace the Python runtime.

CI uses Julia 1.13.5.

    julia --project=native/julia -e 'using Pkg; Pkg.test()'

Julia ranges are one-based and inclusive. Tests assert the corresponding zero-based, end-exclusive boundary metadata used by the Python contract.
