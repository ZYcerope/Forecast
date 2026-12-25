import numpy as np
import pytest

from forecast_update.uncertainty import (
    calibrate_absolute_error_radius,
    interval_metrics,
    prediction_interval,
    validate_alpha,
)


def test_finite_sample_absolute_error_quantile_uses_conservative_rank():
    radius = calibrate_absolute_error_radius(
        [1.0, 2.0, 3.0, 4.0],
        [0.0, 0.0, 0.0, 0.0],
        alpha=0.25,
    )
    assert radius == 4.0


def test_symmetric_prediction_interval_is_aligned_and_finite():
    lower, upper = prediction_interval([10.0, 20.0], 2.5)
    np.testing.assert_allclose(lower, [7.5, 17.5])
    np.testing.assert_allclose(upper, [12.5, 22.5])


def test_interval_metrics_report_coverage_width_and_winkler_score():
    result = interval_metrics(
        [1.0, 2.0, 3.0],
        [0.5, 2.5, 2.0],
        [1.5, 3.5, 4.0],
        alpha=0.1,
    )
    assert result["empirical_coverage"] == pytest.approx(2 / 3)
    assert result["nominal_coverage"] == pytest.approx(0.9)
    assert result["coverage_gap"] == pytest.approx(2 / 3 - 0.9)
    assert result["mean_width"] == pytest.approx(4 / 3)
    assert result["misses"] == 1
    assert result["rows"] == 3
    assert result["winkler_interval_score"] > result["mean_width"]


@pytest.mark.parametrize("alpha", [True, 0, 1, -0.1, 1.1, float("nan"), float("inf"), "0.1"])
def test_alpha_must_be_a_finite_real_between_zero_and_one(alpha):
    with pytest.raises(ValueError):
        validate_alpha(alpha)


def test_calibration_rejects_misaligned_and_nonfinite_values():
    with pytest.raises(ValueError, match="equal length"):
        calibrate_absolute_error_radius([1.0], [1.0, 2.0])
    with pytest.raises(ValueError, match="finite"):
        calibrate_absolute_error_radius([1.0, float("nan")], [1.0, 2.0])


def test_interval_rejects_invalid_radius_and_overflow():
    with pytest.raises(ValueError, match="non-negative"):
        prediction_interval([1.0], -1.0)
    with pytest.raises(ValueError, match="finite float64 range"):
        prediction_interval([1e308], 1e308)


def test_interval_metrics_reject_reversed_or_misaligned_bounds():
    with pytest.raises(ValueError, match="equal length"):
        interval_metrics([1.0], [0.0, 1.0], [2.0])
    with pytest.raises(ValueError, match="must not exceed"):
        interval_metrics([1.0], [2.0], [1.0])
