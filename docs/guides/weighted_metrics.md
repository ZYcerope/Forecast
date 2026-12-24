# Weighted metrics

## WAPE versus weighted averages

Timber's WAPE is an aggregate ratio:

    100 × sum(abs(prediction - actual)) / sum(abs(actual))

It is not the unweighted mean of row-level percentage errors. Rows with larger absolute targets contribute more to the total. If the absolute-target denominator is at or below epsilon, WAPE is undefined.

Weighted metrics should reflect the decision cost. If weights represent business importance, document their source and whether they are known at prediction time. Do not infer weights from the target after observing the evaluation window.

## Implementation

    from timber.metrics import regression_metrics

    scores = regression_metrics(y_true, y_pred)
    wape = scores["wape_pct"]

## Required disclosures

- weighting or aggregation formula;
- weight source and availability date;
- denominator and zero policy;
- included sample count;
- segment-level checks for underrepresented groups;
- companion MAE/RMSE and residual summaries.

The numeric value is not interpretable without the weighting rule.
