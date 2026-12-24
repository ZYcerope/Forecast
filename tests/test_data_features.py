import pandas as pd
import pytest
from timber.data import make_series, validate_frame
from timber.features import build_features

def test_synthetic_series_is_reproducible():
    left=make_series(rows=720,seed=17)
    right=make_series(rows=720,seed=17)
    pd.testing.assert_frame_equal(left,right)

def test_series_validation_rejects_duplicate_dates():
    frame=make_series(rows=720)
    frame.loc[1,"date"]=frame.loc[0,"date"]
    with pytest.raises(ValueError,match="unique"):
        validate_frame(frame)

def test_series_validation_rejects_nonfinite_target():
    frame=make_series(rows=720)
    frame.loc[4,"target"]=float("nan")
    with pytest.raises(ValueError,match="finite"):
        validate_frame(frame)

def test_feature_builder_excludes_target_and_date():
    frame=make_series(rows=720)
    features=build_features(frame)
    assert "target" not in features
    assert "date" not in features
    assert len(features)==len(frame)
