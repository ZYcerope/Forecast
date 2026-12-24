# MASE

## Formula

For a seasonal period m, calculate the training-only scale:

    scale = mean(abs(y[t] - y[t-m])) over training rows

Then calculate:

    MASE = evaluation_MAE / scale

The period m should reflect the cadence and seasonal structure, not simply a default chosen for convenience. For daily data with a weekly pattern, m=7 is a reasonable candidate; justify it for each dataset.

## Python usage

    from timber.metrics import regression_metrics

    result = regression_metrics(
        y_true,
        y_pred,
        y_train=y_train,
        seasonal_period=7,
    )
    print(result["mase"], result["mase_scale"])

Only training observations may be used for the scale. Using validation or holdout target values leaks information into the metric. MASE is undefined if the training naive scale is at or below epsilon. Undefined values remain None.

## Review checklist

- [ ] Training history is longer than the seasonal period.
- [ ] The seasonal period matches the sampling cadence.
- [ ] The scale is computed from training data only.
- [ ] A near-zero scale is reported as undefined.
- [ ] MASE is interpreted with MAE and the seasonal-naive baseline.
