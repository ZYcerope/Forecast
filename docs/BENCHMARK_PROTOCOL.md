# Benchmark protocol

**Protocol version:** 1.1  
**Reviewed:** 24 December 2026  
**Default data:** deterministic synthetic daily regression series  
**Primary estimators:** LightGBM and XGBoost

## 1. Objective and scope

The benchmark compares two gradient-boosted tree estimators under the same feature matrix, chronological observations, validation boundaries, metric implementation, and declared selection rule. It is a software-mechanics benchmark until it is run on an independently licensed, representative dataset. Synthetic scores are not evidence of commercial performance.

A complete run records the source revision, project and dependency versions, platform, CPU descriptor, logical CPU count, thread count, seed, dataset fingerprint, feature names, model parameters, fold boundaries, timings, pooled out-of-fold metrics, and the final holdout result.

## 2. Dataset contract

The default generator emits 2,184 chronological daily rows. It includes trend, annual and weekly cyclic components, promotion and regime indicators, a synthetic exogenous temperature field, and a noisy non-negative regression target.

The generator is deterministic for a fixed seed. The date and target columns are excluded from the feature matrix. Numeric source predictors are preserved, then calendar attributes and cyclic calendar encodings are appended. Lag and rolling transformations shift the target before calculating historical windows.

Synthetic data is appropriate for repeatability, schema tests, and split-boundary checks. Replace it with a documented, licensed dataset before making claims about forecasting quality. Record source URLs, extraction timestamp, data licence, transformation revision, and a SHA-256 fingerprint for any external input.

## 3. Temporal split policy

All indices in the Python implementation are zero-based and end-exclusive.

| Parameter | Default | Meaning |
|---|---:|---|
| Total rows | 2,184 | Complete synthetic series |
| Final holdout | 180 | Untouched during candidate selection |
| Holdout embargo | 14 | Excluded between development and final holdout |
| Development rows | 1,990 | Rows before the holdout embargo |
| Expanding folds | 8 | Ordered, non-overlapping test windows |
| Test window | 90 rows | Fixed validation horizon per fold |
| Fold embargo | 14 rows | Excluded immediately before each test window |
| Minimum training history | 540 rows | Required history for the first fold |

For the default sample, development ends at row boundary 1,990, the holdout begins at boundary 2,004, and the eight development test windows end at boundary 1,990. Each fold trains on the prefix ending at its own training-end boundary, excludes the gap, then scores the validation window.

The split builder rejects Boolean values masquerading as integers, non-positive windows, impossible gaps, and samples that do not contain enough history. No random shuffling is used. The final holdout is evaluated once, after the champion is selected from development folds.

## 4. Feature and leakage policy

Calendar predictors depend only on the timestamp. Source numeric predictors are retained after contract validation. Target-derived predictors must be shifted at least one observation before any lag or rolling operation. A feature's availability time must be recorded where it is not intrinsically known at forecast origin.

Do not use the current row's target to build its own feature vector, statistics computed using future validation or holdout observations, post-event values that would not exist at the forecast origin, or random train/test splits for this temporal benchmark.

Feature tests assert that target and timestamp are not present in the generated matrix, that useful numeric predictors are retained, and that lag/rolling values use only earlier observations.

## 5. Candidate and baseline comparison

The benchmark includes a simple training-window mean baseline as a reference. LightGBM and XGBoost use the same features, fold positions, selection metric, and thread budget.

| Candidate | Purpose |
|---|---|
| Training-window mean | Sanity baseline; requires no tree fitting |
| LightGBM | Histogram-based gradient-boosted tree candidate |
| XGBoost | Independent gradient-boosted tree candidate |

The default champion rule is the lowest mean development-fold MAE. It is configurable to RMSE or MAPE percentage points. Do not change the selection metric after inspecting the holdout.

## 6. Metrics and denominator policy

| Metric | Definition | Reporting requirement |
|---|---|---|
| MAE | Mean absolute residual | Target units |
| RMSE | Square root of mean squared residual | Target units; outlier-sensitive |
| MAPE | Mean absolute percentage error | Percentage points and denominator row count |
| Pooled OOF | Metrics over concatenated development predictions | Must remain separate from mean fold metrics |

Rows with absolute actual value at or below epsilon are excluded from MAPE. The default epsilon is 1e-8. When every actual value is excluded, MAPE is null/missing, not zero. The mape_rows field makes the denominator visible.

Python, Rust, C++, and Julia reference implementations share these semantics. Cross-language parity tests cover ordinary values, zero targets, non-finite inputs, and invalid epsilon values.

## 7. Repeated timing

The CLI accepts --benchmark-repeats. Each repetition reruns development cross-validation with the same observations and fold geometry but a distinct deterministic estimator seed. The report includes per-repetition fold metrics and fit/prediction durations, plus median and interquartile range summaries.

The repeated development runs do not touch the final holdout. After all development repetitions finish, one champion is selected from the aggregated development score. The champion is then fitted once on the full development prefix and scored once on the holdout.

A typical repeatable run is:

    timber benchmark --seed 20261224 --benchmark-repeats 5 --n-jobs 4 --output artifacts/benchmark.json

The default repetition count is one to keep ordinary development runs bounded. Use five or more repetitions for a timing study. The first repetition may include library/thread-pool initialisation; it remains in the report rather than being silently discarded. Interpret timing with hardware, OS, dependency versions, and concurrent workload recorded.

## 8. Report and provenance

The benchmark JSON includes a unique run identifier and UTC creation timestamp; project and interpreter version; package versions and platform/processor metadata; deterministic dataset hash; exact feature-column names; fold and holdout boundaries; estimator parameters and per-fold metrics; repeated CV timing distributions; the training-window mean baseline; champion rationale; and final holdout metrics/timings.

Write reports atomically. A partial write must not replace a previously complete report. Use the SHA-256 artifact manifest for model or report files that need integrity checking.

## 9. Reproducibility checklist

- [ ] Pin the Git commit and dependency resolution used for each run.
- [ ] Use the same data fingerprint and feature matrix for each model.
- [ ] Keep train/test boundaries identical across candidates.
- [ ] Retain the exact model parameters and estimator seeds.
- [ ] Keep the final holdout unavailable to tuning and model selection.
- [ ] Report MAE, RMSE, MAPE, and the MAPE row count per fold.
- [ ] Include pooled out-of-fold metrics separately.
- [ ] Report median/IQR for repeated fit and prediction timing.
- [ ] Include OS, CPU, threads, and package versions in the artefact.
- [ ] Treat synthetic scores as software validation, not real-world evidence.
