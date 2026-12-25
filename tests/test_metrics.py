import math

import numpy as np
import pytest

from timber.metrics import regression_metrics


def test_regression_metrics_cover_absolute_and_percentage_errors():
    result = regression_metrics(
        [10.0, 20.0, 0.0],
        [12.0, 18.0, 5.0],
        y_train=[10.0, 20.0, 15.0, 30.0],
        seasonal_period=1,
    )
    assert result["mae"] == pytest.approx(3.0)
    assert result["rmse"] == pytest.approx(math.sqrt(11.0))
    assert result["mape_pct"] == pytest.approx(15.0)
    assert result["mape_rows"] == 2
    assert result["wape_pct"] == pytest.approx(30.0)
    expected_smape = np.mean([200 * 2 / 22, 200 * 2 / 38, 200 * 5 / 5])
    assert result["smape_pct"] == pytest.approx(expected_smape)
    assert result["smape_rows"] == 3
    assert result["mase_scale"] == pytest.approx(10.0)
    assert result["mase"] == pytest.approx(0.3)
    assert result["rows"] == 3


def test_percentage_metrics_are_undefined_when_denominators_are_zero():
    result = regression_metrics([0.0, 0.0], [0.0, 0.0], y_train=[5.0, 5.0])
    assert result["mape_pct"] is None
    assert result["wape_pct"] is None
    assert result["smape_pct"] is None
    assert result["mase"] is None
    assert result["mape_rows"] == 0
    assert result["smape_rows"] == 0


@pytest.mark.parametrize("epsilon", [-1.0, float("nan"), float("inf"), True])
def test_metrics_reject_invalid_epsilon(epsilon):
    with pytest.raises(ValueError):
        regression_metrics([1.0], [1.0], epsilon=epsilon)


@pytest.mark.parametrize(
    ("actual", "predicted"),
    [
        ([], []),
        ([1.0], [1.0, 2.0]),
        ([1.0, float("nan")], [1.0, 2.0]),
        ([1.0], [float("inf")]),
    ],
)
def test_metrics_reject_invalid_vectors(actual, predicted):
    with pytest.raises(ValueError):
        regression_metrics(actual, predicted)


def test_metrics_reject_arithmetic_overflow():
    with pytest.raises(ValueError, match="finite float64 range"):
        regression_metrics([1e308], [-1e308])
    with pytest.raises(ValueError, match="finite float64 range"):
        regression_metrics([1e308, 1e308], [1e308, 1e308])


def test_mase_requires_a_valid_training_reference():
    with pytest.raises(ValueError, match="more rows"):
        regression_metrics([1.0], [2.0], y_train=[1.0], seasonal_period=1)
    with pytest.raises(ValueError, match="positive integer"):
        regression_metrics([1.0], [2.0], y_train=[1.0, 2.0], seasonal_period=True)
