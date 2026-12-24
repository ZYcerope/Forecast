# Results policy

## Evidence classes

| Evidence class | What it establishes | What it does not establish |
|---|---|---|
| Unit/contract tests | Deterministic behaviour for stated inputs | Production reliability across all environments |
| Synthetic benchmark | Pipeline, split, metric, and reporting mechanics | Real-world forecasting performance |
| External dataset validation | Performance on the documented sample | Performance on unrelated populations or future regimes |
| Repeated hardware benchmark | Timing distribution on the recorded host | Universal speed or memory improvements |
| Cross-language parity | Agreement on shared reference fixtures | That native code is faster or should replace Python |

## Model-selection policy

Select the champion using a predeclared development metric. By default, the selection rule is the minimum mean MAE across expanding-window development folds. RMSE and MAPE can be selected explicitly. If MAPE is undefined because all target values are at or below epsilon, the metric is null; do not convert that result to zero.

The locked holdout is not available to the tuning objective or champion selection. Timber evaluates the final holdout once, after the development champion is frozen. If the holdout ordering differs from the development ranking, disclose the disagreement. Do not change the selection rule after observing final results.

## Required report fields

| Group | Required evidence |
|---|---|
| Data | Data origin, licence, extraction time, row count, schema revision, SHA-256 |
| Features | Ordered feature names, availability assumptions, target exclusion |
| Validation | All fold boundaries, test width, embargo size, training history |
| Model | Parameters, random state, model package version |
| Metrics | MAE, RMSE, MAPE, MAPE denominator count, pooled OOF |
| Timing | Per-fold fit/predict time, repetitions, median, IQR |
| Runtime | Python, OS, processor, thread count, package versions |
| Final | Champion rule, holdout range, one final metric evaluation |

## Claims and publication

Do not describe a synthetic benchmark as a production result. Do not claim speedups without a measured baseline, pinned hardware, repeated measurements, and the same workload. Do not publish an average score without fold dispersion and the MAPE denominator count. Any external dataset must have a documented licence and a reproducible extraction process.
