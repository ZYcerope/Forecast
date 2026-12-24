from __future__ import annotations

import json
from pathlib import Path
import sys
from types import SimpleNamespace

from jsonschema import Draft202012Validator, FormatChecker

from timber.training import evaluate


class SchemaFakeRegressor:
    def __init__(self, **parameters):
        self.parameters = parameters
        self.mean = 0.0

    def fit(self, features, target):
        self.mean = float(sum(target) / len(target))
        return self

    def predict(self, features):
        return [self.mean] * len(features)


def test_benchmark_report_validates_against_published_json_schema(monkeypatch):
    monkeypatch.setitem(
        sys.modules,
        "lightgbm",
        SimpleNamespace(LGBMRegressor=SchemaFakeRegressor),
    )
    schema_path = (
        Path(__file__).resolve().parents[1]
        / "docs"
        / "schemas"
        / "benchmark-report.schema.json"
    )
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)

    report = evaluate(
        seed=73,
        rows=720,
        models=("lightgbm",),
        n_splits=2,
        test_size=40,
        gap=14,
        min_train_size=100,
        holdout_size=30,
        holdout_gap=10,
        benchmark_repeats=1,
    )
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = sorted(validator.iter_errors(report), key=lambda error: list(error.path))
    assert errors == [], "\n".join(error.message for error in errors)
    assert report["models"]["lightgbm"]["std_repeat_mean_fold_score"] is None
