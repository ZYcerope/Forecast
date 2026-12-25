"""Small dependency-light example of temporal validation and metric reporting."""
from __future__ import annotations

from forecast_update.metrics import regression_metrics
from forecast_update.validation import expanding_window_folds


def main() -> None:
    folds = expanding_window_folds(
        rows=2_184,
        n_splits=8,
        test_size=90,
        gap=14,
        min_train_size=540,
    )
    print(f"Development folds: {len(folds)}")
    print(f"First fold: {folds[0].to_dict()}")

    result = regression_metrics(
        y_true=[120.0, 132.0, 0.0, 149.0],
        y_pred=[123.0, 128.0, 4.0, 151.0],
    )
    print(f"MAE: {result['mae']:.3f}")
    print(f"RMSE: {result['rmse']:.3f}")
    print(f"WAPE: {result['wape_pct']!r}")


if __name__ == "__main__":
    main()
