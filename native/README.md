# Forecast Update native components

Python remains the primary runtime for model training, data processing, reporting, APIs and packaging. Native components implement narrow reference calculations and independent conformance tests.

| Component | Purpose | Toolchain |
|---|---|---|
| Rust | Parallel reference metrics and chronological fold boundaries | Rust 1.101.0 |
| C++ | Metric and fold reference implementation, installable CMake target | C++23 |
| Julia | Independent metric and temporal-boundary checks | Julia 1.13.5 |

Native components do not duplicate the Python estimators. A native routine is accepted only when its boundary conditions and numerical semantics match the Python contract.
