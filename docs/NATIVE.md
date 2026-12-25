# Native components

Python is the primary training, data, reporting, packaging, CLI and API runtime. Rust and C++ implement narrow reference routines for temporal fold boundaries and regression metrics. Julia independently checks metric arithmetic and split geometry. They are not alternative model-training stacks.

## Conformance scope

The current native reference contract covers:
- zero-based, end-exclusive fold boundary metadata;
- chronological non-overlapping test windows;
- exact embargo length;
- MAE and RMSE over finite aligned vectors;
- MAPE eligible-row count under epsilon;
- WAPE aggregate absolute-target denominator;
- sMAPE eligible-row and zero-denominator semantics.

MASE remains Python-side because its scale must come from the training prefix. Native routines must not infer scale from validation or holdout rows.

## Toolchains

- Rust 1.101.0 stable with rustfmt and Clippy.
- C++23 with CMake and sanitizer-enabled CI.
- Julia 1.13.5 for independent conformance checks.

## Promotion policy

A native implementation is not promoted because one local run is faster. Promotion requires boundary coverage, metric parity, checked numeric overflow, sanitizer or memory validation where relevant, a disclosed benchmark protocol, and a Python fallback. The Python contract remains authoritative.
