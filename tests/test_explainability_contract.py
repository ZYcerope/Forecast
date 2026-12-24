from types import SimpleNamespace

import numpy as np
import pandas as pd

from timber.explainability import tree_attribution_summary


def test_shap_multioutput_row_feature_output_layout(monkeypatch):
    values = np.arange(3 * 2 * 4, dtype=float).reshape(3, 2, 4)

    class Explainer:
        def __init__(self, model):
            self.model = model

        def __call__(self, sample):
            return SimpleNamespace(values=values[: len(sample)])

    monkeypatch.setitem(
        __import__("sys").modules,
        "shap",
        SimpleNamespace(TreeExplainer=Explainer),
    )
    frame = pd.DataFrame({"first": [1.0, 2.0, 3.0], "second": [2.0, 4.0, 6.0]})
    result = tree_attribution_summary(object(), frame)
    expected = np.mean(np.abs(values), axis=(0, 2))
    assert result["feature"].tolist() == ["first", "second"] or set(result["feature"]) == {"first", "second"}
    actual = result.set_index("feature")["mean_abs_shap"]
    assert actual["first"] == expected[0]
    assert actual["second"] == expected[1]


def test_shap_legacy_output_feature_row_layout(monkeypatch):
    values = np.arange(2 * 3 * 2, dtype=float).reshape(2, 3, 2)

    class Explainer:
        def __init__(self, model):
            self.model = model

        def __call__(self, sample):
            return SimpleNamespace(values=values)

    monkeypatch.setitem(
        __import__("sys").modules,
        "shap",
        SimpleNamespace(TreeExplainer=Explainer),
    )
    frame = pd.DataFrame({"first": [1.0, 2.0, 3.0], "second": [2.0, 4.0, 6.0]})
    result = tree_attribution_summary(object(), frame)
    expected = np.mean(np.abs(values), axis=(0, 1))
    actual = result.set_index("feature")["mean_abs_shap"]
    assert actual["first"] == expected[0]
    assert actual["second"] == expected[1]
