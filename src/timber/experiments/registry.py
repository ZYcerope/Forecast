"""Strict experiment-profile loading, validation, and canonical content identity."""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
from typing import Any

_MAX_PROFILE_BYTES = 1024 * 1024
_ALLOWED_MODELS = {"lightgbm", "xgboost"}
_ALLOWED_VALIDATION = {
    "strategy",
    "n_splits",
    "folds",
    "test_size",
    "gap",
    "min_train_size",
}


@dataclass(frozen=True, slots=True)
class ExperimentProfile:
    name: str
    model: str
    validation: dict[str, Any]
    digest: str
    config: dict[str, Any]
    parameters: dict[str, Any]
    seed: int


def _reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _reject_nonstandard_constant(value: str) -> None:
    raise ValueError(f"non-standard JSON numeric constant is not allowed: {value}")


def _require_integer(value: Any, *, field: str, minimum: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ValueError(f"{field} must be an integer greater than or equal to {minimum}")
    return value


def _validate_json_value(value: Any, *, path: str = "parameters") -> None:
    if value is None or isinstance(value, (str, bool, int)):
        return
    if isinstance(value, float):
        if not (float("-inf") < value < float("inf")):
            raise ValueError(f"{path} contains a non-finite number")
        return
    if isinstance(value, list):
        for index, item in enumerate(value):
            _validate_json_value(item, path=f"{path}[{index}]")
        return
    if isinstance(value, dict):
        for key, item in value.items():
            if not isinstance(key, str):
                raise ValueError(f"{path} keys must be strings")
            _validate_json_value(item, path=f"{path}.{key}")
        return
    raise ValueError(f"{path} contains an unsupported JSON value: {type(value).__name__}")


def load_profile(path: str | Path) -> ExperimentProfile:
    """Load a baseline or search profile and normalise its temporal settings.

    Both historical folds and current n_splits fields are accepted. The returned
    validation dictionary always uses n_splits. Duplicate JSON keys, non-standard
    NaN/Infinity constants, oversized files, and unknown validation fields fail
    before a model can start training.
    """
    source = Path(path).expanduser()
    size = source.stat().st_size
    if size > _MAX_PROFILE_BYTES:
        raise ValueError(f"experiment profile exceeds {_MAX_PROFILE_BYTES} bytes")

    raw = json.loads(
        source.read_text(encoding="utf-8"),
        object_pairs_hook=_reject_duplicate_keys,
        parse_constant=_reject_nonstandard_constant,
    )
    if not isinstance(raw, dict):
        raise ValueError("experiment profile must be a JSON object")

    model = raw.get("model")
    if model not in _ALLOWED_MODELS:
        raise ValueError(f"model must be one of {', '.join(sorted(_ALLOWED_MODELS))}")

    name = raw.get("name", source.stem)
    if not isinstance(name, str) or not name.strip():
        raise ValueError("profile name must be a non-empty string")

    seed = _require_integer(raw.get("seed", 20261224), field="seed", minimum=0)
    parameters = raw.get("parameters", {})
    if not isinstance(parameters, dict):
        raise ValueError("parameters must be a JSON object")
    _validate_json_value(parameters)

    validation = raw.get("validation")
    if not isinstance(validation, dict):
        raise ValueError("validation must be an object")
    unknown_validation = validation.keys() - _ALLOWED_VALIDATION
    if unknown_validation:
        raise ValueError(
            "unknown validation fields: " + ", ".join(sorted(unknown_validation))
        )
    strategy = validation.get("strategy", "expanding_window")
    if strategy != "expanding_window":
        raise ValueError("validation strategy must be expanding_window")

    configured_splits = validation.get("n_splits", validation.get("folds", 8))
    if "n_splits" in validation and "folds" in validation:
        if validation["n_splits"] != validation["folds"]:
            raise ValueError("validation.n_splits and validation.folds disagree")
    normalized_validation = {
        "strategy": strategy,
        "n_splits": _require_integer(
            configured_splits, field="validation.n_splits", minimum=2
        ),
        "test_size": _require_integer(
            validation.get("test_size", 90), field="validation.test_size", minimum=1
        ),
        "gap": _require_integer(
            validation.get("gap", 14), field="validation.gap", minimum=0
        ),
        "min_train_size": _require_integer(
            validation.get("min_train_size", 540),
            field="validation.min_train_size",
            minimum=1,
        ),
    }

    search = raw.get("search", {})
    if not isinstance(search, dict):
        raise ValueError("search must be a JSON object")
    if search:
        if search.get("engine") != "optuna":
            raise ValueError("search.engine must be optuna when a search block is present")
        if search.get("sampler", "tpe") not in {"tpe", "random"}:
            raise ValueError("search.sampler must be tpe or random")
        _require_integer(search.get("trials", 30), field="search.trials", minimum=1)
        _require_integer(search.get("seed", seed), field="search.seed", minimum=0)

    objective = raw.get("objective", raw.get("selection_metric", "mean_fold_mae"))
    if objective not in {"mean_fold_mae", "mae"}:
        raise ValueError("objective must be mean_fold_mae or mae")

    holdout_policy = raw.get(
        "holdout_access",
        raw.get("holdout_policy", "final_once"),
    )
    if holdout_policy not in {"final_once", "sealed_until_search_is_complete"}:
        raise ValueError("unsupported holdout access policy")

    normalized = dict(raw)
    normalized["name"] = name.strip()
    normalized["seed"] = seed
    normalized["validation"] = normalized_validation
    normalized["parameters"] = parameters
    normalized["objective"] = objective
    normalized["holdout_policy"] = holdout_policy
    _validate_json_value(normalized)
    canonical = json.dumps(
        normalized,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    )
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return ExperimentProfile(
        name=name.strip(),
        model=model,
        validation=normalized_validation,
        digest=digest,
        config=normalized,
        parameters=parameters.copy(),
        seed=seed,
    )
