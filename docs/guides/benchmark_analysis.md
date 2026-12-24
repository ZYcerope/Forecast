# Benchmark analysis workflow

## Purpose

Use this guide to run, inspect, and preserve a comparable LightGBM/XGBoost experiment. The root README is the project map; this guide is the task-level operating procedure.

## Run a baseline evaluation

    python -m pip install -e ".[dev]"
    timber benchmark --seed 20261224

The CLI writes a JSON benchmark report to standard output. Save it to a run-specific location rather than overwriting an earlier run:

    mkdir -p artifacts/runs
    timber benchmark --seed 20261224 > artifacts/runs/benchmark-20261224.json

## What to inspect

| Report area | Questions |
|---|---|
| dataset | Is the series synthetic or caller-supplied? Does the fingerprint match the intended input? |
| feature_columns | Are all source features available at the forecast origin? Is target excluded? |
| validation | Are fold widths, gap, and minimum training history correct? |
| models | Are both boosters evaluated on identical folds? |
| baselines | Does a learned model improve on last-value and seasonal-naive references? |
| timing | Are fit and prediction costs reported separately? |
| holdout | Was the champion frozen before the final holdout was read? |
| environment | Are interpreter, platform, and model-library versions recorded? |

## Produce an interactive visual report

When the full optional visualization profile is installed, load a saved JSON report and render a Plotly HTML artifact:

    python - <<'PY'
    import json
    from timber.visualization import save_benchmark_html

    with open("artifacts/runs/benchmark-20261224.json", encoding="utf-8") as stream:
        report = json.load(stream)

    save_benchmark_html(
        report,
        "artifacts/runs/benchmark-20261224.html",
    )
    PY

The chart compares fold-level MAE and median fit/prediction timing. It does not replace the JSON report, raw predictions, metric definitions, or environment metadata.

## Reproduction checklist

- [ ] Record the source commit.
- [ ] Preserve the dataset fingerprint and extraction details.
- [ ] Preserve the resolved dependency environment.
- [ ] Preserve fold boundaries and feature availability rules.
- [ ] Compare the same model parameters and thread budget.
- [ ] Keep holdout evaluation after model selection.
- [ ] Report the baseline metrics alongside booster metrics.
- [ ] Distinguish synthetic validation from external evidence.

A report that lacks these details may still be useful for exploration, but it should not be described as a controlled benchmark.
