# Documentation map

Forecast Update documentation is organised around design, operation, verification and release.

## Start here

- [Architecture](architecture.md): system boundaries and quality workflow.
- [Identity and migration](identity-and-migration.md): names, compatibility and repository rename status.
- [Benchmark protocol](BENCHMARK_PROTOCOL.md): split geometry, metric semantics, holdout discipline and evidence.
- [Dependency policy](DEPENDENCIES.md): stable runtime and optional feature groups.
- [Native reference contract](NATIVE.md): Rust, C++ and Julia scope.
- [Security engineering](security/README.md): threat model, control mapping and deployment boundaries.

## Operational resources

- [Guides](guides/README.md)
- [CI and release procedure](guides/ci_and_release.md)
- [Handbooks](handbook/README.md)
- [Research references](REFERENCES.md)
- [Schemas](schemas/README.md)
- [Visual asset policy](ASSET_POLICY.md)

## Evidence principle

Diagrams explain architecture, not correctness. Executable tests, benchmark inputs, resolved environment records, run manifests and CI output are the evidence. Synthetic data validates software behaviour; it is not evidence of real-world predictive performance.
