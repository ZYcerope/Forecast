# Forecast Update Rust reference kernels

The forecast-update-kernel crate provides parallel reference calculations for temporal fold boundaries and finite-vector regression metrics. Rayon handles parallel arithmetic and thiserror provides explicit error types.

The contract uses zero-based, end-exclusive fold boundaries, chronological non-overlapping test windows, and explicit embargo rows. Numeric inputs and intermediate values must remain finite. Percentage metrics return missing values when their denominator is undefined. MASE remains in Python because its scale is calculated from training-only history.

CI runs Rust 1.101.0 with formatting, Clippy warnings-as-errors, unit tests, package validation, and RustSec advisory checks.

    cargo fmt --all -- --check --manifest-path native/rust/Cargo.toml
    cargo clippy --all-targets --all-features --manifest-path native/rust/Cargo.toml -- -D warnings
    cargo test --all-targets --all-features --manifest-path native/rust/Cargo.toml
