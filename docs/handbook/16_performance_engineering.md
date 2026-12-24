# Performance engineering

## Scope and decision context

This chapter specifies how timber handles performance engineering in a chronological regression workflow. The purpose is to make assumptions visible and testable. A design decision is not accepted merely because it makes the benchmark score look better.

## Core invariants

- The timestamp semantics and prediction horizon are documented.
- Every feature has an availability rule and a point-in-time interpretation.
- Training, validation, and holdout boundaries are serialized.
- Preprocessing state is fitted on training rows only.
- Model selection is confined to development folds.
- Final holdout evaluation is performed after selection is frozen.
- Missing measurements are reported as missing, never as zero.

## Operational procedure

1. Define the intended use and the cost of prediction errors.
2. Validate schema, null policy, duplicate keys, and chronological ordering.
3. Record source lineage, license, extraction timestamp, and dataset fingerprint.
4. Choose a validation design that matches the forecast horizon and deployment cadence.
5. Run both estimators against the same fold indices and scoring implementation.
6. Preserve fold-level predictions, metrics, timings, and environment metadata.
7. Review residual behavior before interpreting a scalar score.
8. Record limitations and unresolved assumptions in the report.

## Failure cases

A missing timestamp, duplicate observation key, target leakage path, non-finite metric input, or insufficient training history must fail explicitly. Automatic repair is allowed only when the repair is deterministic, documented, and captured in the run manifest.

## Verification checklist

- [ ] Unit tests cover boundary conditions.
- [ ] CI executes the relevant checks.
- [ ] Reports include source revision and configuration digest.
- [ ] Both models use identical validation boundaries.
- [ ] Holdout data is not used for tuning.
- [ ] Conclusions are limited to the observed dataset and protocol.

## Interpretation

The chapter provides a process contract, not a guarantee of generalization. A passing test proves only that the tested condition held for the tested inputs and software revision. Reassess the design when data frequency, entity structure, target construction, or deployment horizon changes.
