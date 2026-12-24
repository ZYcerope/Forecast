import sys
from types import SimpleNamespace

from timber.training import evaluate


class FakeRegressor:
    fit_calls = 0

    def __init__(self, **kwargs):
        self.params = kwargs
        self.mean = 0.0

    def get_params(self):
        return self.params

    def fit(self, x, y):
        type(self).fit_calls += 1
        self.mean = float(sum(y) / len(y))
        return self

    def predict(self, x):
        return [self.mean for _ in range(len(x))]


def _install_fake_models(monkeypatch):
    FakeRegressor.fit_calls = 0
    monkeypatch.setitem(sys.modules, "lightgbm", SimpleNamespace(LGBMRegressor=FakeRegressor))
    monkeypatch.setitem(sys.modules, "xgboost", SimpleNamespace(XGBRegressor=FakeRegressor))


def test_training_keeps_holdout_out_of_cv_and_evaluates_once(monkeypatch):
    _install_fake_models(monkeypatch)
    report = evaluate(seed=31)
    assert len(report["validation"]["folds"]) == 8
    assert report["validation"]["folds"][-1]["test_end"] == report["validation"]["development_end"]
    assert report["holdout"]["holdout_start"] - report["holdout"]["development_end"] == 14
    assert report["holdout"]["status"] == "evaluated_once_after_cv_selection"
    assert report["champion"]["model"] in {"lightgbm", "xgboost"}
    assert report["holdout"]["metrics"]["rows"] == 180
    assert report["features"]["target_excluded"] is True
    assert all(name in report["features"]["columns"] for name in ("trend", "temperature"))


def test_benchmark_repeats_development_cv_but_keeps_one_holdout(monkeypatch):
    _install_fake_models(monkeypatch)
    report = evaluate(seed=41, models=("lightgbm",), benchmark_repeats=2)
    result = report["models"]["lightgbm"]
    assert len(result["repetitions"]) == 2
    assert result["benchmark_repeats"] == 2
    assert result["fit_seconds_median"] >= 0
    assert result["fit_seconds_iqr"] >= 0
    assert report["holdout"]["status"] == "evaluated_once_after_cv_selection"
    # 8 folds x 2 CV repetitions, followed by exactly one final model fit.
    assert FakeRegressor.fit_calls == 17
