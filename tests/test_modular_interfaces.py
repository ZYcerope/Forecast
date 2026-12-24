from __future__ import annotations
import numpy as np
import pandas as pd
import pytest
from timber.artifacts import verify_manifest, write_manifest
from timber.data import make_series, validate_frame
from timber.data.loaders import read_csv_frame
from timber.diagnostics import population_stability_index, residual_summary
from timber.evaluation import expanding_window_folds, regression_metrics
from timber.experiments import load_profile
from timber.data import add_lag_features, build_features
from timber.features import add_lag_features as compatibility_lag_features
from timber.features import build_features as compatibility_calendar_features
from timber.data.features import add_lag_features as nested_lag_features
from timber.data.features import build_features as nested_calendar_features

def test_public_data_package_keeps_stable_imports_and_contracts():
    frame = make_series(rows=720, seed=21)
    validate_frame(frame)
    assert len(frame) == 720
    with pytest.raises(ValueError, match="chronological"):
        validate_frame(frame.iloc[::-1])

def test_csv_loader_normalises_named_columns_and_checks_dates(tmp_path):
    source = tmp_path / "daily.csv"
    source.write_text(
        "timestamp,observed\n2026-01-01,1.0\n2026-01-02,2.0\n",
        encoding="utf-8",
    )
    frame = read_csv_frame(source, date_column="timestamp", target_column="observed")
    assert list(frame.columns) == ["date", "target"]
    assert pd.api.types.is_datetime64_any_dtype(frame["date"])

def test_calendar_and_lag_features_do_not_include_current_target():
    frame = make_series(rows=720, seed=23)
    calendar = build_features(frame)
    lagged = add_lag_features(frame, lags=(1,), rolling_windows=(7,))
    assert "target" not in calendar
    assert pd.isna(lagged["target_lag_1"].iloc[0])
    assert lagged["target_lag_1"].iloc[1] == frame["target"].iloc[0]
    assert lagged["target_rolling_mean_7"].iloc[7] == pytest.approx(
        frame["target"].iloc[:7].mean()
    )
    assert lagged["target_rolling_mean_7"].iloc[7] != pytest.approx(frame["target"].iloc[7])

def test_psi_and_residual_summary_report_distinct_error_signals():
    reference = np.linspace(0, 1, 500)
    current = np.linspace(1, 2, 500)
    assert population_stability_index(reference, reference, bins=10) == pytest.approx(0.0)
    assert population_stability_index(reference, current, bins=10) > 0.5
    report = residual_summary([1, 2, 4], [2, 1, 5])
    assert report["mae"] == pytest.approx(1.0)
    assert report["bias"] == pytest.approx(1 / 3)
    assert report["rows"] == 3

def test_artifact_manifest_detects_changed_file(tmp_path):
    artifact = tmp_path / "model.bin"
    artifact.write_bytes(b"stable-artifact")
    manifest = write_manifest(tmp_path, ["model.bin"], metadata={"run_id": "demo-1"})
    assert verify_manifest(manifest)["valid"] is True
    artifact.write_bytes(b"modified-artifact")
    checked = verify_manifest(manifest)
    assert checked["valid"] is False
    assert checked["failures"][0]["reason"] == "size_mismatch"

def test_experiment_registry_hashes_validated_temporal_profiles():
    profile = load_profile("configs/experiments/lightgbm_temporal_search.json")
    assert profile.model == "lightgbm"
    assert profile.validation["gap"] == 14
    assert len(profile.digest) == 64
    assert regression_metrics([1, 2], [1, 3])["mae"] == pytest.approx(0.5)
    folds = expanding_window_folds(1000, n_splits=3, test_size=90, gap=14, min_train_size=540)
    assert len(folds) == 3
    assert folds[0].test_end - folds[0].test_start == 90

def test_feature_implementations_are_nested_under_data_and_legacy_path_reexports():
    assert nested_lag_features is add_lag_features is compatibility_lag_features
    assert nested_calendar_features is build_features is compatibility_calendar_features
