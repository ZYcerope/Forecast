# Rust reference kernels

This crate contains parallel reference calculations for temporal fold boundaries and finite-vector regression metrics. It uses Rayon for data-parallel arithmetic and thiserror for explicit error types.

The metric contract includes MAE, RMSE, MAPE, WAPE, and sMAPE. MAPE excludes near-zero actual rows; WAPE is undefined when the aggregate absolute-target denominator is within epsilon; sMAPE excludes rows where both absolute terms are within epsilon. MASE remains in Python because its scale must come from training-only history.

Run cargo test --manifest-path native/rust/Cargo.toml from the repository root.
