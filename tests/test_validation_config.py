import pytest

from timber.config import validate_config
from timber.validation import chronological_holdout, expanding_window_folds


def test_eight_expanding_folds_are_ordered_and_embargoed():
    folds = expanding_window_folds(1990)
    assert len(folds) == 8
    assert all(fold.train_end < fold.test_start < fold.test_end for fold in folds)
    assert all(fold.test_start - fold.train_end == 14 for fold in folds)
    assert folds[-1].test_end == 1990


def test_validation_rejects_insufficient_history():
    with pytest.raises(ValueError):
        expanding_window_folds(600)


def test_holdout_is_separated_by_gap():
    development_end, holdout_start = chronological_holdout(2184)
    assert holdout_start - development_end == 14
    assert 2184 - holdout_start == 180


def test_config_overrides_are_validated():
    config = validate_config({"n_splits": 6, "gap": 21})
    assert config["n_splits"] == 6
    assert config["gap"] == 21
    with pytest.raises(ValueError):
        validate_config({"n_splits": 1})


def test_validation_rejects_bool_float_and_unknown_config_fields():
    for bad in (True, 8.0, 1.5):
        with pytest.raises(ValueError):
            expanding_window_folds(1990, n_splits=bad)
    with pytest.raises(ValueError):
        validate_config({"n_splits": True})
    with pytest.raises(ValueError):
        validate_config({"unexpected_parameter": 1})
    with pytest.raises(ValueError):
        validate_config({"selection_metric": "mape"})
    with pytest.raises(ValueError):
        validate_config({"n_splits": 8}, rows=600)


def test_validation_rejects_non_integer_rows_and_holdout_settings():
    with pytest.raises(ValueError):
        expanding_window_folds(1000.5)
    with pytest.raises(ValueError):
        chronological_holdout(1000, holdout_size=True)
