# Reproducing and benchmarking a Timber run

## Install

    python -m venv .venv
    source .venv/bin/activate
    python -m pip install --upgrade pip
    python -m pip install -e ".[dev]"

For the optional research and analytical storage stack:

    python -m pip install -e ".[dev,full]"

## Run the default benchmark

    timber benchmark --seed 20261224 --output artifacts/default-run.json

## Run repeated cross-validation timing

    timber benchmark --seed 20261224 --benchmark-repeats 5 --n-jobs 4 --output artifacts/repeated-run.json

Each repetition measures development-fold fits and predictions. The final holdout remains sealed during the repetitions and is evaluated once after the champion selection. The report includes median and interquartile range across repetitions.

## Compare a single model

    timber benchmark --models lightgbm --benchmark-repeats 5
    timber benchmark --models xgboost --benchmark-repeats 5

Run both commands on the same machine, with the same seed, data size, fold configuration, and thread budget. Save each JSON report. Do not compare timings collected under different concurrent workloads as though they were controlled.

## Validate a report

The JSON output records dataset fingerprint, ordered feature names, software versions, platform metadata, model parameters, validation geometry, out-of-fold metrics, and final holdout metrics. Preserve the output with its Git commit and dependency resolution.

For model files and additional report assets, write a SHA-256 manifest and verify it before reuse. A manifest detects accidental modification; it is not a digital signature or a trust anchor.

## Interpretation

Synthetic data exists to test reproducibility and software contracts. Its scores are not a forecast-quality claim. Use a properly licensed, point-in-time dataset and document the extraction procedure before publishing model-quality conclusions.
