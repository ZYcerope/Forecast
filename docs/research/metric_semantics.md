# Metric semantics and denominator policy

This note defines the percentage-error and scale-normalised metrics used by Timber. Percentages are represented in percentage points. Undefined results are reported as null/None/missing rather than converted into zero.

## Notation

For actual value y and prediction p, the absolute residual is e = p - y. The threshold epsilon is finite and non-negative; the default implementation value is 1e-8.

## MAE and RMSE

MAE = mean(abs(p - y))

RMSE = sqrt(mean((p - y)^2))

Both use all aligned, finite evaluation rows. RMSE gives larger residuals disproportionate influence through squaring.

## MAPE

MAPE = 100 × mean(abs((p - y) / y))

Rows are included only when abs(y) > epsilon. The report includes mape_rows. If no row is eligible, MAPE is undefined.

MAPE is scale-relative but becomes unstable near zero and can be asymmetric between over- and under-prediction. It should not be used as the only selection metric.

## WAPE

WAPE = 100 × sum(abs(p - y)) / sum(abs(y))

WAPE weights rows by target magnitude. It is useful for aggregate volume error, but large observations naturally dominate the denominator. If sum(abs(y)) ≤ epsilon, WAPE is undefined.

WAPE is not equivalent to averaging per-row percentage errors.

## sMAPE

sMAPE = 100 × mean(2 × abs(p - y) / (abs(y) + abs(p)))

Rows for which abs(y) + abs(p) ≤ epsilon are excluded. The included-row count is reported. Different libraries sometimes use different sMAPE conventions, including a factor of two or alternate zero policies; compare implementations only after matching the formula.

## MASE

For seasonal period m, the training scale is:

scale = mean(abs(y[t] - y[t-m])) over the training reference only.

MASE = MAE(evaluation) / scale.

A scale at or below epsilon makes MASE undefined. The denominator must be calculated from training history only; calculating it from validation or holdout values leaks information into the metric.

## Cross-language parity

Python is the authoritative public metric API. Rust, C++, and Julia reference kernels test the shared MAE/RMSE/MAPE/WAPE/sMAPE semantics. MASE remains Python-side because the caller must explicitly provide a training-only reference series and seasonal period.

Conformance fixtures use non-zero, zero, near-zero, negative, and all-zero actual values. A passing parity test verifies the tested numerical contract, not every possible floating-point environment.
