"""Command-line interface for Forecast Update."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from ._version import __version__
from .data.loaders.csv import read_csv_frame
from .training import evaluate


def _parse_columns(value: str) -> list[str]:
    columns = [item.strip() for item in value.split(",")]
    if not columns or any(not item for item in columns) or len(set(columns)) != len(columns):
        raise argparse.ArgumentTypeError(
            "feature columns must be unique, non-empty comma-separated names"
        )
    return columns


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="forecast-update",
        description="Run reproducible time-aware forecasting quality evaluations.",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    benchmark = commands.add_parser(
        "benchmark",
        help="compare LightGBM and XGBoost on chronological folds",
    )
    benchmark.add_argument("--seed", type=int, default=20261225)
    benchmark.add_argument("--n-estimators", type=int, default=700)
    benchmark.add_argument("--n-jobs", type=int, default=4)
    benchmark.add_argument("--input-csv", type=Path, help="bounded local CSV with date and target columns")
    benchmark.add_argument("--date-column", default="date")
    benchmark.add_argument("--target-column", default="target")
    benchmark.add_argument("--feature-columns", type=_parse_columns)
    benchmark.add_argument("--n-splits", type=int, default=8)
    benchmark.add_argument("--test-size", type=int, default=90)
    benchmark.add_argument("--gap", type=int, default=14)
    benchmark.add_argument("--min-train-size", type=int, default=540)
    benchmark.add_argument("--holdout-size", type=int, default=180)
    benchmark.add_argument("--seasonal-period", type=int, default=7)
    benchmark.add_argument("--selection-metric", choices=("mae", "rmse"), default="mae")
    benchmark.add_argument("--interval-alpha", type=float, default=0.1)
    benchmark.add_argument("--output", type=Path)
    benchmark.add_argument("--compact", action="store_true")

    commands.add_parser("version", help="print the installed package version")
    return parser


def main() -> None:
    parser = _parser()
    args = parser.parse_args()
    if args.command == "version":
        print(__version__)
        return

    if args.input_csv is None:
        if args.date_column != "date" or args.target_column != "target":
            parser.error("--date-column and --target-column require --input-csv")
        frame = None
    else:
        frame = read_csv_frame(
            args.input_csv,
            date_column=args.date_column,
            target_column=args.target_column,
        )

    report = evaluate(
        seed=args.seed,
        frame=frame,
        feature_columns=args.feature_columns,
        n_splits=args.n_splits,
        test_size=args.test_size,
        gap=args.gap,
        min_train_size=args.min_train_size,
        holdout_size=args.holdout_size,
        n_estimators=args.n_estimators,
        n_jobs=args.n_jobs,
        seasonal_period=args.seasonal_period,
        selection_metric=args.selection_metric,
        interval_alpha=args.interval_alpha,
    )
    payload = json.dumps(
        report,
        indent=None if args.compact else 2,
        ensure_ascii=False,
        allow_nan=False,
    )
    if args.output is None:
        print(payload)
        return

    args.output.parent.mkdir(parents=True, exist_ok=True)
    temporary = args.output.with_name(args.output.name + ".tmp")
    try:
        temporary.write_text(payload + "\n", encoding="utf-8")
        temporary.replace(args.output)
    finally:
        temporary.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
