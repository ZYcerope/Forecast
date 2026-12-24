"""Reproducible LightGBM/XGBoost evaluation with temporal CV and a locked holdout."""
from __future__ import annotations

from datetime import UTC, datetime
import hashlib
from importlib.metadata import PackageNotFoundError, version
import platform
import sys
from time import perf_counter
import uuid
from typing import Any

import numpy as np
import pandas as pd

from . import __version__
from .config import validate_config
from .data import make_series, validate_frame
from .features import build_features
from .metrics import regression_metrics
from .validation import chronological_holdout, expanding_window_folds


def _make_estimator(
    model_name: str,
    *,
    seed: int,
    n_jobs: int,
    overrides: dict[str, Any] | None = None,
):
    parameters: dict[str, Any]
    if model_name == "lightgbm":
        from lightgbm import LGBMRegressor

        parameters = {
            "objective": "regression",
            "n_estimators": 700,
            "learning_rate": 0.03,
            "num_leaves": 31,
            "min_child_samples": 25,
            "reg_lambda": 1.0,
            "verbosity": -1,
            "n_jobs": n_jobs,
            "random_state": seed,
        }
        parameters.update(overrides or {})
        return LGBMRegressor(**parameters), parameters
    if model_name == "xgboost":
        from xgboost import XGBRegressor

        parameters = {
            "objective": "reg:squarederror",
            "n_estimators": 700,
            "learning_rate": 0.03,
            "max_depth": 6,
            "min_child_weight": 5,
            "subsample": 0.85,
            "colsample_bytree": 0.85,
            "reg_lambda": 1.0,
            "tree_method": "hist",
            "n_jobs": n_jobs,
            "random_state": seed,
        }
        parameters.update(overrides or {})
        return XGBRegressor(**parameters), parameters
    raise ValueError("models must contain only lightgbm and xgboost")


def _frame_fingerprint(frame: pd.DataFrame) -> str:
    row_hashes = pd.util.hash_pandas_object(frame, index=True).to_numpy(dtype=np.uint64)
    return hashlib.sha256(row_hashes.tobytes()).hexdigest()


def _package_versions() -> dict[str, str | None]:
    package_names = (
        "numpy",
        "pandas",
        "scikit-learn",
        "lightgbm",
        "xgboost",
        "matplotlib",
        "fastapi",
        "polars",
        "pyarrow",
        "duckdb",
        "optuna",
        "shap",
        "plotly",
    )
    result: dict[str, str | None] = {}
    for package_name in package_names:
        try:
            result[package_name] = version(package_name)
        except PackageNotFoundError:
            result[package_name] = None
    return result


def _fold_evaluation(
    *,
    estimator_factory,
    features: pd.DataFrame,
    target: np.ndarray,
    folds,
    selection_metric: str,
) -> dict[str, Any]:
    fold_results: list[dict[str, Any]] = []
    pooled_actual: list[float] = []
    pooled_prediction: list[float] = []
    fit_seconds = 0.0
    prediction_seconds = 0.0

    for fold in folds:
        estimator = estimator_factory()
        train_features = features.iloc[:fold.train_end]
        train_target = target[:fold.train_end]
        test_features = features.iloc[fold.test_start:fold.test_end]
        test_target = target[fold.test_start:fold.test_end]

        fit_started = perf_counter()
        estimator.fit(train_features, train_target)
        fold_fit_seconds = perf_counter() - fit_started

        prediction_started = perf_counter()
        prediction = np.asarray(estimator.predict(test_features), dtype=np.float64).reshape(-1)
        fold_prediction_seconds = perf_counter() - prediction_started
        if prediction.size != test_target.size or not np.isfinite(prediction).all():
            raise ValueError(f"model returned invalid predictions for fold {fold.number}")

        metrics = regression_metrics(test_target, prediction)
        score = metrics[selection_metric]
        if score is None:
            raise ValueError(
                f"selection metric {selection_metric} is undefined in fold {fold.number}"
            )

        fold_results.append({
            "fold": fold.as_dict(),
            "train_rows": int(train_target.size),
            "test_rows": int(test_target.size),
            "fit_seconds": float(fold_fit_seconds),
            "prediction_seconds": float(fold_prediction_seconds),
            "selection_score": float(score),
            "metrics": metrics,
        })
        pooled_actual.extend(test_target.astype(float).tolist())
        pooled_prediction.extend(prediction.astype(float).tolist())
        fit_seconds += fold_fit_seconds
        prediction_seconds += fold_prediction_seconds

    fold_scores = np.asarray(
        [row["selection_score"] for row in fold_results],
        dtype=np.float64,
    )
    pooled_metrics = regression_metrics(pooled_actual, pooled_prediction)
    return {
        "fold_metrics": fold_results,
        "mean_fold_score": float(np.mean(fold_scores)),
        "std_fold_score": float(np.std(fold_scores, ddof=1)),
        "mean_fold_mae": float(np.mean([row["metrics"]["mae"] for row in fold_results])),
        "pooled_oof_metrics": pooled_metrics,
        "fit_seconds": float(fit_seconds),
        "prediction_seconds": float(prediction_seconds),
        "total_cross_validation_seconds": float(fit_seconds + prediction_seconds),
    }


def evaluate(
    seed: int = 20261224,
    *,
    rows: int = 2184,
    models: tuple[str, ...] | list[str] = ("lightgbm", "xgboost"),
    n_splits: int = 8,
    test_size: int = 90,
    gap: int = 14,
    min_train_size: int = 540,
    holdout_size: int = 180,
    holdout_gap: int = 14,
    n_jobs: int = 4,
    selection_metric: str = "mae",
    benchmark_repeats: int = 1,
    model_parameters: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Run comparable tree-model CV, a mean baseline, and one final holdout pass.

    The development folds select a champion using the predeclared selection
    metric. The holdout is excluded from every tuning and model-selection step,
    then evaluated exactly once after the champion is frozen.
    """
    selected_models = tuple(models)
    if not selected_models or len(set(selected_models)) != len(selected_models):
        raise ValueError("models must be a non-empty sequence without duplicates")
    if set(selected_models) - {"lightgbm", "xgboost"}:
        raise ValueError("models must contain only lightgbm and xgboost")

    settings = validate_config({
        "seed": seed,
        "n_splits": n_splits,
        "test_size": test_size,
        "gap": gap,
        "min_train_size": min_train_size,
        "holdout_size": holdout_size,
        "holdout_gap": holdout_gap,
        "n_jobs": n_jobs,
        "selection_metric": selection_metric,
        "benchmark_repeats": benchmark_repeats,
    }, rows=rows)

    overrides = model_parameters or {}
    unknown_models = set(overrides) - set(selected_models)
    if unknown_models:
        raise ValueError(f"model parameters supplied for unselected models: {sorted(unknown_models)}")
    if any(not isinstance(values, dict) for values in overrides.values()):
        raise ValueError("each model parameter override must be a mapping")

    frame = make_series(rows=rows, seed=settings["seed"])
    validate_frame(frame)
    features = build_features(frame)
    target = frame["target"].to_numpy(dtype=np.float64)

    development_end, holdout_start = chronological_holdout(
        len(frame),
        holdout_size=settings["holdout_size"],
        gap=settings["holdout_gap"],
        min_development_size=(
            settings["min_train_size"]
            + settings["gap"]
            + settings["n_splits"] * settings["test_size"]
        ),
    )
    folds = expanding_window_folds(
        development_end,
        n_splits=settings["n_splits"],
        test_size=settings["test_size"],
        gap=settings["gap"],
        min_train_size=settings["min_train_size"],
    )

    report: dict[str, Any] = {
        "schema_version": "1.1",
        "run_id": uuid.uuid4().hex,
        "created_at_utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "project": {"name": "timber", "version": __version__},
        "runtime": {
            "python": sys.version.split()[0],
            "platform": platform.platform(),
            "processor": platform.processor() or platform.machine(),
            "logical_cpu_count": __import__("os").cpu_count(),
            "package_versions": _package_versions(),
        },
        "data": {
            "source": "deterministic_synthetic_daily_series",
            "rows": int(len(frame)),
            "seed": settings["seed"],
            "target": "target",
            "sha256": _frame_fingerprint(frame),
        },
        "features": {
            "columns": list(features.columns),
            "count": int(features.shape[1]),
            "target_excluded": "target" not in features.columns,
            "timestamp_excluded": "date" not in features.columns,
        },
        "configuration": settings,
        "validation": {
            "strategy": "expanding_window",
            "development_end": int(development_end),
            "holdout_start": int(holdout_start),
            "holdout_end": int(len(frame)),
            "holdout_gap": int(holdout_start - development_end),
            "folds": [fold.as_dict() for fold in folds],
        },
        "benchmark": {
            "repetitions": int(settings["benchmark_repeats"]),
            "measurement_scope": "development_cross_validation_only",
            "holdout_policy": "one_final_evaluation_after_champion_selection",
            "timing_summary": "median_and_interquartile_range_across_repetitions",
        },
        "models": {},
    }

    for name in selected_models:
        parameters = overrides.get(name)
        _, default_parameters = _make_estimator(
            name,
            seed=settings["seed"],
            n_jobs=settings["n_jobs"],
            overrides=parameters,
        )
        repetition_reports: list[dict[str, Any]] = []
        for repetition in range(settings["benchmark_repeats"]):
            repetition_seed = settings["seed"] + repetition
            factory = lambda model_name=name, model_overrides=parameters, run_seed=repetition_seed: _make_estimator(
                model_name,
                seed=run_seed,
                n_jobs=settings["n_jobs"],
                overrides=model_overrides,
            )[0]
            result = _fold_evaluation(
                estimator_factory=factory,
                features=features,
                target=target,
                folds=folds,
                selection_metric=settings["selection_metric"],
            )
            result["repetition"] = repetition + 1
            result["seed"] = repetition_seed
            repetition_reports.append(result)

        repeat_scores = np.asarray(
            [result["mean_fold_score"] for result in repetition_reports],
            dtype=np.float64,
        )
        fit_times = np.asarray(
            [result["fit_seconds"] for result in repetition_reports],
            dtype=np.float64,
        )
        prediction_times = np.asarray(
            [result["prediction_seconds"] for result in repetition_reports],
            dtype=np.float64,
        )
        report["models"][name] = {
            "parameters": default_parameters,
            "benchmark_repeats": len(repetition_reports),
            "repetitions": repetition_reports,
            "mean_fold_score": float(np.mean(repeat_scores)),
            "std_repeat_mean_fold_score": (
                float(np.std(repeat_scores, ddof=1)) if repeat_scores.size > 1 else None
            ),
            "mean_fold_mae": float(np.mean([
                result["mean_fold_mae"] for result in repetition_reports
            ])),
            "fit_seconds_total": float(np.sum(fit_times)),
            "prediction_seconds_total": float(np.sum(prediction_times)),
            "fit_seconds_median": float(np.median(fit_times)),
            "fit_seconds_iqr": float(np.percentile(fit_times, 75) - np.percentile(fit_times, 25)),
            "prediction_seconds_median": float(np.median(prediction_times)),
            "prediction_seconds_iqr": float(
                np.percentile(prediction_times, 75) - np.percentile(prediction_times, 25)
            ),
        }

    baseline_fold_metrics: list[dict[str, Any]] = []
    baseline_oof_actual: list[float] = []
    baseline_oof_prediction: list[float] = []
    baseline_scores: list[float] = []
    for fold in folds:
        observed = target[fold.test_start:fold.test_end]
        baseline_value = float(np.mean(target[:fold.train_end]))
        prediction = np.full(observed.size, baseline_value, dtype=np.float64)
        metrics = regression_metrics(observed, prediction)
        score = metrics[settings["selection_metric"]]
        if score is None:
            raise ValueError(f"baseline selection metric {settings['selection_metric']} is undefined")
        baseline_scores.append(float(score))
        baseline_fold_metrics.append({
            "fold": fold.as_dict(),
            "baseline_value": baseline_value,
            "metrics": metrics,
        })
        baseline_oof_actual.extend(observed.astype(float).tolist())
        baseline_oof_prediction.extend(prediction.astype(float).tolist())

    report["baseline"] = {
        "method": "training_window_mean",
        "fold_metrics": baseline_fold_metrics,
        "mean_fold_score": float(np.mean(baseline_scores)),
        "pooled_oof_metrics": regression_metrics(baseline_oof_actual, baseline_oof_prediction),
    }

    champion = min(
        selected_models,
        key=lambda name: report["models"][name]["mean_fold_score"],
    )
    final_model = _make_estimator(
        champion,
        seed=settings["seed"],
        n_jobs=settings["n_jobs"],
        overrides=overrides.get(champion),
    )[0]

    final_fit_started = perf_counter()
    final_model.fit(features.iloc[:development_end], target[:development_end])
    final_fit_seconds = perf_counter() - final_fit_started

    holdout_features = features.iloc[holdout_start:]
    holdout_target = target[holdout_start:]
    final_prediction_started = perf_counter()
    holdout_prediction = np.asarray(
        final_model.predict(holdout_features),
        dtype=np.float64,
    ).reshape(-1)
    holdout_prediction_seconds = perf_counter() - final_prediction_started
    if holdout_prediction.size != holdout_target.size or not np.isfinite(holdout_prediction).all():
        raise ValueError("champion returned invalid final holdout predictions")

    baseline_holdout_prediction = np.full(
        holdout_target.size,
        float(np.mean(target[:development_end])),
        dtype=np.float64,
    )
    report["champion"] = {
        "model": champion,
        "selection_metric": settings["selection_metric"],
        "development_score": report["models"][champion]["mean_fold_score"],
        "selection_policy": "minimum_mean_development_fold_score",
    }
    report["holdout"] = {
        "status": "evaluated_once_after_cv_selection",
        "development_end": int(development_end),
        "holdout_start": int(holdout_start),
        "holdout_end": int(len(frame)),
        "rows": int(holdout_target.size),
        "champion": champion,
        "fit_seconds": float(final_fit_seconds),
        "prediction_seconds": float(holdout_prediction_seconds),
        "metrics": regression_metrics(holdout_target, holdout_prediction),
        "baseline_metrics": regression_metrics(holdout_target, baseline_holdout_prediction),
    }
    return report
