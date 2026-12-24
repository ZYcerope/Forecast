"""Validated experiment-profile loading and canonical configuration identity."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
from typing import Any

@dataclass(frozen=True, slots=True)
class ExperimentProfile:
    name: str
    model: str
    validation: dict[str, Any]
    digest: str
    config: dict[str, Any]

def load_profile(path: str | Path) -> ExperimentProfile:
    source = Path(path)
    raw = json.loads(source.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("experiment profile must be a JSON object")
    name = raw.get("name")
    model = raw.get("model")
    validation = raw.get("validation")
    if not isinstance(name, str) or not name.strip():
        raise ValueError("profile name must be a non-empty string")
    if model not in {"lightgbm", "xgboost"}:
        raise ValueError("model must be lightgbm or xgboost")
    if not isinstance(validation, dict):
        raise ValueError("validation must be an object")
    if validation.get("strategy") != "expanding_window":
        raise ValueError("validation strategy must be expanding_window")
    for key, minimum in (("folds", 2), ("test_size", 1), ("gap", 0)):
        value = validation.get(key)
        if not isinstance(value, int) or isinstance(value, bool) or value < minimum:
            raise ValueError(f"validation.{key} must be an integer >= {minimum}")
    canonical = json.dumps(raw, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return ExperimentProfile(name.strip(), model, validation.copy(), digest, raw)
