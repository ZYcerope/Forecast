import importlib

import forecast_quality_engine
import timber


def test_canonical_namespace_shares_release_metadata():
    assert forecast_quality_engine.__version__ == timber.__version__
    assert forecast_quality_engine.__maintainer__ == timber.__maintainer__


def test_canonical_namespace_exposes_temporal_validation():
    canonical = importlib.import_module("forecast_quality_engine.validation")
    legacy = importlib.import_module("timber.validation")
    canonical_folds = canonical.expanding_window_folds(
        100, n_splits=2, test_size=10, gap=0, min_train_size=10
    )
    legacy_folds = legacy.expanding_window_folds(
        100, n_splits=2, test_size=10, gap=0, min_train_size=10
    )
    assert [fold.to_dict() for fold in canonical_folds] == [
        fold.to_dict() for fold in legacy_folds
    ]
