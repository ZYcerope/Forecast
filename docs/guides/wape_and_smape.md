# WAPE and sMAPE

## Formula and implementation

WAPE is calculated as 100 × sum(abs(prediction - actual)) / sum(abs(actual)). It is undefined when the denominator is at or below epsilon. It gives more influence to larger target values.

sMAPE is calculated as 100 × mean(2 × abs(prediction - actual) / (abs(actual) + abs(prediction))). Rows where both absolute terms are at or below epsilon are excluded. The report includes smape_rows.

Use the shared implementation:

    from timber.metrics import regression_metrics

    result = regression_metrics(
        y_true,
        y_pred,
        epsilon=1e-8,
    )
    print(result["wape_pct"], result["smape_pct"])

## Interpretation

WAPE is useful for aggregate absolute error but can hide small-volume segments. sMAPE reduces the extreme asymmetry of MAPE but still needs its denominator convention stated. Do not compare values produced by libraries with different zero rules or factor-of-two conventions.

## Review checklist

- [ ] Actual and prediction arrays are aligned and finite.
- [ ] Epsilon is recorded.
- [ ] Undefined denominators remain null rather than being replaced by zero.
- [ ] WAPE and sMAPE are read beside MAE/RMSE and residual diagnostics.
- [ ] Segment-level results are checked where aggregate weighting could hide local failures.
