"""Demonstrate data contracts, nested feature builders, drift checks, and config hashes."""
from __future__ import annotations
import json
from pathlib import Path
from timber.data import make_series
from timber.data.features import add_lag_features, build_features
from timber.diagnostics import population_stability_index
from timber.experiments import load_profile

def main() -> None:
    frame = make_series(rows=900, seed=20261224)
    calendar = build_features(frame)
    lagged = add_lag_features(frame, lags=(1, 7), rolling_windows=(7,))
    profile = load_profile(Path("configs/experiments/lightgbm_baseline.json"))
    split = len(frame) // 2
    drift = population_stability_index(frame["target"].iloc[:split], frame["target"].iloc[split:])
    print(json.dumps({
        "calendar_columns": list(calendar.columns),
        "lag_columns": [name for name in lagged if "lag_" in name or "rolling_" in name],
        "experiment": profile.name,
        "config_sha256": profile.digest,
        "synthetic_target_psi": drift,
    }, indent=2))

if __name__ == "__main__":
    main()
