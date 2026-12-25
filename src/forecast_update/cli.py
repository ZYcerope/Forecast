"""Command-line interface for Forecast Update."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from . import __version__
from .training import evaluate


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
    benchmark.add_argument("--output", type=Path)
    benchmark.add_argument("--compact", action="store_true")

    commands.add_parser("version", help="print the installed package version")
    return parser


def main() -> None:
    args = _parser().parse_args()
    if args.command == "version":
        print(__version__)
        return

    report = evaluate(
        seed=args.seed,
        n_estimators=args.n_estimators,
        n_jobs=args.n_jobs,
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
