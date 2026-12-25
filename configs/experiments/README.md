# Forecast Update experiment profiles

Experiment profiles are JSON documents loaded through timber.experiments.registry.load_profile. A profile contains a human-readable name, supported model family, expanding-window validation geometry and optional parameter records.

| Profile | Purpose |
|---|---|
| forecast-update-lightgbm.json | Deterministic LightGBM baseline configuration |
| forecast-update-xgboost.json | Deterministic XGBoost baseline configuration |

The registry checks required fields, model family and temporal split values, then calculates a SHA-256 digest over canonical JSON. The digest changes when any profile field changes.

Profiles are specifications and are not applied automatically by the default CLI. A caller must deliberately pass the resolved values into a benchmark run. Never place credentials or local file paths in a profile.
