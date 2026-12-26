import numpy as np
import pandas as pd
import pytest

from forecast_update.data import make_series
from forecast_update.forecasting import backtest_forecaster, fit_forecaster


def test_forecaster_predicts_future_dates_and_emits_calibrated_bounds():
    frame = make_series(rows=720, seed=41)
    model = fit_forecaster(
        frame.iloc[:660],
        lags=(1, 7),
        rolling_windows=(7,),
        calibration_size=36,
        n_estimators=16,
        n_jobs=1,
    )
    result = model.forecast(14)
    assert len(result) == 14
    assert result["date"].iloc[0] == frame["date"].iloc[660]
    assert result["date"].iloc[-1] == frame["date"].iloc[673]
    assert np.isfinite(result["prediction"]).all()
    assert np.isfinite(result[["lower", "upper"]].to_numpy()).all()
    assert (result["lower"] <= result["prediction"]).all()
    assert (result["upper"] >= result["prediction"]).all()
    assert model.fit_metadata["calibration_rows"] == 36


def test_exogenous_features_require_future_values_with_matching_dates():
    frame = make_series(rows=720, seed=42)
    training = frame.iloc[:680]
    model = fit_forecaster(
        training,
        feature_columns=("promotion", "temperature"),
        lags=(1, 7),
        rolling_windows=(7,),
        calibration_size=28,
        n_estimators=12,
        n_jobs=1,
    )
    with pytest.raises(ValueError, match="future_features are required"):
        model.forecast(10)
    future = frame.iloc[680:690][["date", "promotion", "temperature"]]
    result = model.forecast(10, future_features=future)
    assert len(result) == 10
    invalid = future.copy()
    invalid.loc[invalid.index[0], "date"] = pd.Timestamp("2040-01-01")
    with pytest.raises(ValueError, match="exactly match"):
        model.forecast(10, future_features=invalid)


def test_native_model_artifact_round_trip_and_integrity(tmp_path):
    frame = make_series(rows=720, seed=43)
    model = fit_forecaster(
        frame.iloc[:680],
        lags=(1, 7),
        rolling_windows=(7,),
        calibration_size=24,
        n_estimators=12,
        n_jobs=1,
    )
    before = model.forecast(10)
    artifact = model.save(tmp_path / "model")
    restored = type(model).load(artifact)
    after = restored.forecast(10)
    np.testing.assert_allclose(before["prediction"], after["prediction"], rtol=1e-10, atol=1e-10)
    with pytest.raises(FileExistsError):
        model.save(artifact)
    model_file = artifact / "model.txt"
    model_file.write_bytes(model_file.read_bytes() + b"tamper")
    with pytest.raises(ValueError, match="checksum"):
        type(model).load(artifact)


def test_backtest_scores_model_against_two_baselines_and_by_horizon():
    frame = make_series(rows=720, seed=44)
    report = backtest_forecaster(
        frame,
        horizon=12,
        n_splits=2,
        gap=3,
        min_train_size=300,
        lags=(1, 7),
        rolling_windows=(7,),
        n_estimators=12,
        n_jobs=1,
    )
    assert len(report["folds"]) == 2
    assert set(report["summary"]) == {"model", "last_value", "seasonal_naive"}
    assert len(report["horizon_error_profile"]) == 12
    assert all(item["mae"] >= 0 for item in report["horizon_error_profile"])


def test_forecaster_rejects_irregular_dates_and_invalid_training_values():
    frame = make_series(rows=720, seed=45)
    irregular = frame.copy()
    irregular.loc[100, "date"] = irregular.loc[100, "date"] + pd.Timedelta(hours=1)
    with pytest.raises(ValueError, match="regular frequency"):
        fit_forecaster(irregular, calibration_size=0, n_estimators=4, n_jobs=1)
    invalid = frame.copy()
    invalid.loc[20, "target"] = np.inf
    with pytest.raises(ValueError, match="finite"):
        fit_forecaster(invalid, calibration_size=0, n_estimators=4, n_jobs=1)


def test_forecaster_accepts_explicit_frequency_for_small_history():
    frame = make_series(rows=720, seed=46).iloc[:30]
    model = fit_forecaster(
        frame,
        frequency="D",
        calibration_size=0,
        lags=(1, 3),
        rolling_windows=(3,),
        n_estimators=4,
        n_jobs=1,
    )
    assert len(model.forecast(2)) == 2


def test_forecaster_rejects_invalid_horizon_and_window_contracts():
    frame = make_series(rows=720, seed=47)
    model = fit_forecaster(
        frame,
        calibration_size=0,
        lags=(1, 7),
        rolling_windows=(7,),
        n_estimators=4,
        n_jobs=1,
    )
    with pytest.raises(ValueError, match="horizon"):
        model.forecast(0)
    with pytest.raises(ValueError, match="horizon"):
        model.forecast(10001)
    with pytest.raises(ValueError, match="positive integers"):
        fit_forecaster(frame, lags=(0, 1), calibration_size=0, n_estimators=4, n_jobs=1)



def test_xgboost_native_artifact_round_trip(tmp_path):
    pytest.importorskip("xgboost")
    from forecast_update.forecasting import ForecastingModel

    frame = make_series(rows=720, seed=48)
    model = fit_forecaster(
        frame.iloc[:680],
        model="xgboost",
        calibration_size=24,
        lags=(1, 7),
        rolling_windows=(7,),
        n_estimators=8,
        n_jobs=1,
    )
    expected = model.forecast(8)
    artifact = model.save(tmp_path / "xgboost-model")
    restored = ForecastingModel.load(artifact)
    actual = restored.forecast(8)
    np.testing.assert_allclose(
        expected["prediction"],
        actual["prediction"],
        rtol=1e-6,
        atol=1e-6,
    )


def test_forecaster_supports_lag_only_features_and_rejects_bad_parameters():
    frame = make_series(rows=720, seed=49)
    model = fit_forecaster(
        frame.iloc[:680],
        lags=(1, 7),
        rolling_windows=(),
        calibration_size=0,
        n_estimators=8,
        n_jobs=1,
    )
    assert len(model.forecast(3)) == 3
    with pytest.raises(ValueError, match="cannot override"):
        fit_forecaster(
            frame,
            calibration_size=0,
            n_estimators=4,
            n_jobs=1,
            model_params={"n_jobs": 8},
        )
    with pytest.raises(ValueError, match="interval_alpha"):
        fit_forecaster(
            frame,
            calibration_size=0,
            n_estimators=4,
            n_jobs=1,
            interval_alpha=float("nan"),
        )



def test_forecaster_rejects_source_columns_that_collide_with_derived_features():
    frame = make_series(rows=720, seed=52)
    frame["calendar__weekday_sin"] = 0.5
    with pytest.raises(ValueError, match="source columns collide"):
        fit_forecaster(
            frame,
            feature_columns=("calendar__weekday_sin",),
            calibration_size=0,
            n_estimators=4,
            n_jobs=1,
        )


def test_forecaster_rejects_boolean_and_duplicate_lag_contracts():
    frame = make_series(rows=720, seed=53)
    for invalid in ((True,), (1, 1), (0, 1), (1.5,)):
        with pytest.raises(ValueError, match="positive integers|duplicates"):
            fit_forecaster(
                frame,
                lags=invalid,
                calibration_size=0,
                n_estimators=4,
                n_jobs=1,
            )
    with pytest.raises(ValueError, match="at least one lag"):
        fit_forecaster(
            frame,
            lags=(),
            rolling_windows=(),
            calibration_size=0,
            n_estimators=4,
            n_jobs=1,
        )



def test_forecaster_rejects_invalid_training_contracts():
    frame = make_series(rows=720, seed=54)
    with pytest.raises(TypeError):
        fit_forecaster(None, calibration_size=0)
    with pytest.raises(ValueError, match="target columns"):
        fit_forecaster(frame.drop(columns=["target"]), calibration_size=0)
    duplicate = frame.copy()
    duplicate.loc[5, "date"] = duplicate.loc[4, "date"]
    with pytest.raises(ValueError, match="unique"):
        fit_forecaster(duplicate, calibration_size=0)
    invalid_feature = frame.copy()
    invalid_feature.loc[10, "temperature"] = np.inf
    with pytest.raises(ValueError, match="finite"):
        fit_forecaster(
            invalid_feature,
            feature_columns=("temperature",),
            calibration_size=0,
        )
    with pytest.raises(ValueError, match="regular frequency"):
        fit_forecaster(frame, frequency="2D", calibration_size=0)
    with pytest.raises(ValueError, match="model must be"):
        fit_forecaster(frame, model="unsupported", calibration_size=0, n_estimators=4)
    with pytest.raises(ValueError, match="cannot override"):
        fit_forecaster(
            frame,
            calibration_size=0,
            n_estimators=4,
            n_jobs=1,
            model_params={"n_jobs": 2},
        )
    with pytest.raises(ValueError, match="n_estimators"):
        fit_forecaster(frame, calibration_size=0, n_estimators=0)
    with pytest.raises(ValueError, match="random_state"):
        fit_forecaster(frame, calibration_size=0, random_state=True)


def test_forecaster_rejects_malformed_future_feature_frames():
    frame = make_series(rows=720, seed=55)
    model = fit_forecaster(
        frame.iloc[:680],
        feature_columns=("promotion",),
        calibration_size=0,
        n_estimators=4,
        n_jobs=1,
    )
    expected_dates = frame.iloc[680:685][["date", "promotion"]]
    with pytest.raises(ValueError, match="exactly"):
        model.forecast(5, future_features=expected_dates.iloc[:4])
    wrong_columns = pd.DataFrame(
        {"date": expected_dates["date"], "other": expected_dates["promotion"]}
    )
    with pytest.raises(ValueError, match="exactly"):
        model.forecast(5, future_features=wrong_columns)
    invalid_values = expected_dates.copy()
    invalid_values.loc[invalid_values.index[0], "promotion"] = np.inf
    with pytest.raises(ValueError, match="finite numeric"):
        model.forecast(5, future_features=invalid_values)
    duplicated = pd.concat(
        [expected_dates, expected_dates[["promotion"]]],
        axis=1,
    )
    with pytest.raises(ValueError, match="unique"):
        model.forecast(5, future_features=duplicated)
    with pytest.raises(TypeError, match="pandas DataFrame"):
        model.forecast(5, future_features=[{"date": "2022-01-01", "promotion": 1}])


def test_forecaster_artifact_loader_rejects_invalid_manifests(tmp_path):
    frame = make_series(rows=720, seed=56)
    model = fit_forecaster(
        frame,
        calibration_size=0,
        n_estimators=4,
        n_jobs=1,
    )
    artifact = model.save(tmp_path / "manifest-model")
    manifest_path = artifact / "manifest.json"
    original = manifest_path.read_text(encoding="utf-8")
    import json

    payload = json.loads(original)
    payload["format_version"] = 99
    manifest_path.write_text(json.dumps(payload), encoding="utf-8")
    with pytest.raises(ValueError, match="unsupported"):
        type(model).load(artifact)
    payload["format_version"] = 1
    payload["model"] = "unsupported"
    manifest_path.write_text(json.dumps(payload), encoding="utf-8")
    with pytest.raises(ValueError, match="unsupported model"):
        type(model).load(artifact)
    payload["model"] = "lightgbm"
    payload["model_file"] = "model.txt"
    manifest_path.write_text(json.dumps(payload), encoding="utf-8")
    (artifact / "model.txt").unlink()
    with pytest.raises(ValueError, match="missing or unsafe"):
        type(model).load(artifact)


def test_backtest_rejects_invalid_split_and_horizon_parameters():
    frame = make_series(rows=720, seed=57)
    with pytest.raises(ValueError, match="horizon"):
        backtest_forecaster(frame, horizon=0)
    with pytest.raises(ValueError, match="n_splits"):
        backtest_forecaster(frame, n_splits=1)
    with pytest.raises(ValueError, match="gap"):
        backtest_forecaster(frame, gap=-1)
    with pytest.raises(ValueError, match="seasonal_period"):
        backtest_forecaster(frame, seasonal_period=10000)
    with pytest.raises(ValueError, match="insufficient observations"):
        backtest_forecaster(frame.iloc[:200], horizon=60, n_splits=4)
