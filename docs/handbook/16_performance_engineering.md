# Performance engineering

## Scope

Performance claims are evidence-backed comparisons, not a race to print the smallest elapsed time. A benchmark must separate import, data preparation, fitting, inference, serialisation, and report rendering where those costs matter.

## Core invariants

- The feature matrix, target, fold boundaries, and metric implementation are identical across model candidates.
- Model thread count, CPU model, memory, operating system, interpreter, and dependency versions are recorded.
- Fit and prediction durations are reported separately.
- Warm-up and repeated-run policy is declared for controlled speed studies.
- Medians and dispersion are more informative than a single fastest run.
- A performance improvement must not introduce data leakage or weaken evaluation.
- Native kernels require parity tests before a speed comparison is meaningful.

## Measurement protocol

1. Record machine model, logical CPU count, available RAM, OS image, Python version, and library versions.
2. Fix thread counts and random seeds.
3. Warm up the runtime and estimator before measured repetitions.
4. Measure fit and predict as separate operations.
5. Repeat at least five complete runs for release-grade comparisons.
6. Report median and interquartile range; preserve individual run results.
7. Measure peak memory where possible and identify the measurement tool.
8. Compare the same source commit, dataset fingerprint, and model settings.
9. Record whether the result includes data loading, feature preparation, and chart output.
10. Never claim a universal speedup from one unpinned machine.

## Amdahl-aware optimisation

Optimise the measured bottleneck. Vectorise preprocessing only when it preserves the same point-in-time semantics. Avoid nested CPU parallelism between Optuna trials and estimator threads; Timber's tuner runs trials sequentially while assigning a bounded estimator thread count. Cache only immutable, fingerprinted intermediate results. Do not cache training labels or fold results across changed source inputs.

## Failure modes

- A smaller score from a different split is not a performance improvement.
- An asynchronous timer that stops before worker completion is invalid.
- Reusing a model instance across folds without refitting is invalid.
- Reusing holdout predictions during tuning is leakage.
- CPU timing measured while another workload is active must be labelled noisy.
- Benchmark reports must not present synthetic timing as a production service SLO.

## Verification checklist

- [ ] Unit tests pin timing field presence and shape.
- [ ] CI covers Python plus reference native kernels.
- [ ] Optional profiling tools are not imported by the core path.
- [ ] Reports include timing units and repetition counts.
- [ ] The benchmark protocol is versioned alongside the source.
