# Forecast Update Julia package source

ForecastUpdateAudit.jl is the canonical Julia package module. TimberAudit.jl remains as a dependency-light internal compatibility module and provides the independent metric and temporal fold implementation.

Keep this directory free from Python, LightGBM, XGBoost and external data dependencies. Julia provides an independent conformance check, not a second model-training stack.
