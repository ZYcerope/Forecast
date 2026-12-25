# Empirical prediction intervals

## Purpose and scope

Forecast Update calibrates symmetric prediction intervals from absolute errors on expanding-window, out-of-fold development predictions. The selected estimator is refit on the full development prefix. The interval radius is then applied to each sealed-holdout point forecast.

This is an empirical rolling-origin calibration procedure. It is **not** a distribution-free guarantee for time series. Temporal dependence, changing variance, structural breaks, seasonality shifts, and covariate drift can cause holdout coverage to differ from nominal coverage.

## Method

For a nominal miscoverage rate `alpha` and `n` out-of-fold residuals:

1. Fit each model only on the training prefix defined by its chronological fold.
2. Store its predictions for that fold's future validation window.
3. After model selection, pool absolute errors from the selected model's development folds.
4. Use the finite-sample order statistic with rank `min(n, ceil((n + 1) * (1 - alpha)))`.
5. Refit the selected model on the complete development prefix.
6. Produce holdout point predictions and symmetric bounds: `lower = prediction - radius`, `upper = prediction + radius`.
7. Evaluate empirical coverage, coverage gap, mean and median width, misses, and the Winkler interval score exactly once on the sealed holdout.

No holdout target is used to select the champion or calibrate the radius. Fold predictions are out-of-sample relative to their own training prefixes.

## Interpretation

- **Nominal coverage** is the requested target, such as 90% when `alpha=0.1`.
- **Empirical coverage** is the fraction of holdout actuals inside their intervals.
- **Coverage gap** is empirical coverage minus nominal coverage.
- **Mean interval width** measures sharpness in target units.
- **Winkler interval score** rewards narrow intervals but penalizes misses.
- **Calibration rows and quantile rank** expose how much evidence determines the radius.

An interval can be too wide to be useful or too narrow to cover future outcomes. A good point forecast does not imply good interval calibration. Review coverage and width together and segment errors by time, target magnitude, and relevant entities where sample size permits.

## Drift and limitations

The benchmark also reports a population-stability score for each predictor, comparing the development prefix with the sealed holdout. PSI is a descriptive distribution-shift statistic. It does not prove that drift caused a performance change, and a universal alert threshold should not be imposed without domain context.

The current implementation uses one pooled symmetric radius. It does not provide conditional, group-specific, asymmetric, or multi-horizon coverage guarantees. For strong non-stationarity, evaluate rolling recalibration windows and interval methods designed for dependent time series. Preserve forecast-origin feature-availability rules: future information must never enter a predictor.

## Acceptance criteria

A reviewed interval report contains the split plan, out-of-fold calibration row count, alpha, order-statistic rank, radius, aligned holdout actuals and bounds, empirical coverage, interval score, residual diagnostics, and stated limitations. Missing evidence must be labelled as unavailable rather than implied.


## When to use this guide

Use this procedure when the project requires prediction intervals. First state the prediction horizon, timestamp meaning, entity grain, and the time at which each input becomes observable. Temporal modeling is only valid when these semantics are explicit.

## Procedure

1. Capture the source name, license, extraction timestamp, and checksum.
2. Validate required columns, types, uniqueness, null handling, and time ordering.
3. Define transformations without looking into future rows.
4. Freeze split boundaries before fitting model parameters.
5. Apply identical data slices to LightGBM and XGBoost.
6. Save predictions and per-fold metric records.
7. Inspect errors by time, target magnitude, and relevant groups.
8. Document assumptions and limitations alongside the result.

## Review questions

- Could any feature contain information published after the prediction cutoff?
- Does the method remain valid with missing dates or irregular sampling?
- Are observations from the same entity allowed across train and test?
- Does the metric reflect the actual decision cost?
- Is a naive or seasonal baseline included?

## Acceptance criteria

The guide is complete when the data contract passes, the temporal split manifest is inspectable, tests cover edge cases, and the report distinguishes synthetic validation from external evidence. If a step cannot be measured, label it unmeasured rather than implying success.
