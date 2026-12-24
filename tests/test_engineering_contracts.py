from __future__ import annotations

import json

import numpy as np
import pandas as pd
import pytest

from timber.config import validate_config
from timber.data import make_series
from timber.data.features import build_features
from timber.experiments import load_profile
from timber.metrics import regression_metrics
from timber.validation import Fold, chronological_holdout, expanding_window_folds


def test_feature_builder_retains_available_numeric_predictors():
    frame = make_series(rows=720, seed=27)
    features = build_features(frame)
    for column in ("trend", "weekly_sin", "annual_sin", "promotion", "temperature", "regime"):
        assert column in features
    assert "target" not in features
    assert "date" not in features
    assert features.index.equals(frame.index)
    assert "day_of_week_sin" in features
    assert "month_cos" in features


def test_feature_builder_rejects_generated_name_collision():
    frame = make_series(rows=720, seed=28)
    frame["month"] = 1
    with pytest.raises(ValueError, match="collide"):
        build_features(frame)


@pytest.mark.parametrize("epsilon", [float("nan"), float("inf"), -1.0, True])
def test_metrics_reject_invalid_epsilon(epsilon):
    with pytest.raises(ValueError, match="epsilon"):
        regression_metrics([1.0, 2.0], [1.0, 2.0], epsilon=epsilon)


def test_metrics_reject_wrong_shapes_and_overflow():
    with pytest.raises(ValueError, match="one-dimensional"):
        regression_metrics([[1.0, 2.0]], [[1.0, 2.0]])
    with pytest.raises(ValueError, match="equal length"):
        regression_metrics([1.0, 2.0], [1.0])
    with pytest.raises(ValueError, match="overflowed"):
        regression_metrics([1e308], [-1e308])


def test_metrics_make_zero_target_policy_explicit():
    result = regression_metrics([0.0, 2.0, 4.0], [5.0, 3.0, 3.0])
    assert result["mape_rows"] == 2
    assert result["mape_pct"] == pytest.approx(37.5)
    no_denominator = regression_metrics([0.0, 0.0], [1.0, 2.0])
    assert no_denominator["mape_pct"] is None
    assert no_denominator["mape_rows"] == 0


def test_fold_contract_rejects_non_integer_and_invalid_boundaries():
    with pytest.raises(ValueError, match="integer"):
        expanding_window_folds(1000, n_splits=True)
    with pytest.raises(ValueError, match="integer"):
        expanding_window_folds(1000, test_size=40.5)
    with pytest.raises(ValueError, match="test_start"):
        Fold(number=1, train_end=10, test_start=9, test_end=20)


def test_holdout_capacity_and_embargo_boundaries():
    with pytest.raises(ValueError, match="at least"):
        chronological_holdout(100, holdout_size=90, gap=14)
    development_end, holdout_start = chronological_holdout(2184)
    assert holdout_start - development_end == 14
    assert 2184 - holdout_start == 180


def test_config_rejects_unknown_and_boolean_values():
    with pytest.raises(ValueError, match="unknown"):
        validate_config({"surprise": 1})
    with pytest.raises(ValueError, match="n_splits"):
        validate_config({"n_splits": True})
    with pytest.raises(ValueError, match="at least"):
        validate_config({"holdout_size": 1000}, rows=1000)


def test_registry_loads_both_current_and_legacy_profile_shapes():
    baseline = load_profile("configs/experiments/lightgbm_baseline.json")
    search = load_profile("configs/experiments/lightgbm_temporal_search.json")
    assert baseline.model == search.model == "lightgbm"
    assert baseline.validation["n_splits"] == 8
    assert search.validation["n_splits"] == 5
    assert baseline.validation["strategy"] == "expanding_window"
    assert len(baseline.digest) == 64


def test_registry_rejects_duplicate_keys_and_non_standard_constants(tmp_path):
    duplicate = tmp_path / "duplicate.json"
    duplicate.write_text(
        '{"model":"lightgbm","model":"xgboost","validation":{}}',
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="duplicate JSON key"):
        load_profile(duplicate)
    invalid = tmp_path / "nan.json"
    invalid.write_text(
        '{"model":"lightgbm","validation":{},"parameters":{"rate":NaN}}',
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="constant"):
        load_profile(invalid)
