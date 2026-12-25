# Forecast Update Rust reference kernels

The forecast-update-kernel crate provides parallel reference calculations for temporal fold boundaries and finite-vector regression metrics. It uses Rayon for parallel arithmetic and thiserror for explicit error types.

## Contract

- Fold metadata uses zero-based, end-exclusive boundaries.
- Test windows remain chronological and non-overlapping.
- Embargo rows are excluded from training and test partitions.
- MAE and RMSE require finite, aligned, non-empty vectors.
- MAPE reports eligible row count and excludes near-zero targets.
- WAPE is undefined when the aggregate absolute-target denominator is within epsilon.
- sMAPE reports eligible row count and excludes rows where both absolute terms are within epsilon.
- Checked split arithmetic rejects overflow instead of wrapping.
- Metric arithmetic rejects non-finite intermediate and final values.

MASE remains in Python because the scale must be calculated from training-only history. This crate is a numerical reference, not an alternative model trainer.

## Toolchain and checks

The repository pins Rust 1.101.0 in rust-toolchain.toml.

    cargo fmt --all --manifest-path native/rust/Cargo.toml -- --check
    cargo clippy --all-targets --all-features --manifest-path native/rust/Cargo.toml -- -D warnings
    cargo test --all-targets --all-features --manifest-path native/rust/Cargo.toml
    cargo package --manifest-path native/rust/Cargo.toml --allow-dirty --no-verify

The last command validates the crate package locally. Crate publication to crates.io is separate and is not performed by the Python release workflow.
