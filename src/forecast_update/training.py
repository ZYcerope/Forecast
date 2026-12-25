"""Shared LightGBM/XGBoost evaluation with reproducible temporal evidence."""
from __future__ import annotations

import hashlib
import importlib.metadata
import json
import os
import platform
from collections.abc import Callable, Sequence
from time import perf_counter
from typing import Any

import numpy as np
import pandas as pd

from .config import validate_config
from .data import make_series, validate_frame
from .features import build_features
from .diagnostics import population_stability_index, residual_summary
from .explainability import tree_feature_importance_summary
from .metrics import regression_metrics
from .uncertainty import (
    calibrate_absolute_error_radius,
    interval_metrics,
    prediction_interval,
    validate_alpha,
)
from .validation import Fold, chronological_holdout, expanding_window_folds


def _finite_feature_matrix(
    frame: pd.DataFrame,
    feature_columns: Sequence[str] | None,
) -> tuple[pd.DataFrame, list[str]]:
    """Combine numeric source fields and calendar features without target leakage."""
    calendar = build_features(frame).add_prefix("calendar__")
    if feature_columns is None:
        source_columns = [
            column
            for column in frame.select_dtypes(include=[np.number, "bool"]).columns
            if column != "target"
        ]
    else:
        source_columns = list(feature_columns)
        if not source_columns:
            raise ValueError("feature_columns must not be empty")
        if len(set(source_columns)) != len(source_columns):
            raise ValueError("feature_columns must be unique")
        if "date" in source_columns or "target" in source_columns:
            raise ValueError("date and target cannot be predictor columns")
        missing = set(source_columns) - set(frame.columns)
        if missing:
            raise ValueError(f"unknown feature columns: {sorted(missing)}")
        non_numeric = [
            column
            for column in source_columns
            if not pd.api.types.is_numeric_dtype(frame[column].dtype)
        ]
        if non_numeric:
            raise ValueError(
                f"features must be numeric or encoded before training: {non_numeric}"
            )

    if "target" in source_columns or "date" in source_columns:
        raise ValueError("date and target cannot be predictor columns")
    source = frame[source_columns].reset_index(drop=True).copy()
    if source_columns:
        source = source.astype("float64")
        if not np.isfinite(source.to_numpy(dtype=np.float64)).all():
            raise ValueError("source features must contain finite values; impute explicitly")
    calendar = calendar.reset_index(drop=True).astype("float64")

    features = pd.concat([source, calendar], axis=1)
    if not features.columns.is_unique:
        raise ValueError("source and calendar feature names collide")
    if features.shape[1] == 0:
        raise ValueError("at least one numeric feature is required")
    if not np.isfinite(features.to_numpy(dtype=np.float64)).all():
        raise ValueError("feature matrix must contain finite values")
    return features, list(features.columns)


def _version(distribution: str) -> str | None:
    try:
        return importlib.metadata.version(distribution)
    except importlib.metadata.PackageNotFoundError:
        return None


def _timing_summary(samples: Sequence[float]) -> dict[str, float]:
    values = np.asarray(samples, dtype=np.float64)
    if values.size == 0 or not np.isfinite(values).all():
        raise ValueError("timing samples must be a non-empty finite sequence")
    return {
        "runs": int(values.size),
        "total_seconds": float(values.sum()),
        "mean_seconds": float(values.mean()),
        "median_seconds": float(np.median(values)),
        "p95_seconds": float(np.quantile(values, 0.95)),
        "min_seconds": float(values.min()),
        "max_seconds": float(values.max()),
    }


def _metric_summary(records: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """Aggregate fold metrics while retaining undefined percentage values as null."""
    keys = ("mae", "rmse", "mape_pct", "wape_pct", "smape_pct", "mase")
    summary: dict[str, Any] = {}
    for key in keys:
        values = np.asarray(
            [record[key] for record in records if record.get(key) is not None],
            dtype=np.float64,
        )
        summary[key] = (
            None
            if values.size == 0
            else {
                "mean": float(values.mean()),
                "std": float(values.std(ddof=1)) if values.size > 1 else 0.0,
                "median": float(np.median(values)),
            }
        )
    summary["folds_scored"] = len(records)
    return summary


def _baseline_predictions(
    training_target: np.ndarray,
    rows: int,
    *,
    seasonal_period: int,
) -> dict[str, np.ndarray]:
    """Generate non-learning baselines using only the current training prefix."""
    if training_target.size == 0:
        raise ValueError("baseline training history must not be empty")
    last_value = np.full(rows, float(training_target[-1]), dtype=np.float64)
    if training_target.size < seasonal_period:
        raise ValueError("training history is shorter than seasonal_period")
    seasonal_pattern = training_target[-seasonal_period:]
    seasonal_naive = np.resize(seasonal_pattern, rows).astype(np.float64, copy=False)
    return {
        "last_value": last_value,
        f"seasonal_naive_{seasonal_period}": seasonal_naive,
    }


def _baseline_report(
    target: np.ndarray,
    folds: Sequence[Fold],
    *,
    seasonal_period: int,
) -> dict[str, Any]:
    records: dict[str, list[dict[str, Any]]] = {
        "last_value": [],
        f"seasonal_naive_{seasonal_period}": [],
    }
    for fold in folds:
        train_target = target[: fold.train_end]
        predictions = _baseline_predictions(
            train_target,
            fold.test_rows,
            seasonal_period=seasonal_period,
        )
        for name, prediction in predictions.items():
            records[name].append(
                regression_metrics(
                    target[fold.test_start : fold.test_end],
                    prediction,
                    y_train=train_target,
                    seasonal_period=seasonal_period,
                )
            )

    result: dict[str, Any] = {}
    for name, values in records.items():
        summary = _metric_summary(values)
        result[name] = {
            "fold_metrics": values,
            "summary": summary,
            "mean_mae": summary["mae"]["mean"],
        }
    return result


def _dataset_fingerprint(frame: pd.DataFrame) -> str:
    """Hash schema and row values so renames and dtype changes alter identity."""
    schema = [
        {"name": str(column), "dtype": str(frame[column].dtype)}
        for column in frame.columns
    ]
    schema_bytes = json.dumps(
        schema,
        ensure_ascii=False,
        separators=(",", ":"),
    ).encode("utf-8")
    hashed = pd.util.hash_pandas_object(frame, index=False, categorize=True)
    digest = hashlib.sha256()
    digest.update(schema_bytes)
    digest.update(b"\\0")
    digest.update(hashed.to_numpy(dtype=np.uint64).tobytes())
    return digest.hexdigest()


def _residual_diagnostics(actual: np.ndarray, predicted: np.ndarray) -> dict[str, float]:
    """Keep compact, auditable residual diagnostics alongside point metrics."""
    result = residual_summary(actual, predicted)
    keys = ("bias", "residual_std", "residual_p05", "residual_median", "residual_p95")
    return {key: float(result[key]) for key in keys}


def _feature_importance_report(model: Any, features: pd.DataFrame) -> dict[str, Any]:
    """Expose estimator-native importance without claiming causal attribution."""
    booster = getattr(model, "booster_", None)
    has_importance = hasattr(model, "feature_importances_") or callable(
        getattr(booster, "feature_importance", None)
    )
    if not has_importance:
        return {"status": "unavailable", "source": None, "top_features": []}

    ranked = tree_feature_importance_summary(
        model,
        features,
        max_rows=min(2000, len(features)),
    )
    total = float(ranked["importance"].sum())
    top_features = [
        {
            "feature": str(row.feature),
            "importance": float(row.importance),
            "relative_importance_pct": (
                0.0 if total <= 0.0 else float(row.importance / total * 100.0)
            ),
        }
        for row in ranked.head(25).itertuples(index=False)
    ]
    return {
        "status": "available",
        "source": "estimator_native_importance",
        "interpretation": "relative model reliance; not causal effect",
        "top_features": top_features,
    }


def evaluate(
    seed: int = 20261225,
    *,
    frame: pd.DataFrame | None = None,
    feature_columns: Sequence[str] | None = None,
    n_splits: int = 8,
    test_size: int = 90,
    gap: int = 14,
    min_train_size: int = 540,
    holdout_size: int = 180,
    n_estimators: int = 700,
    n_jobs: int = 4,
    seasonal_period: int = 7,
    selection_metric: str = "mae",
    interval_alpha: float = 0.1,
) -> dict[str, Any]:
    """Compare both boosters using shared chronological folds and one sealed holdout.

    If no frame is supplied, a deterministic synthetic daily series is used.
    Numeric source columns and timestamp-derived calendar fields enter the
    same feature matrix. Missing and non-finite source features are rejected;
    this function does not fit imputation on the full dataset.

    The champion is selected using development-fold MAE or RMSE only. The
    holdout is evaluated once after refitting the selected model on the complete
    development prefix. Last-value and seasonal-naive baselines are reported
    separately and cannot become the model champion.
    """
    if (
        isinstance(n_estimators, bool)
        or not isinstance(n_estimators, int)
        or n_estimators < 1
    ):
        raise ValueError("n_estimators must be a positive integer")
    if isinstance(n_jobs, bool) or not isinstance(n_jobs, int) or n_jobs < 1:
        raise ValueError("n_jobs must be a positive integer")
    if (
        isinstance(seasonal_period, bool)
        or not isinstance(seasonal_period, int)
        or seasonal_period < 1
    ):
        raise ValueError("seasonal_period must be a positive integer")
    interval_alpha_value = validate_alpha(interval_alpha)

    source_frame = make_series(seed=seed) if frame is None else frame.copy()
    validate_frame(source_frame)
    source_frame = source_frame.reset_index(drop=True)
    y = pd.to_numeric(source_frame["target"], errors="coerce").to_numpy(dtype=np.float64)
    if not np.isfinite(y).all():
        raise ValueError("target must contain finite values")

    config = validate_config(
        {
            "seed": seed,
            "n_splits": n_splits,
            "test_size": test_size,
            "gap": gap,
            "min_train_size": min_train_size,
            "holdout_size": holdout_size,
            "selection_metric": selection_metric,
        },
        rows=len(source_frame),
    )
    x, used_features = _finite_feature_matrix(source_frame, feature_columns)
    run_configuration = {
        **config,
        "n_estimators": n_estimators,
        "n_jobs": n_jobs,
        "seasonal_period": seasonal_period,
        "interval_alpha": interval_alpha_value,
        "feature_columns": used_features,
    }
    configuration_sha256 = hashlib.sha256(
        json.dumps(run_configuration, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    development_end, holdout_start = chronological_holdout(
        len(source_frame),
        holdout_size=config["holdout_size"],
        gap=config["gap"],
    )
    folds = expanding_window_folds(
        development_end,
        n_splits=config["n_splits"],
        test_size=config["test_size"],
        gap=config["gap"],
        min_train_size=config["min_train_size"],
    )

    from lightgbm import LGBMRegressor
    from xgboost import XGBRegressor

    def lightgbm_factory():
        return LGBMRegressor(
            objective="regression",
            n_estimators=n_estimators,
            learning_rate=0.03,
            num_leaves=31,
            min_child_samples=25,
            reg_lambda=1.0,
            deterministic=True,
            force_col_wise=True,
            verbosity=-1,
            n_jobs=n_jobs,
            random_state=config["seed"],
        )

    def xgboost_factory():
        return XGBRegressor(
            objective="reg:squarederror",
            n_estimators=n_estimators,
            learning_rate=0.03,
            max_depth=6,
            min_child_weight=5,
            subsample=0.85,
            colsample_bytree=0.85,
            reg_lambda=1.0,
            tree_method="hist",
            n_jobs=n_jobs,
            random_state=config["seed"],
            verbosity=0,
        )

    factories: dict[str, Callable[[], Any]] = {
        "lightgbm": lightgbm_factory,
        "xgboost": xgboost_factory,
    }
    parameter_summary = {
        "lightgbm": {
            "objective": "regression",
            "n_estimators": n_estimators,
            "learning_rate": 0.03,
            "num_leaves": 31,
            "min_child_samples": 25,
            "reg_lambda": 1.0,
            "deterministic": True,
            "force_col_wise": True,
            "n_jobs": n_jobs,
            "random_state": config["seed"],
        },
        "xgboost": {
            "objective": "reg:squarederror",
            "n_estimators": n_estimators,
            "learning_rate": 0.03,
            "max_depth": 6,
            "min_child_weight": 5,
            "subsample": 0.85,
            "colsample_bytree": 0.85,
            "reg_lambda": 1.0,
            "tree_method": "hist",
            "n_jobs": n_jobs,
            "random_state": config["seed"],
        },
    }
    model_reports: dict[str, Any] = {}
    calibration_actuals: dict[str, list[float]] = {}
    calibration_predictions: dict[str, list[float]] = {}
    started_all = perf_counter()

    for name, factory in factories.items():
        fold_records: list[dict[str, Any]] = []
        calibration_actuals[name] = []
        calibration_predictions[name] = []
        fit_times: list[float] = []
        predict_times: list[float] = []
        for fold in folds:
            train_x = x.iloc[: fold.train_end]
            test_x = x.iloc[fold.test_start : fold.test_end]
            train_y = y[: fold.train_end]
            test_y = y[fold.test_start : fold.test_end]

            model = factory()
            fit_started = perf_counter()
            model.fit(train_x, train_y)
            fit_times.append(perf_counter() - fit_started)

            prediction_started = perf_counter()
            prediction = np.asarray(model.predict(test_x), dtype=np.float64).reshape(-1)
            predict_times.append(perf_counter() - prediction_started)
            if prediction.size != test_y.size or not np.isfinite(prediction).all():
                raise RuntimeError(f"{name} returned an invalid fold prediction vector")

            metrics = regression_metrics(
                test_y,
                prediction,
                y_train=train_y,
                seasonal_period=seasonal_period,
            )
            fold_residuals = _residual_diagnostics(test_y, prediction)
            calibration_actuals[name].extend(test_y.astype(float).tolist())
            calibration_predictions[name].extend(prediction.astype(float).tolist())
            fold_records.append(
                {
                    "fold": fold.number,
                    "train_rows": fold.train_rows,
                    "embargo_rows": fold.embargo_rows,
                    "test_rows": fold.test_rows,
                    "test_start": fold.test_start,
                    "test_end": fold.test_end,
                    "metrics": metrics,
                    "residual_diagnostics": fold_residuals,
                }
            )

        flattened_metrics = [record["metrics"] for record in fold_records]
        summary = _metric_summary(flattened_metrics)
        model_reports[name] = {
            "parameters": parameter_summary[name],
            "thread_budget": n_jobs,
            "fold_metrics": fold_records,
            "summary": summary,
            "mean_mae": summary["mae"]["mean"],
            "mean_rmse": summary["rmse"]["mean"],
            "mean_wape_pct": (
                None if summary["wape_pct"] is None else summary["wape_pct"]["mean"]
            ),
            "mean_smape_pct": (
                None if summary["smape_pct"] is None else summary["smape_pct"]["mean"]
            ),
            "mean_mase": None if summary["mase"] is None else summary["mase"]["mean"],
            "timing": {
                "fit": _timing_summary(fit_times),
                "predict": _timing_summary(predict_times),
            },
            "fit_evaluation_seconds": float(sum(fit_times) + sum(predict_times)),
            "out_of_fold_calibration_rows": len(calibration_actuals[name]),
        }

    baseline_reports = _baseline_report(
        y[:development_end],
        folds,
        seasonal_period=seasonal_period,
    )
    champion = min(
        model_reports,
        key=lambda model_name: model_reports[model_name]["summary"][
            config["selection_metric"]
        ]["mean"],
    )

    final_model = factories[champion]()
    final_fit_started = perf_counter()
    final_model.fit(x.iloc[:development_end], y[:development_end])
    final_fit_seconds = perf_counter() - final_fit_started

    holdout_x = x.iloc[holdout_start:]
    holdout_y = y[holdout_start:]
    final_predict_started = perf_counter()
    holdout_prediction = np.asarray(
        final_model.predict(holdout_x),
        dtype=np.float64,
    ).reshape(-1)
    final_predict_seconds = perf_counter() - final_predict_started
    if holdout_prediction.size != holdout_y.size or not np.isfinite(holdout_prediction).all():
        raise RuntimeError(f"{champion} returned an invalid holdout prediction vector")

    holdout_metrics = regression_metrics(
        holdout_y,
        holdout_prediction,
        y_train=y[:development_end],
        seasonal_period=seasonal_period,
    )

    champion_calibration_actuals = np.asarray(
        calibration_actuals[champion],
        dtype=np.float64,
    )
    champion_calibration_predictions = np.asarray(
        calibration_predictions[champion],
        dtype=np.float64,
    )
    champion_calibration_errors = np.abs(
        champion_calibration_actuals - champion_calibration_predictions
    )
    calibration_radius = calibrate_absolute_error_radius(
        champion_calibration_actuals,
        champion_calibration_predictions,
        alpha=interval_alpha_value,
    )
    calibration_rank = min(
        champion_calibration_errors.size,
        int(
            np.ceil(
                (champion_calibration_errors.size + 1)
                * (1.0 - interval_alpha_value)
            )
        ),
    )
    interval_lower, interval_upper = prediction_interval(
        holdout_prediction,
        calibration_radius,
    )
    holdout_interval_metrics = interval_metrics(
        holdout_y,
        interval_lower,
        interval_upper,
        alpha=interval_alpha_value,
    )
    holdout_residual_diagnostics = _residual_diagnostics(
        holdout_y,
        holdout_prediction,
    )
    feature_drift_scores = {
        name: float(
            population_stability_index(
                x.iloc[:development_end][name],
                x.iloc[holdout_start:][name],
            )
        )
        for name in used_features
    }
    feature_importance = _feature_importance_report(
        final_model,
        x.iloc[:development_end],
    )
    holdout_dates = [
        pd.Timestamp(value).isoformat()
        for value in source_frame["date"].iloc[holdout_start:]
    ]
    holdout_baselines = _baseline_predictions(
        y[:development_end],
        len(holdout_y),
        seasonal_period=seasonal_period,
    )
    holdout_baseline_metrics = {
        name: regression_metrics(
            holdout_y,
            prediction,
            y_train=y[:development_end],
            seasonal_period=seasonal_period,
        )
        for name, prediction in holdout_baselines.items()
    }

    return {
        "benchmark_schema_version": 3,
        "seed": config["seed"],
        "configuration": run_configuration,
        "configuration_sha256": configuration_sha256,
        "dataset": {
            "kind": "synthetic" if frame is None else "caller_supplied",
            "feature_availability_policy": "caller must ensure all source predictors are available at prediction origin",
            "rows": len(source_frame),
            "date_start": pd.Timestamp(source_frame["date"].iloc[0]).isoformat(),
            "date_end": pd.Timestamp(source_frame["date"].iloc[-1]).isoformat(),
            "target_column": "target",
            "sha256": _dataset_fingerprint(source_frame),
        },
        "feature_columns": used_features,
        "validation": {
            "strategy": "expanding_window",
            "selection_metric": config["selection_metric"],
            "n_splits": len(folds),
            "test_size": config["test_size"],
            "gap": config["gap"],
            "min_train_size": config["min_train_size"],
            "development_end": development_end,
            "holdout_start": holdout_start,
            "holdout_size": len(holdout_y),
            "holdout_access": "one_time_after_model_selection",
        },
        "folds": [fold.to_dict() for fold in folds],
        "models": model_reports,
        "baselines": baseline_reports,
        "champion": champion,
        "feature_drift": {
            "method": "population_stability_index",
            "reference_period": "development_prefix",
            "comparison_period": "sealed_holdout",
            "interpretation": "distribution shift only; thresholds are application-specific",
            "scores": feature_drift_scores,
        },
        "holdout": {
            "development_end": development_end,
            "holdout_start": holdout_start,
            "holdout_rows": len(holdout_y),
            "status": "evaluated_once_after_cv_selection",
            "champion": champion,
            "metrics": holdout_metrics,
            "residual_diagnostics": holdout_residual_diagnostics,
            "predictions": {
                "dates": holdout_dates,
                "actual": holdout_y.astype(float).tolist(),
                "point": holdout_prediction.astype(float).tolist(),
                "lower": interval_lower.astype(float).tolist(),
                "upper": interval_upper.astype(float).tolist(),
            },
            "prediction_interval": {
                "method": "expanding_window_out_of_fold_absolute_error",
                "alpha": interval_alpha_value,
                "nominal_coverage": 1.0 - interval_alpha_value,
                "calibration_rows": int(champion_calibration_errors.size),
                "calibration_quantile_rank": calibration_rank,
                "radius": calibration_radius,
                "empirical_metrics": holdout_interval_metrics,
                "coverage_guarantee": "none; temporal dependence, drift, and non-stationarity can invalidate exchangeability assumptions",
            },
            "feature_importance": feature_importance,
            "baseline_metrics": holdout_baseline_metrics,
            "timing": {
                "fit_seconds": final_fit_seconds,
                "predict_seconds": final_predict_seconds,
            },
        },
        "environment": {
            "python": platform.python_version(),
            "platform": platform.platform(),
            "processor": platform.processor() or None,
            "logical_cpu_count": os.cpu_count(),
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "scikit_learn": _version("scikit-learn"),
            "lightgbm": _version("lightgbm"),
            "xgboost": _version("xgboost"),
        },
        "runtime_budget": {"estimator_threads": n_jobs},
        "run_timing_seconds": perf_counter() - started_all,
    }
