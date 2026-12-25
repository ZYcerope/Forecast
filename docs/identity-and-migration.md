# Forecast Update: identity and migration

**Canonical product name:** Forecast Update  
**Python distribution:** forecast-update  
**Canonical Python import:** forecast_update  
**Project version:** 0.2.2.2  
**Version date:** 25 December 2026

## Naming decision

Forecast Update describes the project's purpose: reproducible forecasting workflows and model-quality evaluation. The name is descriptive, not a trademark-clearance result. Search and repository checks do not replace a jurisdiction-specific trademark review or a distribution-index availability check.

## Compatibility matrix

| Surface | Canonical contract | 0.2.x compatibility |
|---|---|---|
| Python distribution | forecast-update | Previous distribution names are not guaranteed |
| Python import | forecast_update | forecast_quality_engine and the legacy import shim |
| CLI | forecast-update and forecast-update-foundation | Earlier CLI aliases remain temporarily |
| Inference token | FORECAST_UPDATE_API_TOKEN | Previous environment variable retained temporarily |
| Governance token | FORECAST_UPDATE_FOUNDATION_API_TOKEN | Previous environment variable retained temporarily |
| C++ | forecast_update namespace and ForecastUpdate::kernel | Previous native header path is deprecated |
| Rust | forecast-update-kernel crate | Crate SemVer follows the 0.2.2 compatibility line |
| Julia | ForecastUpdateAudit | Canonical module and package |

Use the canonical import path consistently inside new applications. Compatibility shims point to the canonical source tree; they do not contain second copies of the implementation.

## GitHub repository slug

The repository is now `ZYcerope/Forecast`, renamed on 25 December 2026. GitHub redirects the former repository URL. Existing local clones should update their origin:

    git remote set-url origin https://github.com/ZYcerope/Forecast.git

See GitHub's [repository rename documentation](https://docs.github.com/en/repositories/creating-and-managing-repositories/renaming-a-repository).

## Release contract

The Python distribution uses four numeric components for this project archive. Rust and Julia keep three-component SemVer versions on the matching compatibility line. The release tag is `v0.2.2.2`. A version string, Git tag, package-index upload, and GitHub Release are separate pieces of evidence and must not be conflated.
