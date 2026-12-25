import sys
from types import SimpleNamespace
from timber.training import evaluate

class FakeRegressor:
    def __init__(self,**kwargs):
        self.params=kwargs
        self.mean=0.0
    def get_params(self):
        return self.params
    def fit(self,x,y):
        self.mean=float(sum(y)/len(y))
        return self
    def predict(self,x):
        return [self.mean for _ in range(len(x))]

def test_training_keeps_holdout_out_of_cv_and_evaluates_once(monkeypatch):
    monkeypatch.setitem(sys.modules,"lightgbm",SimpleNamespace(LGBMRegressor=FakeRegressor))
    monkeypatch.setitem(sys.modules,"xgboost",SimpleNamespace(XGBRegressor=FakeRegressor))
    report=evaluate(seed=31)
    assert len(report["folds"])==8
    assert report["folds"][-1]["test_end"]==report["holdout"]["development_end"]
    assert report["holdout"]["holdout_start"]-report["holdout"]["development_end"]==14
    assert report["holdout"]["status"]=="evaluated_once_after_cv_selection"
    assert report["champion"] in {"lightgbm","xgboost"}
    assert report["holdout"]["metrics"]["rows"]==180
    expected = {"trend", "weekly_sin", "annual_sin", "promotion", "temperature", "regime"}
    assert expected <= set(report["feature_columns"])
    assert "calendar__day_of_week" in report["feature_columns"]
    assert set(report["baselines"]) == {"last_value", "seasonal_naive_7"}
    assert report["models"]["lightgbm"]["timing"]["fit"]["runs"] == 8
    assert report["models"]["xgboost"]["timing"]["predict"]["runs"] == 8
    assert report["holdout"]["timing"]["fit_seconds"] >= 0
    assert report["holdout"]["timing"]["predict_seconds"] >= 0
    assert report["benchmark_schema_version"] == 3
    interval = report["holdout"]["prediction_interval"]
    assert interval["method"] == "expanding_window_out_of_fold_absolute_error"
    assert interval["calibration_rows"] == 8 * 90
    assert interval["empirical_metrics"]["rows"] == 180
    assert len(report["holdout"]["predictions"]["lower"]) == 180
    assert report["holdout"]["residual_diagnostics"]["residual_std"] >= 0
    assert report["feature_drift"]["scores"]
    assert len(report["configuration_sha256"]) == 64
    assert report["holdout"]["feature_importance"]["status"] == "unavailable"
