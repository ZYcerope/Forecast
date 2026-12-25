# Rust reference kernels

This crate provides parallel reference calculations for temporal fold boundaries and finite-vector regression metrics. The canonical crate name is forecast-quality-engine-kernel. It uses Rayon for data-parallel arithmetic and thiserror for explicit error types.

The metric contract includes MAE, RMSE, MAPE, WAPE, and sMAPE. MAPE excludes near-zero actual rows; WAPE is undefined when the aggregate absolute-target denominator is within epsilon; sMAPE excludes rows where both absolute terms are within epsilon. Numeric overflow and invalid split arithmetic return explicit errors.

MASE remains in Python because its scale must come from training-only history. The Rust crate is a numerical reference, not an alternative estimator or training runtime.

Run from the repository root:

    cargo fmt --all -- --check --manifest-path native/rust/Cargo.toml
    cargo clippy --all-targets --all-features --manifest-path native/rust/Cargo.toml -- -D warnings
    cargo test --all-targets --all-features --manifest-path native/rust/Cargo.toml
