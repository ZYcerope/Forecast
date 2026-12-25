# Project identity and migration policy

**Canonical project name:** Forecast Quality Engine  
**Distribution name:** forecast-quality-engine  
**Canonical Python import:** forecast_quality_engine  
**Migration series:** 0.2.x

## Why this name

The name describes the project's actual scope: time-aware forecasting workflows, temporal validation, model comparison, quality diagnostics, and reproducible evidence. It avoids an invented product spelling and does not imply that the software is a hosted forecasting service.

A descriptive name is not a trademark clearance. Before public commercial use, separately review repository, package-index, domain, and trademark availability in the relevant jurisdictions.

## Compatibility boundaries

The 0.2.x line keeps historical interfaces available:

| Surface | Canonical identity | Compatibility retained |
|---|---|---|
| Python distribution | forecast-quality-engine | Existing modules still ship under timber |
| Python imports | forecast_quality_engine | timber remains supported |
| CLI | forecast-quality-engine and forecast-quality-engine-foundation | timber and timber-foundation remain |
| Inference token | FORECAST_QUALITY_ENGINE_API_TOKEN | TIMBER_API_TOKEN is temporarily accepted |
| Governance token | FORECAST_QUALITY_ENGINE_FOUNDATION_API_TOKEN | TIMBER_FOUNDATION_API_TOKEN is temporarily accepted |
| C++ | forecast_quality_engine_kernel build target | timber_kernel CMake alias and timber C++ namespace |
| Rust | forecast-quality-engine-kernel crate | Package name changes with the new identity |
| Julia | Existing audit module | TimberAudit remains unchanged in this migration branch |

The Python compatibility namespace resolves to the same source tree. Do not mix objects imported from both namespaces in the same process. Use one namespace consistently per application.

## GitHub repository slug

The repository currently remains at ZYcerope/timber. The connected GitHub operations available to this maintenance workflow do not expose the repository-rename setting, so no redirect or slug rename is claimed. The repository settings must be updated separately by the owner. After an owner-initiated rename, review external package metadata and clone URLs even when GitHub redirects are available.

## Release discipline

This branch does not publish a package, create a release tag, modify the root README.md, or change the code version. The new identity becomes a released contract only after review, clean CI, and an intentional release decision.
