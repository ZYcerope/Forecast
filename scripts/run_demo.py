"""Run the standard Forecast Update demonstration benchmark."""
from __future__ import annotations

import json

from forecast_update.training import evaluate


def main() -> None:
    report = evaluate(seed=20261225)
    print(json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    main()
