# Native components

Python is the primary training, data, reporting, and API implementation. Rust and C++ implement narrow reference routines for temporal fold boundaries and regression metrics. Julia independently checks metric arithmetic and split geometry. These are not alternative model-training stacks.

## Conformance scope

The native reference contract covers:
- zero-based, end-exclusive fold boundary metadata;
- chronological and non-overlapping test windows;
- exact embargo length;
- MAE and RMSE over all finite rows;
- MAPE inclusion when abs(actual) > epsilon;
- WAPE aggregate absolute-target denominator;
- sMAPE symmetric denominator and zero-row exclusion.

MASE remains Python-side because it requires a caller-provided training-only seasonal reference array. Native APIs must not infer a scale using validation or holdout data.

## Promotion criteria

A native kernel is not promoted because it is faster in one local run. Promotion requires contract parity, boundary tests, profiling on pinned hardware, sanitizer or memory checks where appropriate, a Python fallback, and a named maintainer. Python remains the authoritative implementation.

## Toolchain

- Rust: stable channel in CI.
- C++: C++20, built with CMake.
- Julia: 1.13.5 conformance environment.
