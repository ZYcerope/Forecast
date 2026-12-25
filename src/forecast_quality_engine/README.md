# Canonical Python namespace

The distribution is named forecast-quality-engine and the canonical import
namespace is forecast_quality_engine.

    from forecast_quality_engine import __version__
    from forecast_quality_engine.validation import expanding_window_folds

    folds = expanding_window_folds(2184)
    print(__version__, len(folds))

The historical timber import namespace and timber CLI entry points remain
available during the 0.2.x migration window. Avoid mixing objects imported
from both namespaces in one process. Removal requires a separately announced
major-version migration.
