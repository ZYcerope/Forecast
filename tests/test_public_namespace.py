import importlib

import forecast_quality_engine
import forecast_update
import timber


def test_canonical_namespace_shares_release_metadata():
    assert forecast_update.__version__ == "0.2.2.2"
    assert forecast_quality_engine.__version__ == forecast_update.__version__
    assert timber.__version__ == forecast_update.__version__
    assert forecast_update.__maintainer__ == "ZYcerope"


def test_canonical_namespace_exposes_temporal_validation():
    canonical = importlib.import_module("forecast_update.validation")
    quality_compat = importlib.import_module("forecast_quality_engine.validation")
    legacy = importlib.import_module("timber.validation")
    expected = legacy.expanding_window_folds(
        100, n_splits=2, test_size=10, gap=0, min_train_size=10
    )
    actual = canonical.expanding_window_folds(
        100, n_splits=2, test_size=10, gap=0, min_train_size=10
    )
    compat = quality_compat.expanding_window_folds(
        100, n_splits=2, test_size=10, gap=0, min_train_size=10
    )
    expected_dicts = [fold.to_dict() for fold in expected]
    assert [fold.to_dict() for fold in actual] == expected_dicts
    assert [fold.to_dict() for fold in compat] == expected_dicts


def test_optional_integrations_are_not_eagerly_imported():
    import sys

    assert "forecast_update.warehouse" not in sys.modules
    assert "forecast_update.explainability" not in sys.modules
