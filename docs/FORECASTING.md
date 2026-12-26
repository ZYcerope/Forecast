# Future forecasting protocol

## Forecasting contract

The forecasting unit is one regular time series with one numeric target. Historical records must have unique, chronological timestamps. The inferred or explicitly supplied frequency must reproduce every historical timestamp exactly. Irregular observations must be resampled or handled by a dedicated irregular-time workflow before fitting.

The model uses calendar encodings, target lags, and shifted rolling statistics. Lag values are drawn strictly from observations before the target timestamp. A rolling window at timestamp t contains values only from timestamps before t.

## Known-future exogenous inputs

A predictor is valid only when it is available at the forecast origin. Every configured exogenous feature must be supplied for every future timestamp, with the exact same feature names and timestamp sequence. The system rejects missing, extra, non-numeric, non-finite, or misaligned future inputs.

This is an availability contract, not a claim that every numeric historical field is a valid predictor. A field measured after the forecast origin must not be used as if it were known future information.

## Recursive forecasting

The 0.3.2 forecasting model trains a one-step estimator from historical lag and rolling features. During a multi-step forecast, each prediction is appended to the recent target history and becomes an input for subsequent steps.

This keeps one fitted estimator for the requested horizon. It also means forecast errors can accumulate. The horizon error profile from rolling-origin backtesting should guide the maximum operational horizon. A future direct multi-horizon strategy may provide a different error trade-off, but it is not part of this version.

## Calibration and uncertainty

The default model fit holds back a final calibration window. A calibration estimator is trained on the earlier prefix and recursively predicts the withheld window. The absolute errors are used to compute a finite-sample empirical radius. The final estimator is then refit on all supplied historical rows.

The reported interval is symmetric around the point forecast. It is empirical calibration, not a formal guarantee. Temporal dependence, structural breaks, non-stationarity, and distribution shift can make historical errors unrepresentative of future errors. Calibration size, interval level, and the resulting radius must remain visible in the model metadata.

Set \`calibration_size=0\` to omit intervals. Do not describe absent bounds as zero-width intervals.

## Rolling-origin backtesting

Backtests recreate a forecasting origin multiple times. Each fold trains only on the prefix available at its origin, excludes the configured gap, predicts the entire requested gap-plus-horizon sequence, and scores only the evaluation horizon. The report includes last-value and seasonal-naive baselines.

A meaningful benchmark keeps these rules identical across model candidates:

- same prediction horizon and forecast origins;
- same historical feature availability rules;
- same embargo policy;
- same metric implementation;
- same data extraction and transformation;
- baseline comparison alongside the learned model.

A single chronological holdout is useful for final model evaluation, but it does not replace repeated rolling-origin testing when deployment forecasts are produced repeatedly.

## Artifacts

A model artifact contains a native LightGBM or XGBoost file and a JSON manifest. The manifest fixes the feature schema, frequency, recent target history, calibration metadata, estimator parameters, package version, and model-file digest.

The artifact loader verifies the expected native model filename and its SHA-256 digest before loading. Python pickle is not used. Digests provide integrity checking only when the manifest itself is trusted. Store artifacts in controlled storage and restrict who can replace both manifest and model file.

## Production deployment checklist

1. Verify the data source, license, timestamp semantics, and target definition.
2. Identify the feature availability time for every predictor.
3. Backtest the exact operational horizon and compare with both baselines.
4. Review error by horizon step and by meaningful business segment.
5. Calibrate uncertainty on data separate from model fitting.
6. Save the native model artifact and preserve its checksum manifest.
7. Deploy behind HTTPS, authentication, request limits, rate limits, monitoring, and a rollback path.
8. Monitor forecast errors, feature distributions, data quality, and structural changes.
9. Re-run backtests after material data or pipeline changes.
10. Do not claim a model is production-ready solely because CI tests pass.
