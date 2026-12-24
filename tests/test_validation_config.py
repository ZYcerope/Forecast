import pytest
from timber.config import validate_config
from timber.validation import chronological_holdout, expanding_window_folds

def test_eight_expanding_folds_are_ordered_and_embargoed():
    folds=expanding_window_folds(1990)
    assert len(folds)==8
    assert all(f.train_end < f.test_start < f.test_end for f in folds)
    assert all(f.test_start-f.train_end==14 for f in folds)
    assert folds[-1].test_end==1990

def test_validation_rejects_insufficient_history():
    with pytest.raises(ValueError):
        expanding_window_folds(600)

def test_holdout_is_separated_by_gap():
    dev_end,holdout_start=chronological_holdout(2184)
    assert holdout_start-dev_end==14
    assert 2184-holdout_start==180

def test_config_overrides_are_validated():
    config=validate_config({"n_splits":6,"gap":21})
    assert config["n_splits"]==6
    assert config["gap"]==21
    with pytest.raises(ValueError):
        validate_config({"n_splits":1})
