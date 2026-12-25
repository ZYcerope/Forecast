# Forecast Update Python namespace

The distribution is named forecast-update. The canonical import path is
forecast_update.

    from forecast_update import __version__
    from forecast_update.validation import expanding_window_folds

    print(__version__)
    folds = expanding_window_folds(
        2_184, n_splits=8, test_size=90, gap=14, min_train_size=540
    )
    print(len(folds))

The previous forecast_quality_engine and timber import namespaces remain
available for the 0.2.x migration series. Use one import namespace consistently
inside a Python process.
