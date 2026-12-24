# Benchmark protocol

**Protocol revision:** 2  
**Reviewed:** 24 December 2026

This protocol defines how Timber compares LightGBM and XGBoost. It is deliberately stricter than a model fit followed by one score: all candidates share the same features, split plan, metric code, environment record, and final holdout policy.

## 1. Experimental unit

The default synthetic fixture contains one chronological daily series. A row is one observation at one date. The target is a finite numeric value named target. The generated source fields include trend, weekly and annual signals, promotion, temperature, and a regime indicator. Calendar features are derived from date.

Synthetic observations test software behaviour. They are not evidence of real-world predictive performance. For external data, record:
- dataset owner and source URL or licence;
- extraction timestamp and time zone;
- entity grain and observation frequency;
- prediction horizon and target construction;
- feature availability timestamp;
- missing-value and duplicate-key policy;
- a dataset fingerprint and transformation revision.

## 2. Feature contract

The trainer combines explicitly numeric source columns with calendar fields. The target and timestamp are never passed to the estimator. Missing, infinite, duplicated, or non-numeric input fields fail explicitly; the trainer does not fit an imputer on the complete dataset.

A source feature must be known at the forecast origin. If temperature is measured after the forecast origin, it is not a valid predictor for that horizon unless a separate forecasted or planned value is supplied. Feature availability is a data contract and cannot be inferred from dtype.

Lag features use shifted target values. Rolling statistics shift the target by one row before computing the window. Warm-up NaNs are not silently filled.

## 3. Default split geometry

| Parameter | Default | Rule |
|---|---:|---|
| Strategy | Expanding window | Training prefix grows monotonically |
| Development folds | 8 | Equal-width, non-overlapping test blocks |
| Test width | 90 rows | Same horizon for both models |
| Embargo | 14 rows | Rows immediately before each test are excluded |
| Minimum training history | 540 rows | Reject undersized split plans |
| Final holdout | 180 rows | Sealed during tuning and model selection |
| Holdout embargo | 14 rows | Gap between development and final holdout |

Fold positions are zero-based and end-exclusive in Python. The Rust, C++, and Julia reference kernels expose equivalent boundary metadata; Julia range indexes are one-based and inclusive.

## 4. Model and baseline candidates

LightGBM and XGBoost receive the same feature columns, train/test indexes, target values, and selection metric. Their fold-level predictions and metrics are stored independently.

Two non-learning baselines are reported:
- last value: repeat the latest training target across the test window;
- seasonal naive: repeat the latest observed seasonal cycle using only the training prefix.

Baselines are diagnostic comparisons and cannot be selected as the booster champion.

## 5. Metric contract

| Metric | Definition | Zero policy |
|---|---|---|
| MAE | mean(abs(y - prediction)) | Always defined for a non-empty finite vector |
| RMSE | sqrt(mean((y - prediction)^2)) | Always defined for a non-empty finite vector |
| MAPE | mean(abs(error / y)) × 100 | Exclude rows where abs(y) ≤ epsilon |
| WAPE | sum(abs(error)) / sum(abs(y)) × 100 | Undefined when denominator ≤ epsilon |
| sMAPE | mean(2 × abs(error) / (abs(y) + abs(prediction))) × 100 | Exclude rows where both terms are within epsilon |
| MASE | MAE / training seasonal-naive scale | Undefined when the training scale ≤ epsilon |

Metric outputs include included-row counts and denominators where interpretation depends on row eligibility. Percentage scores are in percentage points, not fractions. MASE requires a training-only reference vector; validation and holdout targets are not valid scaling references.

## 6. Timing and resource measurement

Fit time and prediction time are measured separately for each fold. The summary reports run count, total, mean, median, p95, minimum, and maximum. A timing report is meaningful only alongside the model parameters, dataset dimensions, thread count, CPU model, memory, operating system, interpreter, and resolved dependency versions.

For controlled performance studies:
1. pin the environment and hardware;
2. separate cold start, import, fit, and inference timings;
3. warm up before timed repetitions;
4. run at least five repeats for each configuration;
5. report median and interquartile range, not only the fastest run;
6. record peak memory if the measurement method is available;
7. do not compare runs measured on different hardware as if they were controlled.

The default trainer records one measurement per fold; a dedicated benchmark campaign should repeat the full evaluation and aggregate those run-level reports.

## 7. Selection and holdout

The champion is selected from LightGBM and XGBoost using the mean development-fold MAE or RMSE selected in the configuration. The final holdout is not read by Optuna and is not used to choose hyperparameters or model family.

After selection is frozen, the champion is refitted on the complete development prefix. The embargo remains excluded. The 180-row holdout is scored once and reported together with last-value and seasonal-naive holdout metrics.

## 8. Reproducibility manifest

Every benchmark report should capture:
- schema version and random seed;
- dataset fingerprint, rows, start/end date, and target column;
- feature names and feature-availability assumptions;
- fold boundaries, embargo, and holdout boundary;
- model family and resolved estimator parameters;
- fold metrics, aggregate metrics, and timing summaries;
- Python, NumPy, pandas, scikit-learn, LightGBM, and XGBoost versions;
- operating system and platform identifier.

The fingerprint identifies the tabular frame used by the run. It is not a signed provenance record. A release-grade evidence package should include an artifact manifest, lockfile, source commit, and external storage of the manifest digest.

## 9. Acceptance checks

A benchmark is incomplete if:
- any model used a different fold plan;
- a feature uses information unavailable at the forecast origin;
- the holdout influenced tuning or model selection;
- the data fingerprint or environment record is missing;
- non-finite values were silently replaced;
- only the best timing run is reported;
- a synthetic score is presented as real-world evidence.

The report is an experiment record, not a guarantee of future performance.
