# Native conformance contract

Python defines the canonical metric and temporal-fold semantics. Rust, C++20, and Julia provide independently implemented reference routines.

## Fold boundaries

All adapters must preserve:
- one-based fold numbering;
- zero-based, end-exclusive boundary metadata;
- non-overlapping chronological test blocks;
- an exact embargo gap between train_end and test_start;
- a training prefix that never includes the embargo or test observations.

Julia additionally returns one-based inclusive index ranges because that is the language's native indexing convention.

## Metric definitions

- MAE: mean absolute residual over every aligned finite row.
- RMSE: square root of the mean squared residual over every aligned finite row.
- MAPE: mean absolute percentage error over rows where abs(actual) > epsilon.
- WAPE: aggregate absolute error divided by aggregate absolute actual magnitude; undefined when the denominator is at or below epsilon.
- sMAPE: symmetric percentage error with rows where abs(actual) + abs(prediction) <= epsilon excluded.
- MASE: Python-side only in this release because its scale requires a caller-supplied training-only seasonal reference series.

All percentage values are returned as percentage points. Undefined denominators must remain optional/nullable; never coerce them to zero.

## Required fixture cases

Each native kernel suite covers:
1. a regular non-zero vector;
2. one zero actual with a non-zero prediction;
3. an all-zero actual/prediction vector;
4. mismatched vector lengths;
5. empty vectors;
6. non-finite actual or prediction;
7. negative, NaN, and infinite epsilon;
8. an undersized temporal training prefix;
9. fold boundary and embargo parity.

A passing conformance suite proves the listed fixtures match. It does not prove bit-for-bit identity for all floating-point environments or arbitrary input sizes.
