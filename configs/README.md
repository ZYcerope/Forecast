# Forecast Update configuration catalogue

Configuration files describe reproducible experiment inputs. Keep model parameters, temporal validation geometry, runtime budgets and evidence policy declarative. Validate experiment profiles through the registry before using them.

| File | Purpose |
|---|---|
| default.json | Project version, standard fold geometry, metrics and evidence policy |
| experiments/forecast-update-lightgbm.json | LightGBM baseline profile |
| experiments/forecast-update-xgboost.json | XGBoost baseline profile |
| experiments/README.md | Profile schema and compatibility notes |

Do not store secrets, local absolute paths, user data, generated artifacts or machine-specific cache locations in this directory. A configuration digest identifies its canonical JSON content; it is not a digital signature.
