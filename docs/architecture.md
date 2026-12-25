# Architecture and quality pipeline

Forecast Quality Engine separates data contracts, temporal evaluation, model fitting, diagnostics, and evidence records. The native kernels provide independent reference implementations for selected metric and split semantics.

![Forecast Quality Engine quality pipeline](assets/quality-pipeline.svg)

## Processing path

```mermaid
flowchart LR
    A[Input data] --> B[Schema and availability checks]
    B --> C[Feature construction]
    C --> D[Chronological folds]
    D --> E[LightGBM / XGBoost]
    E --> F[Metrics and baselines]
    F --> G[Diagnostics and reports]
    G --> H[Artifact manifest]
    H --> I[Review and reproducibility]
```

## Trust boundaries

- **Input boundary:** data is validated before model fitting; feature availability must be known at the forecast origin.
- **Evaluation boundary:** model candidates share folds and selection metrics; the final holdout remains sealed until selection is complete.
- **API boundary:** inference and governance routes require bearer credentials; deployments must provide TLS, network policy, rate limiting, and secret rotation outside the application.
- **Evidence boundary:** generated reports record configuration and environment; an artifact hash is not a signature or proof of external data provenance.
- **Native boundary:** C++, Rust, and Julia implementations are conformance references, not a promise that every platform has identical floating-point execution.

## Quality gates

The CI workflow checks Python compatibility, import/compile validity, folder documentation, lint rules, coverage, Rust formatting and lints, native unit tests, C++ sanitizers, Julia conformance, and the optional integration stack. A green workflow is evidence about the tested commit and runner matrix only.
