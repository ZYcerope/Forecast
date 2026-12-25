# Forecast Update architecture

Forecast Update separates data contracts, feature construction, temporal evaluation, model fitting, diagnostics, and evidence records. Python is the authoritative training runtime. Native code implements selected reference routines only.

![Forecast Update architecture and quality workflow](assets/forecast-update-pipeline.svg)

## Runtime boundaries

- **Data boundary:** CSV files are size- and row-bounded. DataFrames are checked for required columns, unique chronological timestamps, and finite numeric targets.
- **Feature boundary:** target and timestamp columns are not direct predictors. Source-feature availability at the forecast origin remains a data-owner responsibility.
- **Evaluation boundary:** candidate models share features, chronological folds, scoring rules, and the same selection objective. The final holdout is not involved in selection or interval calibration.
- **Uncertainty boundary:** symmetric intervals are calibrated from development-only out-of-fold residuals and assessed once on the sealed holdout; no distribution-free guarantee is claimed under temporal dependence.
- **Diagnostics boundary:** residual summaries and PSI drift scores are descriptive evidence. PSI does not establish causality or a universal alert state.
- **Model boundary:** LightGBM and XGBoost are lazy-loaded when evaluation is requested. Optional lakehouse, tuning, visualization and explanation integrations are not imported at package import time.
- **API boundary:** protected routes require high-entropy bearer credentials. The inference endpoint is an explicitly labelled demonstration and does not load a production model.
- **Native boundary:** Rust, C++ and Julia provide reference calculations for selected metrics and split geometry. They do not duplicate the model training pipeline.
- **Evidence boundary:** manifests and dataset fingerprints help identify artifacts. They are not digital signatures, proof of data ownership, or a guarantee of reproducibility across different hardware.

## Quality gates

The quality workflow checks Python compatibility and tests, Rust formatting and lint rules, C++ sanitizers, Julia conformance, and the optional integration stack. The security workflow checks secrets, Python dependencies, source patterns and Rust advisories. A green workflow applies to the exact commit and runner matrix that completed.

## Performance policy

Performance work is accepted only when it preserves the evaluation contract. Benchmark reports should separate import, model fit, prediction, and end-to-end time; record compute and thread limits; and compare repeated runs on disclosed hardware. Fast execution is not useful if it leaks future observations or hides invalid numeric values.
