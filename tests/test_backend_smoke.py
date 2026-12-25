import pytest

from timber.data import make_series
from timber.training import evaluate


def test_both_installed_boosters_complete_a_small_real_temporal_run():
    pytest.importorskip("lightgbm")
    pytest.importorskip("xgboost")
    frame = make_series(rows=720, seed=20261224)
    report = evaluate(
        frame=frame,
        n_splits=2,
        test_size=20,
        gap=7,
        min_train_size=300,
        holdout_size=30,
        n_estimators=8,
        n_jobs=1,
        seasonal_period=7,
    )
    assert set(report["models"]) == {"lightgbm", "xgboost"}
    assert report["validation"]["holdout_size"] == 30
    assert len(report["models"]["lightgbm"]["fold_metrics"]) == 2
    assert len(report["models"]["xgboost"]["fold_metrics"]) == 2
    assert report["holdout"]["metrics"]["rows"] == 30
    assert report["champion"] in report["models"]
    assert report["dataset"]["sha256"]
    assert report["holdout"]["prediction_interval"]["calibration_rows"] == 40
    assert len(report["holdout"]["predictions"]["point"]) == 30
    assert report["holdout"]["feature_importance"]["status"] == "available"
