# Metric policy

## Scope and decision context

Timber supports complementary views of regression error. MAE and RMSE measure target-unit error; MAPE, WAPE, and sMAPE measure relative error under explicit denominator rules; MASE measures error relative to a training-only seasonal-naive scale. Metrics are reported together so model selection does not hide a known failure mode.

## Formula table

| Metric | Formula | Denominator / eligibility |
|---|---|---|
| MAE | mean(abs(prediction - actual)) | All aligned finite rows |
| RMSE | sqrt(mean((prediction - actual)^2)) | All aligned finite rows |
| MAPE | 100 × mean(abs(error / actual)) | Include only abs(actual) > epsilon |
| WAPE | 100 × sum(abs(error)) / sum(abs(actual)) | Undefined if total absolute actual ≤ epsilon |
| sMAPE | 100 × mean(2 × abs(error) / (abs(actual) + abs(prediction))) | Exclude rows where combined denominator ≤ epsilon |
| MASE | MAE / seasonal-naive training scale | Scale computed only from training history |

## Core invariants

- Actual and prediction arrays are one-dimensional, non-empty, aligned, and finite.
- Epsilon is finite and non-negative.
- Percentage metrics return percentage points, not fractions.
- MAPE and sMAPE expose eligible-row counts.
- WAPE exposes its absolute-target denominator.
- Undefined denominators remain null/None/missing; they are never silently converted to zero.
- MASE receives an explicit training-only reference series and a positive seasonal period.
- Training, validation, and holdout boundaries are serialized.
- Preprocessing state is fitted on training rows only.
- Model selection is confined to development folds.
- Final holdout evaluation is performed after selection is frozen.

## Operational procedure

1. Define the intended use, prediction horizon, and cost of errors.
2. Validate schema, null policy, duplicate keys, feature availability, and chronological ordering.
3. Record source lineage, licence, extraction timestamp, and dataset fingerprint.
4. Choose a validation design that matches the forecast horizon and deployment cadence.
5. Run both estimators against the same fold indexes and scoring implementation.
6. Preserve fold-level predictions, metrics, timings, and environment metadata.
7. Review residual behaviour before interpreting a scalar score.
8. Record limitations and unresolved assumptions in the report.

## Interpretation rules

MAPE is unstable around zero and can be asymmetric. WAPE weights large target values more heavily. sMAPE has multiple conventions in common libraries; the factor of two and zero policy must match before comparing outputs. MASE is meaningful only when the reference seasonal period matches the data cadence and the scale is computed from training data only.

The Rust, C++, and Julia reference kernels cover MAE, RMSE, MAPE, WAPE, and sMAPE. MASE remains Python-side because it requires an explicit training-only reference vector.

## Failure cases

A missing timestamp, duplicate observation key, target leakage path, non-finite metric input, invalid epsilon, or insufficient training history must fail explicitly. Automatic repair is allowed only when deterministic, documented, and captured in the run manifest.

## Verification checklist

- [ ] Unit tests cover boundary and denominator cases.
- [ ] CI executes Python and native conformance checks.
- [ ] Reports include source revision and configuration digest.
- [ ] Both models use identical validation boundaries.
- [ ] Holdout data is not used for tuning.
- [ ] Conclusions are limited to the observed dataset and protocol.
