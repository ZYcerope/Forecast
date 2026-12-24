"""Command-line entry point for reproducible benchmark runs."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import tempfile
from collections.abc import Sequence
from typing import Any

from . import __version__
from .training import evaluate


def _parse_models(value: str) -> tuple[str, ...]:
    models = tuple(name.strip() for name in value.split(",") if name.strip())
    allowed = {"lightgbm", "xgboost"}
    if not models or len(set(models)) != len(models) or set(models) - allowed:
        raise argparse.ArgumentTypeError(
            "models must be a comma-separated selection of lightgbm and xgboost"
        )
    return models


def _write_json_atomic(destination: str | Path, payload: dict[str, Any]) -> Path:
    target = Path(destination).expanduser()
    if target.suffix.lower() != ".json":
        raise ValueError("benchmark report output must use a .json extension")
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary_name: str | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=target.parent,
            prefix=f".{target.stem}.",
            suffix=".tmp",
            delete=False,
        ) as stream:
            temporary_name = stream.name
            json.dump(payload, stream, indent=2, sort_keys=True, allow_nan=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        Path(temporary_name).replace(target)
    except Exception:
        if temporary_name is not None:
            Path(temporary_name).unlink(missing_ok=True)
        raise
    return target


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="timber",
        description="Run reproducible time-aware LightGBM and XGBoost benchmarks.",
    )
    parser.add_argument("--version", action="version", version=f"timber {__version__}")
    parser.add_argument("command", choices=["benchmark"])
    parser.add_argument("--seed", type=int, default=20261224)
    parser.add_argument("--rows", type=int, default=2184)
    parser.add_argument("--models", type=_parse_models, default=("lightgbm", "xgboost"))
    parser.add_argument("--n-splits", type=int, default=8)
    parser.add_argument("--test-size", type=int, default=90)
    parser.add_argument("--gap", type=int, default=14)
    parser.add_argument("--min-train-size", type=int, default=540)
    parser.add_argument("--holdout-size", type=int, default=180)
    parser.add_argument("--holdout-gap", type=int, default=14)
    parser.add_argument("--n-jobs", type=int, default=4)
    parser.add_argument("--benchmark-repeats", type=int, default=1)
    parser.add_argument("--selection-metric", choices=["mae", "rmse", "mape_pct"], default="mae")
    parser.add_argument("--output", type=Path, help="Atomically write the benchmark JSON report.")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    report = evaluate(
        seed=args.seed,
        rows=args.rows,
        models=args.models,
        n_splits=args.n_splits,
        test_size=args.test_size,
        gap=args.gap,
        min_train_size=args.min_train_size,
        holdout_size=args.holdout_size,
        holdout_gap=args.holdout_gap,
        n_jobs=args.n_jobs,
        selection_metric=args.selection_metric,
        benchmark_repeats=args.benchmark_repeats,
    )
    if args.output is not None:
        report_path = _write_json_atomic(args.output, report)
        report["report_path"] = str(report_path.resolve())
    print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
