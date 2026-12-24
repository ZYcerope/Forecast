# Benchmark evidence and reproducibility

## Scope

This chapter defines the minimum evidence needed for a credible Timber benchmark. The objective is not to maximise the number of outputs. It is to make the experimental claim inspectable: another person should be able to identify the input data, rebuild the validation plan, understand the metric, and compare model cost.

## Evidence layers

| Layer | Required evidence | Failure condition |
|---|---|---|
| Input | Data source, date semantics, schema, fingerprint | Unknown provenance or duplicate observations |
| Feature | Predictor list and availability timestamp | Feature unavailable at prediction origin |
| Validation | Fold positions, gap, test horizon, minimum history | Random split or overlapping test windows |
| Model | Library version, estimator parameters, random seed | Candidate-specific data slices |
| Metric | Formula, epsilon, eligible rows | Hidden or inconsistent denominator policy |
| Runtime | Fit/predict timing, thread count, host | Uncontrolled single-best timing |
| Holdout | Frozen model choice and one-time score | Holdout used for tuning |
| Artifact | Report, manifest, source revision | Result cannot be associated with a run |

## Dataset fingerprint

The built-in report uses a SHA-256 digest over a stable row/column hash representation. This fingerprint helps identify a dataframe instance within the supported pandas environment. It is not a cryptographic signature, does not prove data ownership, and is not guaranteed to be identical across arbitrary pandas implementations or schema transformations. For a regulated or externally shared benchmark, also preserve the original source file and its byte-level SHA-256 digest.

## Validation evidence

The default plan contains eight expanding windows with 90 test rows and a 14-row embargo. The final 180-row holdout is separated by a 14-row gap. Store zero-based, end-exclusive fold boundaries. If the target frequency, entity grain, or forecast horizon changes, revise the fold design and provide a boundary test.

## Metric evidence

MAE and RMSE use all finite rows. MAPE excludes near-zero actuals. WAPE uses aggregate absolute target mass. sMAPE excludes rows where both absolute target and prediction are below epsilon. MASE requires a seasonal-naive scale estimated from training history. The report stores eligible-row counts or denominator details where the formula requires them.

## Timing evidence

Fit and predict durations are separate. They are not comparable across hosts without hardware disclosure. For a performance study, repeat runs after a warm-up, report the median and interquartile range, and include peak memory. Do not tune model parameters on the final holdout to improve an observed score.

## Promotion

A benchmark can be promoted to a durable project result only when:
1. required fields are present;
2. the data and validation contracts pass;
3. model candidates share the same fold plan;
4. the holdout access policy is respected;
5. metric values are finite or explicitly undefined;
6. timing is accompanied by environment context;
7. a manifest and source revision are preserved;
8. the limitations state whether the data is synthetic or empirical.

Passing software tests proves only that the tested contract held for the tested inputs. It is not a blanket claim of generalisation.
