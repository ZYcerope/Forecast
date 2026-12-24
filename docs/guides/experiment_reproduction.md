# Experiment reproduction

## When to use this guide

Use this procedure when the project requires experiment reproduction. First state the prediction horizon, timestamp meaning, entity grain, and the time at which each input becomes observable. Temporal modeling is only valid when these semantics are explicit.

## Procedure

1. Capture the source name, license, extraction timestamp, and checksum.
2. Validate required columns, types, uniqueness, null handling, and time ordering.
3. Define transformations without looking into future rows.
4. Freeze split boundaries before fitting model parameters.
5. Apply identical data slices to LightGBM and XGBoost.
6. Save predictions and per-fold metric records.
7. Inspect errors by time, target magnitude, and relevant groups.
8. Document assumptions and limitations alongside the result.

## Review questions

- Could any feature contain information published after the prediction cutoff?
- Does the method remain valid with missing dates or irregular sampling?
- Are observations from the same entity allowed across train and test?
- Does the metric reflect the actual decision cost?
- Is a naive or seasonal baseline included?

## Acceptance criteria

The guide is complete when the data contract passes, the temporal split manifest is inspectable, tests cover edge cases, and the report distinguishes synthetic validation from external evidence. If a step cannot be measured, label it unmeasured rather than implying success.
