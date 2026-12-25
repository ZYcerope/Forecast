# Forecast Update native components

Python is the primary runtime for training, data processing, reporting, APIs, and distribution packaging. Native components implement narrow, independently tested reference calculations.

| Component | Purpose | Toolchain |
|---|---|---|
| Rust | Parallel metric calculations and chronological fold boundaries | Rust 1.101.0 |
| C++ | Installable reference kernel for metric and split geometry; metrics accept non-owning spans | C++23 |
| Julia | Independent metric and temporal-boundary checks | Julia 1.13.5 |

## Native boundaries

The Python implementation remains authoritative for forecasting and model fitting. Native kernels implement only numerical and split-boundary contracts. Cross-language parity tests cover invalid inputs, denominator semantics, chronological order, embargo boundaries, and overflow handling.

The C++ API uses `std::span<const double>` so callers can provide contiguous buffers without copying the underlying observations. Rust uses borrowed slices and checked arithmetic. Julia provides an independent correctness implementation.

## Reproducible builds

Rust 1.101 release builds use Cargo's `trim-paths = "object"` setting to avoid embedding absolute source paths in object artifacts. C++ uses C++23 plus sanitizer-enabled CTest. Julia uses a separately tested package manifest.

A native implementation is not promoted because one local run is faster. Promotion requires boundary coverage, numerical parity, sanitizer or memory validation where relevant, a disclosed benchmark protocol, and a Python fallback.
