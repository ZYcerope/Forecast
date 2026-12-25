# Documentation map

Forecast Quality Engine documentation is organised around implementation, evidence, and safe operation.

## Start here

- [Project identity and migration](identity-and-migration.md): canonical naming, compatibility policy, and upgrade path.
- [Architecture and quality pipeline](architecture.md): system boundaries and the end-to-end validation flow.
- [Security engineering](security/README.md): threat model, control mapping, supply-chain policy, and deployment requirements.
- [Benchmark protocol](BENCHMARK_PROTOCOL.md): split geometry, metric definitions, holdout discipline, and reproducibility.
- [Dependency policy](DEPENDENCIES.md): supported runtime and optional feature groups.

## Technical references

- [Operational guides](guides/README.md)
- [Engineering handbooks](handbook/README.md)
- [Research references](REFERENCES.md)
- [Metric semantics](research/metric_semantics.md)
- [JSON schemas](schemas/README.md)
- [Visual assets](assets/README.md)

## Evidence principle

A diagram explains structure, not correctness. Executable tests, benchmark inputs, artifact manifests, and CI output remain the source of verification. Synthetic data is suitable for deterministic software checks and is not evidence of real-world forecasting performance.
