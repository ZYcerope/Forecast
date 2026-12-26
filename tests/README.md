# Forecast Update test suite

The test suite verifies the Python API, future-horizon forecasting, native model artifact integrity, rolling-origin backtesting, CLI workflows, data boundaries, chunked ingestion, metric edge cases, temporal fold properties, experiment profile digests, optional integrations, and repository structure.

Python tests are grouped by domain. Property-based tests exercise many fold geometries rather than relying only on one fixed fixture. Language-specific conformance suites live beside their implementation under native/.
