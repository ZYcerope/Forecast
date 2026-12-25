"""Optuna search over expanding-window folds with validation-only objectives."""
from __future__ import annotations

from numbers import Integral
from time import perf_counter
from typing import Any

import numpy as np
import pandas as pd

from .validation import expanding_window_folds


def _validated_xy(X: object, y: object) -> tuple[pd.DataFrame, np.ndarray]:
    """Reject ambiguous or non-finite matrices before creating an Optuna study."""
    if not isinstance(X, pd.DataFrame):
        raise TypeError("X must be a pandas DataFrame")
    if X.empty or not X.columns.is_unique:
        raise ValueError("X must be non-empty and have unique columns")
    if not all(pd.api.types.is_numeric_dtype(dtype) for dtype in X.dtypes):
        raise ValueError("all feature columns must be numeric or encoded before tuning")
    matrix = X.to_numpy(dtype=np.float64)
    target = np.asarray(y, dtype=np.float64).reshape(-1)
    if matrix.shape[0] != target.size or target.size == 0:
        raise ValueError("X and y must contain the same non-zero number of rows")
    if not np.isfinite(matrix).all() or not np.isfinite(target).all():
        raise ValueError("X and y must contain only finite values")
    return X, target


def _positive_integer(name: str, value: object, minimum: int) -> int:
    if isinstance(value, bool) or not isinstance(value, Integral) or value < minimum:
        raise ValueError(f"{name} must be an integer >= {minimum}")
    return int(value)


def tune_booster(
    X: pd.DataFrame,
    y: object,
    *,
    model: str = "lightgbm",
    trials: int = 30,
    seed: int = 20261224,
    n_splits: int = 5,
    test_size: int = 90,
    gap: int = 14,
    min_train_size: int = 300,
    n_jobs: int = 4,
    timeout_seconds: int | None = None,
    selection_metric: str = "mae",
) -> dict[str, Any]:
    """Tune a tree booster on identical expanding-window development folds.

    Optuna trials run sequentially for deterministic sampler behaviour. Model
    fitting may use a bounded n_jobs thread budget. The final holdout is never
    accepted as an argument and never enters the search objective.
    """
    if model not in {"lightgbm", "xgboost"}:
        raise ValueError("model must be lightgbm or xgboost")
    if not isinstance(selection_metric, str) or selection_metric not in {"mae", "rmse"}:
        raise ValueError("selection_metric must be mae or rmse")
    trials_value = _positive_integer("trials", trials, 1)
    splits_value = _positive_integer("n_splits", n_splits, 2)
    width_value = _positive_integer("test_size", test_size, 1)
    min_train_value = _positive_integer("min_train_size", min_train_size, 1)
    jobs_value = _positive_integer("n_jobs", n_jobs, 1)
    seed_value = _positive_integer("seed", seed, 0)

    if isinstance(gap, bool) or not isinstance(gap, Integral) or gap < 0:
        raise ValueError("gap must be a non-negative integer")
    gap_value = int(gap)
    timeout_value = (
        None
        if timeout_seconds is None
        else _positive_integer("timeout_seconds", timeout_seconds, 1)
    )

    features, target = _validated_xy(X, y)
    folds = expanding_window_folds(
        len(features),
        n_splits=splits_value,
        test_size=width_value,
        gap=gap_value,
        min_train_size=min_train_value,
    )

    try:
        import optuna
    except ImportError as exc:
        raise RuntimeError("Install forecast_update[research] for Optuna search") from exc

    from sklearn.metrics import mean_absolute_error, mean_squared_error

    def objective(trial):
        learning_rate = trial.suggest_float("learning_rate", 0.01, 0.15, log=True)
        estimator_count = trial.suggest_int("n_estimators", 200, 1000, step=100)
        regularization = trial.suggest_float("reg_lambda", 1e-3, 20.0, log=True)

        if model == "lightgbm":
            from lightgbm import LGBMRegressor

            estimator = LGBMRegressor(
                objective="regression",
                learning_rate=learning_rate,
                n_estimators=estimator_count,
                num_leaves=trial.suggest_int("num_leaves", 15, 63),
                min_child_samples=trial.suggest_int("min_child_samples", 10, 80),
                reg_lambda=regularization,
                deterministic=True,
                force_col_wise=True,
                random_state=seed_value,
                n_jobs=jobs_value,
                verbosity=-1,
            )
        else:
            from xgboost import XGBRegressor

            estimator = XGBRegressor(
                objective="reg:squarederror",
                learning_rate=learning_rate,
                n_estimators=estimator_count,
                max_depth=trial.suggest_int("max_depth", 3, 10),
                min_child_weight=trial.suggest_float("min_child_weight", 1.0, 12.0),
                subsample=trial.suggest_float("subsample", 0.65, 1.0),
                colsample_bytree=trial.suggest_float("colsample_bytree", 0.65, 1.0),
                reg_lambda=regularization,
                tree_method="hist",
                random_state=seed_value,
                n_jobs=jobs_value,
                verbosity=0,
            )

        fold_scores: list[float] = []
        fold_mae: list[float] = []
        fold_rmse: list[float] = []
        fold_seconds: list[float] = []
        for fold in folds:
            train_x = features.iloc[: fold.train_end]
            validation_x = features.iloc[fold.test_start : fold.test_end]
            train_y = target[: fold.train_end]
            validation_y = target[fold.test_start : fold.test_end]

            started = perf_counter()
            estimator.fit(train_x, train_y)
            prediction = np.asarray(
                estimator.predict(validation_x),
                dtype=np.float64,
            ).reshape(-1)
            fold_seconds.append(perf_counter() - started)
            if prediction.size != validation_y.size or not np.isfinite(prediction).all():
                raise ValueError("estimator returned invalid validation predictions")

            mae_value = float(mean_absolute_error(validation_y, prediction))
            rmse_value = float(np.sqrt(mean_squared_error(validation_y, prediction)))
            fold_mae.append(mae_value)
            fold_rmse.append(rmse_value)
            fold_score = mae_value if selection_metric == "mae" else rmse_value
            fold_scores.append(fold_score)
            trial.report(float(np.mean(fold_scores)), step=fold.number)
            if trial.should_prune():
                raise optuna.TrialPruned()

        trial.set_user_attr("fold_mae", fold_mae)
        trial.set_user_attr("fold_rmse", fold_rmse)
        trial.set_user_attr("fold_scores", fold_scores)
        trial.set_user_attr("fold_fit_predict_seconds", fold_seconds)
        return float(np.mean(fold_scores))

    sampler = optuna.samplers.TPESampler(seed=seed_value)
    pruner = optuna.pruners.MedianPruner(n_startup_trials=5, n_warmup_steps=2)
    study = optuna.create_study(direction="minimize", sampler=sampler, pruner=pruner)

    started = perf_counter()
    study.optimize(
        objective,
        n_trials=trials_value,
        timeout=timeout_value,
        n_jobs=1,
        gc_after_trial=True,
        show_progress_bar=False,
    )
    duration = perf_counter() - started

    completed = [
        item for item in study.trials
        if item.state is optuna.trial.TrialState.COMPLETE
    ]
    pruned = [
        item for item in study.trials
        if item.state is optuna.trial.TrialState.PRUNED
    ]
    failed = [
        item for item in study.trials
        if item.state is optuna.trial.TrialState.FAIL
    ]
    if not completed:
        raise RuntimeError(
            "Optuna completed no valid trials; inspect trial failures and split settings"
        )

    best_trial = study.best_trial
    fold_mae = [float(score) for score in best_trial.user_attrs.get("fold_mae", [])]
    fold_rmse = [float(score) for score in best_trial.user_attrs.get("fold_rmse", [])]
    fold_scores = [float(score) for score in best_trial.user_attrs.get("fold_scores", [])]
    return {
        "model": model,
        "selection_metric": selection_metric,
        "objective": f"mean_development_fold_{selection_metric}",
        "best_value": float(best_trial.value),
        "best_params": dict(best_trial.params),
        "best_fold_scores": fold_scores,
        "best_fold_mae": fold_mae,
        "best_fold_rmse": fold_rmse,
        "best_fold_std": (
            float(np.std(fold_scores, ddof=1)) if len(fold_scores) > 1 else 0.0
        ),
        "best_fold_fit_predict_seconds": [
            float(value)
            for value in best_trial.user_attrs.get("fold_fit_predict_seconds", [])
        ],
        "trials_requested": trials_value,
        "trials_completed": len(completed),
        "trials_pruned": len(pruned),
        "trials_failed": len(failed),
        "duration_seconds": float(duration),
        "seed": seed_value,
        "estimator_threads": jobs_value,
        "validation": {
            "strategy": "expanding_window_with_embargo",
            "folds": [
                {
                    "number": fold.number,
                    "train_end": fold.train_end,
                    "test_start": fold.test_start,
                    "test_end": fold.test_end,
                    "gap": fold.embargo_rows,
                }
                for fold in folds
            ],
            "holdout_used": False,
        },
    }
