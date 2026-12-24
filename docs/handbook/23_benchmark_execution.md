# Handbook 23 — Benchmark execution and evidence

## Purpose

This handbook defines how Timber executes a model comparison and which artefacts are required for a run to be independently reviewed. It extends the temporal-splitting and metric policies without replacing them.

## Execution stages

1. Validate the input frame and the experiment configuration.
2. Construct a single feature matrix and retain its ordered column list.
3. Create expanding-window folds with a fixed embargo.
4. Evaluate the declared candidates on the same development folds.
5. Repeat development CV only when timing distributions are required.
6. Aggregate the selection metric and freeze the champion.
7. Fit the champion on the full development prefix.
8. Evaluate the final holdout once.
9. Persist the JSON result and any artifact hashes.

The holdout must not participate in tuning, pruning, feature selection, candidate ranking, or repeated timing.

## Selection and aggregation

The default rule minimises mean fold MAE. Fold-level values remain in the report; pooled out-of-fold metrics are separate. A pooled metric weights each observed validation row equally, whereas a mean fold score weights each fold equally. These are not interchangeable when fold sizes differ.

For repeated CV, each repetition uses the same split geometry and a deterministic estimator seed derived from the run seed. The benchmark report stores repetition-level details and median/IQR timing summaries. The champion score is calculated over the repeated development results only.

## Required artefacts

| Artefact | Purpose |
|---|---|
| Run JSON | Parameters, scores, timing, fold boundaries, holdout result |
| Dataset fingerprint | Identify the exact input data |
| Git revision | Identify source behaviour |
| Dependency metadata | Identify estimator and runtime versions |
| Feature manifest | Identify ordered predictors and availability |
| Model artefact manifest | Detect accidental file changes |

## Failure handling

An invalid timestamp, duplicate row key, non-finite target, invalid parameter, insufficient history, or malformed fold configuration must stop the run before fitting. Non-finite predictions and metric overflow fail the run. A partial JSON report must not overwrite a prior complete report.

If a candidate fails after other candidates have completed, mark the run failed and retain diagnostic logs. Do not select a champion from an incomplete candidate set unless an explicitly documented policy says how failed candidates are handled.

## Performance measurement

Use the same CPU, memory limit, operating system, dependency resolution, thread count, sample size, and fold geometry for candidate comparisons. Report per-fold fit and prediction durations. Use at least five repetitions for a performance study and publish median plus interquartile range. Synthetic runtime is a software benchmark, not proof of business impact.

## Release evidence

A code change that modifies training, metrics, data contracts, validation, or native reference kernels must include:
- relevant unit and contract tests;
- cross-language parity tests where the contract is shared;
- a report schema update when output fields change;
- changelog evidence marked Unreleased until the release is actually tagged;
- a green CI run before merge.
