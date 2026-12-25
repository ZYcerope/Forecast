# Forecast Update native components

Python is the primary runtime for training, data processing, reporting, APIs, and distribution packaging. Native components implement narrow, independently tested reference calculations.

| Component | Purpose | Toolchain |
|---|---|---|
| Rust | Parallel metric calculations and chronological fold boundaries | Rust 1.101.0 |
| C++ | Installable reference kernel for metric and split geometry | C++23 |
| Julia | Independent metric and temporal-boundary checks | Julia 1.13.5 |

Native components do not duplicate the Python estimators. A native routine is accepted only when boundary conditions and numerical semantics match the Python contract.
