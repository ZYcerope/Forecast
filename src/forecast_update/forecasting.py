from __future__ import annotations

import hashlib
import json
import shutil
import tempfile
from numbers import Integral, Real
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from ._version import __version__
from .metrics import regression_metrics


_CALENDAR_NAMES = (
    "calendar__weekday_sin",
    "calendar__weekday_cos",
    "calendar__year_day_sin",
    "calendar__year_day_cos",
    "calendar__month_sin",
    "calendar__month_cos",
)
_FORMAT_VERSION = 1


def _positive_integer(value: object, name: str, minimum: int = 1) -> int:
    if isinstance(value, bool) or not isinstance(value, Integral) or value < minimum:
        raise ValueError(f"{name} must be an integer greater than or equal to {minimum}")
    return int(value)


def _normalize_windows(values: Sequence[int], name: str, allow_empty: bool = False) -> tuple[int, ...]:
    if isinstance(values, (str, bytes)):
        raise ValueError(f"{name} must be a sequence of positive integers")
    result = tuple(values)
    if (not result and not allow_empty) or any(
        isinstance(value, bool) or not isinstance(value, Integral) or value < 1
        for value in result
    ):
        raise ValueError(f"{name} must contain positive integers")
    normalized = tuple(sorted(int(value) for value in result))
    if len(normalized) != len(set(normalized)):
        raise ValueError(f"{name} must not contain duplicates")
    return normalized


def _file_digest(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _normalize_columns(values: Sequence[str], name: str) -> tuple[str, ...]:
    if isinstance(values, (str, bytes)):
        raise ValueError(f"{name} must be a sequence of column names")
    result = tuple(values)
    if any(not isinstance(value, str) or not value.strip() for value in result):
        raise ValueError(f"{name} must contain non-empty strings")
    if len(result) != len(set(result)):
        raise ValueError(f"{name} must not contain duplicates")
    return result


def _normalize_history(
    frame: pd.DataFrame,
    feature_columns: Sequence[str],
    frequency: str | None,
) -> tuple[pd.DataFrame, str]:
    if not isinstance(frame, pd.DataFrame):
        raise TypeError("frame must be a pandas DataFrame")
    if frame.empty or not frame.columns.is_unique:
        raise ValueError("frame must be non-empty and have unique columns")
    if "date" not in frame.columns or "target" not in frame.columns:
        raise ValueError("frame must contain date and target columns")
    features = _normalize_columns(feature_columns, "feature_columns")
    if {"date", "target"}.intersection(features):
        raise ValueError("date and target cannot be predictor columns")
    missing = set(features).difference(frame.columns)
    if missing:
        raise ValueError(f"missing feature columns: {sorted(missing)}")
    result = frame.loc[:, ["date", "target", *features]].copy()
    dates = pd.to_datetime(result["date"], errors="coerce")
    if dates.isna().any():
        raise ValueError("date values must be parseable and non-null")
    index = pd.DatetimeIndex(dates)
    if index.has_duplicates or not index.is_monotonic_increasing:
        raise ValueError("dates must be unique and chronologically increasing")
    try:
        target = pd.to_numeric(result["target"], errors="coerce").to_numpy(dtype=np.float64)
    except (TypeError, ValueError) as exc:
        raise ValueError("target must contain numeric values") from exc
    if target.size == 0 or not np.isfinite(target).all():
        raise ValueError("target must contain finite numeric values")
    result["target"] = target
    result["date"] = index
    if features:
        for column in features:
            values = pd.to_numeric(result[column], errors="coerce").to_numpy(dtype=np.float64)
            if not np.isfinite(values).all():
                raise ValueError(f"feature {column!r} must contain finite numeric values")
            result[column] = values
    selected_frequency = frequency
    if selected_frequency is None:
        if len(index) < 3:
            raise ValueError("frequency must be supplied when fewer than three dates are available")
        selected_frequency = pd.infer_freq(index)
        if selected_frequency is None:
            raise ValueError("dates must have a regular frequency or an explicit frequency must be supplied")
    if not isinstance(selected_frequency, str) or not selected_frequency.strip():
        raise ValueError("frequency must be a non-empty pandas frequency string")
    try:
        expected = pd.date_range(start=index[0], periods=len(index), freq=selected_frequency)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"unsupported frequency: {selected_frequency}") from exc
    if not expected.equals(index):
        raise ValueError("dates do not match the requested regular frequency")
    return result.reset_index(drop=True), selected_frequency


def _calendar_matrix(dates: pd.DatetimeIndex) -> np.ndarray:
    weekday = dates.dayofweek.to_numpy(dtype=np.float64)
    year_day = dates.dayofyear.to_numpy(dtype=np.float64)
    month = dates.month.to_numpy(dtype=np.float64)
    return np.column_stack(
        (
            np.sin(2.0 * np.pi * weekday / 7.0),
            np.cos(2.0 * np.pi * weekday / 7.0),
            np.sin(2.0 * np.pi * year_day / 365.2425),
            np.cos(2.0 * np.pi * year_day / 365.2425),
            np.sin(2.0 * np.pi * month / 12.0),
            np.cos(2.0 * np.pi * month / 12.0),
        )
    )


def _feature_names(
    feature_columns: Sequence[str],
    lags: Sequence[int],
    rolling_windows: Sequence[int],
) -> tuple[str, ...]:
    lag_names = tuple(f"target__lag_{value}" for value in lags)
    rolling_names = tuple(
        name
        for value in rolling_windows
        for name in (
            f"target__rolling_mean_{value}",
            f"target__rolling_std_{value}",
            f"target__rolling_min_{value}",
            f"target__rolling_max_{value}",
        )
    )
    return (*feature_columns, *_CALENDAR_NAMES, *lag_names, *rolling_names)


def _supervised_matrix(
    frame: pd.DataFrame,
    feature_columns: Sequence[str],
    lags: Sequence[int],
    rolling_windows: Sequence[int],
) -> tuple[pd.DataFrame, np.ndarray, tuple[str, ...]]:
    target = frame["target"].to_numpy(dtype=np.float64)
    lookback = max((*lags, *rolling_windows))
    if len(target) <= lookback:
        raise ValueError("history must contain more rows than the maximum lag or rolling window")
    positions = np.arange(lookback, len(target))
    blocks: list[np.ndarray] = []
    if feature_columns:
        blocks.append(frame.loc[:, list(feature_columns)].to_numpy(dtype=np.float64)[positions])
    dates = pd.DatetimeIndex(frame["date"])
    blocks.append(_calendar_matrix(dates)[positions])
    series = pd.Series(target, dtype=np.float64)
    for lag in lags:
        blocks.append(series.shift(lag).to_numpy(dtype=np.float64)[positions, None])
    for window in rolling_windows:
        shifted = series.shift(1).rolling(window=window, min_periods=window)
        blocks.extend(
            (
                shifted.mean().to_numpy(dtype=np.float64)[positions, None],
                shifted.std(ddof=0).to_numpy(dtype=np.float64)[positions, None],
                shifted.min().to_numpy(dtype=np.float64)[positions, None],
                shifted.max().to_numpy(dtype=np.float64)[positions, None],
            )
        )
    matrix = np.column_stack(blocks)
    if not np.isfinite(matrix).all():
        raise ValueError("training feature matrix contains non-finite values")
    names = _feature_names(feature_columns, lags, rolling_windows)
    if len(names) != len(set(names)):
        raise ValueError("generated feature names must be unique; source columns collide with derived features")
    return pd.DataFrame(matrix, columns=names), target[positions], names


def _estimator(
    model: str,
    n_estimators: int,
    n_jobs: int,
    random_state: int,
    parameters: Mapping[str, Any] | None,
):
    if model not in {"lightgbm", "xgboost"}:
        raise ValueError("model must be lightgbm or xgboost")
    if parameters is not None and not isinstance(parameters, Mapping):
        raise ValueError("model_params must be a mapping")
    if model == "lightgbm":
        from lightgbm import LGBMRegressor

        options = {
            "objective": "regression",
            "n_estimators": n_estimators,
            "learning_rate": 0.03,
            "num_leaves": 31,
            "min_child_samples": 20,
            "reg_lambda": 1.0,
            "deterministic": True,
            "force_col_wise": True,
            "verbosity": -1,
            "n_jobs": n_jobs,
            "random_state": random_state,
        }
        options.update(dict(parameters or {}))
        if options.get("n_jobs") != n_jobs or options.get("random_state") != random_state:
            raise ValueError("model_params cannot override n_jobs or random_state")
        return LGBMRegressor(**options), options
    from xgboost import XGBRegressor

    options = {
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
        "random_state": random_state,
        "verbosity": 0,
    }
    options.update(dict(parameters or {}))
    if options.get("n_jobs") != n_jobs or options.get("random_state") != random_state:
        raise ValueError("model_params cannot override n_jobs or random_state")
    return XGBRegressor(**options), options


def _recursive_predict(
    estimator,
    feature_names: Sequence[str],
    feature_columns: Sequence[str],
    lags: Sequence[int],
    rolling_windows: Sequence[int],
    history: Sequence[float],
    dates: pd.DatetimeIndex,
    future_features: pd.DataFrame,
) -> np.ndarray:
    values = [float(value) for value in history]
    results: list[float] = []
    for position, timestamp in enumerate(dates):
        row: list[float] = []
        for column in feature_columns:
            row.append(float(future_features.iloc[position][column]))
        row.extend(_calendar_matrix(pd.DatetimeIndex([timestamp]))[0].tolist())
        for lag in lags:
            row.append(values[-lag])
        for window in rolling_windows:
            sample = np.asarray(values[-window:], dtype=np.float64)
            row.extend(
                (
                    float(sample.mean()),
                    float(sample.std(ddof=0)),
                    float(sample.min()),
                    float(sample.max()),
                )
            )
        features = pd.DataFrame([row], columns=list(feature_names), dtype=np.float64)
        prediction = float(np.asarray(estimator.predict(features), dtype=np.float64).reshape(-1)[0])
        if not np.isfinite(prediction):
            raise RuntimeError("forecast estimator returned a non-finite prediction")
        results.append(prediction)
        values.append(prediction)
    return np.asarray(results, dtype=np.float64)


class ForecastingModel:
    def __init__(self):
        raise TypeError("use fit_forecaster or ForecastingModel.load")

    def _forecast_features(
        self,
        horizon: int,
        future_features: pd.DataFrame | None,
    ) -> tuple[pd.DatetimeIndex, pd.DataFrame]:
        _positive_integer(horizon, "horizon")
        if horizon > 10000:
            raise ValueError("horizon must not exceed 10000 steps")
        dates = pd.date_range(
            start=self.last_date,
            periods=horizon + 1,
            freq=self.frequency,
        )[1:]
        columns = ["date", *self.feature_columns]
        if future_features is None:
            if self.feature_columns:
                raise ValueError("future_features are required for configured exogenous columns")
            future = pd.DataFrame({"date": dates})
        else:
            if not isinstance(future_features, pd.DataFrame):
                raise TypeError("future_features must be a pandas DataFrame")
            if not future_features.columns.is_unique:
                raise ValueError("future feature columns must be unique")
            if set(future_features.columns) != set(columns):
                raise ValueError(f"future_features must contain exactly {columns}")
            if len(future_features) != horizon:
                raise ValueError("future_features row count must equal horizon")
            future = future_features.loc[:, columns].copy()
            supplied_dates = pd.DatetimeIndex(pd.to_datetime(future["date"], errors="coerce"))
            if supplied_dates.isna().any() or not supplied_dates.equals(dates):
                raise ValueError("future feature dates must exactly match the forecast horizon")
            future["date"] = supplied_dates
        for column in self.feature_columns:
            values = pd.to_numeric(future[column], errors="coerce").to_numpy(dtype=np.float64)
            if not np.isfinite(values).all():
                raise ValueError(f"future feature {column!r} must contain finite numeric values")
            future[column] = values
        return dates, future.reset_index(drop=True)

    def _predict(self, features: pd.DataFrame) -> np.ndarray:
        if self._estimator is not None:
            result = self._estimator.predict(features)
        elif self.model_name == "lightgbm":
            result = self._native_model.predict(features)
        else:
            import xgboost as xgb

            matrix = xgb.DMatrix(features, feature_names=list(self.feature_names))
            result = self._native_model.predict(matrix)
        values = np.asarray(result, dtype=np.float64).reshape(-1)
        if values.size != len(features) or not np.isfinite(values).all():
            raise RuntimeError("forecast estimator returned an invalid prediction vector")
        return values

    def forecast(
        self,
        horizon: int,
        *,
        future_features: pd.DataFrame | None = None,
    ) -> pd.DataFrame:
        dates, future = self._forecast_features(horizon, future_features)
        history = self.history_targets.tolist()
        predictions: list[float] = []
        for position, timestamp in enumerate(dates):
            row: list[float] = []
            for column in self.feature_columns:
                row.append(float(future.iloc[position][column]))
            row.extend(_calendar_matrix(pd.DatetimeIndex([timestamp]))[0].tolist())
            for lag in self.lags:
                row.append(history[-lag])
            for window in self.rolling_windows:
                sample = np.asarray(history[-window:], dtype=np.float64)
                row.extend(
                    (
                        float(sample.mean()),
                        float(sample.std(ddof=0)),
                        float(sample.min()),
                        float(sample.max()),
                    )
                )
            features = pd.DataFrame([row], columns=list(self.feature_names), dtype=np.float64)
            prediction = float(self._predict(features)[0])
            predictions.append(prediction)
            history.append(prediction)
        result = pd.DataFrame(
            {
                "step": np.arange(1, horizon + 1, dtype=np.int64),
                "date": dates,
                "prediction": np.asarray(predictions, dtype=np.float64),
            }
        )
        if self.interval_radius is None:
            result["lower"] = np.nan
            result["upper"] = np.nan
        else:
            lower = result["prediction"].to_numpy(dtype=np.float64) - self.interval_radius
            upper = result["prediction"].to_numpy(dtype=np.float64) + self.interval_radius
            if not np.isfinite(lower).all() or not np.isfinite(upper).all():
                raise RuntimeError("forecast interval arithmetic exceeded the finite numeric range")
            result["lower"] = lower
            result["upper"] = upper
        result.attrs["model"] = self.model_name
        result.attrs["frequency"] = self.frequency
        result.attrs["interval_alpha"] = self.interval_alpha
        result.attrs["interval_radius"] = self.interval_radius
        return result

    def save(self, path: str | Path) -> Path:
        root = Path(path).expanduser()
        if root.exists():
            raise FileExistsError(root)
        root.parent.mkdir(parents=True, exist_ok=True)
        temporary = Path(tempfile.mkdtemp(prefix=f".{root.name}.", dir=root.parent))
        model_file = "model.txt" if self.model_name == "lightgbm" else "model.ubj"
        model_path = temporary / model_file
        try:
            if self.model_name == "lightgbm":
                booster = self._estimator.booster_ if self._estimator is not None else self._native_model
                booster.save_model(str(model_path))
            else:
                booster = self._estimator.get_booster() if self._estimator is not None else self._native_model
                booster.save_model(str(model_path))
            digest = _file_digest(model_path)
            manifest = {
                "format_version": _FORMAT_VERSION,
                "package_version": __version__,
                "model": self.model_name,
                "model_file": model_file,
                "model_sha256": digest,
                "feature_columns": list(self.feature_columns),
                "feature_names": list(self.feature_names),
                "lags": list(self.lags),
                "rolling_windows": list(self.rolling_windows),
                "frequency": self.frequency,
                "last_date": self.last_date.isoformat(),
                "history_targets": self.history_targets.tolist(),
                "interval_alpha": self.interval_alpha,
                "interval_radius": self.interval_radius,
                "fit_metadata": self.fit_metadata,
                "model_params": self.model_params,
            }
            (temporary / "manifest.json").write_text(
                json.dumps(manifest, indent=2, sort_keys=True, allow_nan=False) + "\n",
                encoding="utf-8",
            )
            temporary.rename(root)
        except Exception:
            shutil.rmtree(temporary, ignore_errors=True)
            raise
        return root

    @classmethod
    def load(cls, path: str | Path) -> "ForecastingModel":
        root = Path(path).expanduser().resolve()
        manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
        if manifest.get("format_version") != _FORMAT_VERSION:
            raise ValueError("unsupported forecasting artifact format")
        model_name = manifest.get("model")
        expected_file = "model.txt" if model_name == "lightgbm" else "model.ubj"
        if model_name not in {"lightgbm", "xgboost"} or manifest.get("model_file") != expected_file:
            raise ValueError("forecasting artifact has an unsupported model contract")
        model_path = root / expected_file
        if model_path.is_symlink() or not model_path.is_file():
            raise ValueError("forecasting artifact model file is missing or unsafe")
        digest = _file_digest(model_path)
        if digest != manifest.get("model_sha256"):
            raise ValueError("forecasting artifact checksum verification failed")
        instance = cls.__new__(cls)
        if model_name == "lightgbm":
            from lightgbm import Booster

            instance._native_model = Booster(model_file=str(model_path))
        else:
            import xgboost as xgb

            instance._native_model = xgb.Booster()
            instance._native_model.load_model(str(model_path))
        instance._estimator = None
        instance.model_name = model_name
        instance.feature_columns = tuple(manifest["feature_columns"])
        instance.feature_names = tuple(manifest["feature_names"])
        instance.lags = tuple(manifest["lags"])
        instance.rolling_windows = tuple(manifest["rolling_windows"])
        instance.frequency = manifest["frequency"]
        instance.last_date = pd.Timestamp(manifest["last_date"])
        instance.history_targets = np.asarray(manifest["history_targets"], dtype=np.float64)
        instance.interval_alpha = float(manifest["interval_alpha"])
        if not np.isfinite(instance.interval_alpha) or not 0.0 < instance.interval_alpha < 1.0:
            raise ValueError("forecasting artifact interval alpha is invalid")
        radius = manifest.get("interval_radius")
        instance.interval_radius = None if radius is None else float(radius)
        if instance.interval_radius is not None and (
            not np.isfinite(instance.interval_radius) or instance.interval_radius < 0.0
        ):
            raise ValueError("forecasting artifact interval radius is invalid")
        instance.fit_metadata = dict(manifest.get("fit_metadata", {}))
        instance.model_params = dict(manifest.get("model_params", {}))
        lookback = max((*instance.lags, *instance.rolling_windows))
        if instance.history_targets.size < lookback or not np.isfinite(instance.history_targets).all():
            raise ValueError("forecasting artifact history is invalid")
        expected_names = _feature_names(
            instance.feature_columns,
            instance.lags,
            instance.rolling_windows,
        )
        if instance.feature_names != expected_names:
            raise ValueError("forecasting artifact feature schema is invalid")
        return instance


def fit_forecaster(
    frame: pd.DataFrame,
    *,
    model: str = "lightgbm",
    feature_columns: Sequence[str] = (),
    lags: Sequence[int] = (1, 7, 14),
    rolling_windows: Sequence[int] = (7, 14),
    frequency: str | None = None,
    calibration_size: int = 56,
    interval_alpha: float = 0.1,
    n_estimators: int = 500,
    n_jobs: int = 4,
    random_state: int = 20261226,
    model_params: Mapping[str, Any] | None = None,
) -> ForecastingModel:
    _positive_integer(n_estimators, "n_estimators")
    _positive_integer(n_jobs, "n_jobs")
    if isinstance(random_state, bool) or not isinstance(random_state, int):
        raise ValueError("random_state must be an integer")
    if isinstance(calibration_size, bool) or not isinstance(calibration_size, int) or calibration_size < 0:
        raise ValueError("calibration_size must be a non-negative integer")
    if (
        isinstance(interval_alpha, bool)
        or not isinstance(interval_alpha, Real)
        or not np.isfinite(float(interval_alpha))
        or not 0.0 < float(interval_alpha) < 1.0
    ):
        raise ValueError("interval_alpha must be a finite number between zero and one")
    interval_alpha = float(interval_alpha)
    feature_names = _normalize_columns(feature_columns, "feature_columns")
    lag_values = _normalize_windows(lags, "lags", allow_empty=True)
    window_values = _normalize_windows(rolling_windows, "rolling_windows", allow_empty=True)
    if not lag_values and not window_values:
        raise ValueError("at least one lag or rolling window must be configured")
    normalized, selected_frequency = _normalize_history(frame, feature_names, frequency)
    lookback = max((*lag_values, *window_values))
    if calibration_size >= len(normalized) - lookback:
        raise ValueError("calibration_size leaves insufficient training history")
    if model_params is not None:
        try:
            json.dumps(dict(model_params), allow_nan=False)
        except (TypeError, ValueError) as exc:
            raise ValueError("model_params must contain finite JSON-compatible values") from exc
    training_frame = normalized.iloc[: len(normalized) - calibration_size] if calibration_size else normalized
    estimator, _ = _estimator(
        model,
        n_estimators,
        n_jobs,
        random_state,
        model_params,
    )
    training_x, training_y, names = _supervised_matrix(
        training_frame,
        feature_names,
        lag_values,
        window_values,
    )
    estimator.fit(training_x, training_y)
    interval_radius = None
    if calibration_size:
        calibration_frame = normalized.iloc[-calibration_size:].reset_index(drop=True)
        future = calibration_frame.loc[:, ["date", *feature_names]]
        calibration_dates = pd.DatetimeIndex(calibration_frame["date"])
        initial_history = training_frame["target"].to_numpy(dtype=np.float64)
        predictions = _recursive_predict(
            estimator,
            names,
            feature_names,
            lag_values,
            window_values,
            initial_history,
            calibration_dates,
            future,
        )
        actual = calibration_frame["target"].to_numpy(dtype=np.float64)
        errors = np.abs(actual - predictions)
        if not np.isfinite(errors).all():
            raise RuntimeError("calibration error arithmetic exceeded the finite numeric range")
        rank = min(errors.size, int(np.ceil((errors.size + 1) * (1.0 - interval_alpha))))
        interval_radius = float(np.partition(errors, rank - 1)[rank - 1])
    final_x, final_y, final_names = _supervised_matrix(
        normalized,
        feature_names,
        lag_values,
        window_values,
    )
    if final_names != names:
        raise RuntimeError("feature schema changed between calibration and final fit")
    final_estimator, final_parameters = _estimator(
        model,
        n_estimators,
        n_jobs,
        random_state,
        model_params,
    )
    final_estimator.fit(final_x, final_y)
    instance = ForecastingModel.__new__(ForecastingModel)
    instance._estimator = final_estimator
    instance._native_model = None
    instance.model_name = model
    instance.feature_columns = feature_names
    instance.feature_names = names
    instance.lags = lag_values
    instance.rolling_windows = window_values
    instance.frequency = selected_frequency
    instance.last_date = pd.Timestamp(normalized["date"].iloc[-1])
    instance.history_targets = normalized["target"].to_numpy(dtype=np.float64)[-lookback:]
    instance.interval_alpha = float(interval_alpha)
    instance.interval_radius = interval_radius
    instance.model_params = final_parameters
    instance.fit_metadata = {
        "rows": int(len(normalized)),
        "training_feature_rows": int(len(final_y)),
        "calibration_rows": int(calibration_size),
        "training_start": pd.Timestamp(normalized["date"].iloc[0]).isoformat(),
        "training_end": instance.last_date.isoformat(),
        "frequency": selected_frequency,
        "feature_columns": list(feature_names),
        "feature_names": list(names),
        "interval_method": "single_origin_recursive_absolute_error_quantile" if calibration_size else None,
        "interval_warning": "empirical calibration is not a coverage guarantee under temporal dependence or distribution shift",
    }
    return instance


def backtest_forecaster(
    frame: pd.DataFrame,
    *,
    model: str = "lightgbm",
    feature_columns: Sequence[str] = (),
    horizon: int = 30,
    n_splits: int = 4,
    gap: int = 0,
    min_train_size: int = 180,
    seasonal_period: int = 7,
    lags: Sequence[int] = (1, 7, 14),
    rolling_windows: Sequence[int] = (7, 14),
    frequency: str | None = None,
    n_estimators: int = 300,
    n_jobs: int = 4,
    random_state: int = 20261226,
    model_params: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    _positive_integer(horizon, "horizon")
    _positive_integer(n_splits, "n_splits", minimum=2)
    _positive_integer(min_train_size, "min_train_size")
    _positive_integer(seasonal_period, "seasonal_period")
    if isinstance(gap, bool) or not isinstance(gap, int) or gap < 0:
        raise ValueError("gap must be a non-negative integer")
    feature_names = _normalize_columns(feature_columns, "feature_columns")
    normalized, selected_frequency = _normalize_history(frame, feature_names, frequency)
    lag_values = _normalize_windows(lags, "lags", allow_empty=True)
    window_values = _normalize_windows(rolling_windows, "rolling_windows", allow_empty=True)
    if not lag_values and not window_values:
        raise ValueError("at least one lag or rolling window must be configured")
    lookback = max((*lag_values, *window_values))
    first_test_start = len(normalized) - n_splits * horizon
    if first_test_start - gap < max(min_train_size, lookback + 2):
        raise ValueError("insufficient observations for the requested backtest geometry")
    if seasonal_period > first_test_start - gap:
        raise ValueError("seasonal_period exceeds the available training history")
    target = normalized["target"].to_numpy(dtype=np.float64)
    fold_records: list[dict[str, Any]] = []
    baseline_errors: dict[str, list[dict[str, float | int | None]]] = {
        "last_value": [],
        "seasonal_naive": [],
    }
    model_metrics: list[dict[str, float | int | None]] = []
    horizon_errors: list[np.ndarray] = []
    for fold_number in range(n_splits):
        test_start = first_test_start + fold_number * horizon
        test_end = test_start + horizon
        train_end = test_start - gap
        train_frame = normalized.iloc[:train_end].reset_index(drop=True)
        validation_frame = normalized.iloc[train_end:test_end].reset_index(drop=True)
        fitted = fit_forecaster(
            train_frame,
            model=model,
            feature_columns=feature_names,
            lags=lags,
            rolling_windows=rolling_windows,
            frequency=selected_frequency,
            calibration_size=0,
            n_estimators=n_estimators,
            n_jobs=n_jobs,
            random_state=random_state,
            model_params=model_params,
        )
        future = validation_frame.loc[:, ["date", *feature_names]]
        prediction_frame = fitted.forecast(gap + horizon, future_features=future if feature_names else None)
        prediction = prediction_frame["prediction"].to_numpy(dtype=np.float64)[gap:]
        actual = target[test_start:test_end]
        metrics = regression_metrics(actual, prediction)
        last_prediction = np.full(horizon, target[train_end - 1], dtype=np.float64)
        seasonal_prediction = np.resize(target[train_end - seasonal_period:train_end], horizon)
        last_metrics = regression_metrics(actual, last_prediction)
        seasonal_metrics = regression_metrics(actual, seasonal_prediction)
        model_metrics.append(metrics)
        horizon_errors.append(np.abs(actual - prediction))
        baseline_errors["last_value"].append(last_metrics)
        baseline_errors["seasonal_naive"].append(seasonal_metrics)
        fold_records.append(
            {
                "fold": fold_number + 1,
                "train_rows": int(train_end),
                "gap_rows": int(gap),
                "test_start": int(test_start),
                "test_end": int(test_end),
                "horizon": int(horizon),
                "model_metrics": metrics,
                "last_value_metrics": last_metrics,
                "seasonal_naive_metrics": seasonal_metrics,
            }
        )
    def summarize(records: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
        summary: dict[str, Any] = {}
        for metric in ("mae", "rmse", "mape_pct", "wape_pct", "smape_pct"):
            values = np.asarray(
                [record[metric] for record in records if record.get(metric) is not None],
                dtype=np.float64,
            )
            summary[metric] = None if values.size == 0 else {
                "mean": float(values.mean()),
                "std": float(values.std(ddof=1)) if values.size > 1 else 0.0,
                "median": float(np.median(values)),
            }
        return summary
    errors = np.vstack(horizon_errors)
    horizon_report = [
        {
            "step": step + 1,
            "mae": float(errors[:, step].mean()),
            "rmse": float(np.sqrt(np.mean(np.square(errors[:, step])))),
        }
        for step in range(horizon)
    ]
    return {
        "schema_version": 1,
        "model": model,
        "frequency": selected_frequency,
        "horizon": horizon,
        "folds": fold_records,
        "summary": {
            "model": summarize(model_metrics),
            "last_value": summarize(baseline_errors["last_value"]),
            "seasonal_naive": summarize(baseline_errors["seasonal_naive"]),
        },
        "horizon_error_profile": horizon_report,
        "selection_note": "Compare each model with both baselines; performance is data- and horizon-dependent.",
    }
