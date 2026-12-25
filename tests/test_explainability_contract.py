import numpy as np
import pandas as pd
import pytest

from forecast_update.explainability import (
    tree_attribution_summary,
    tree_feature_importance_summary,
)


class FakeTree:
    feature_importances_ = np.asarray([0.25, 0.75])


class FakeLightGBM:
    def __init__(self):
        self.booster_ = self

    def feature_importance(self, importance_type):
        assert importance_type == "gain"
        return np.asarray([2.0, 8.0])


class SimpleModel:
    feature_importances_ = np.asarray([0.5, 0.5])


def test_feature_importance_uses_model_metadata_and_stable_names():
    frame = pd.DataFrame({"first": [1.0, 2.0], "second": [3.0, 4.0]})
    result = tree_feature_importance_summary(FakeTree(), frame)
    assert result["feature"].tolist() == ["second", "first"]
    assert result["importance"].tolist() == [0.75, 0.25]


def test_lightgbm_uses_native_gain_importance():
    frame = pd.DataFrame({"first": [1.0], "second": [2.0]})
    result = tree_feature_importance_summary(FakeLightGBM(), frame)
    assert result["feature"].tolist() == ["second", "first"]
    assert result["importance"].tolist() == [8.0, 2.0]


def test_legacy_function_name_is_a_clear_compatibility_alias():
    frame = pd.DataFrame({"first": [1.0], "second": [2.0]})
    result = tree_attribution_summary(FakeTree(), frame)
    assert list(result.columns) == ["feature", "importance"]


def test_importance_rejects_bad_feature_shapes_and_model_width():
    with pytest.raises(ValueError, match="two-dimensional"):
        tree_feature_importance_summary(FakeTree(), [1.0, 2.0])
    with pytest.raises(ValueError, match="does not match"):
        tree_feature_importance_summary(SimpleModel(), pd.DataFrame({"only_one": [1.0]}))


def test_importance_rejects_non_finite_features():
    with pytest.raises(ValueError, match="finite"):
        tree_feature_importance_summary(FakeTree(), np.asarray([[1.0, np.nan]]))
