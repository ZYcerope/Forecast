# Forecast Update: identity and migration

**Canonical product name:** Forecast Update  
**Python distribution:** forecast-update  
**Canonical Python import:** forecast_update  
**Project version:** 0.2.2.2  
**Version date:** 25 December 2026

## Naming decision

Forecast Update describes the project's intended purpose in plain English: repeatable forecasting workflows and model-quality evaluation. The name is descriptive, not a trademark-clearance result. Search engine and repository checks do not replace a jurisdiction-specific trademark review or a distribution-index availability check.

## Compatibility matrix

| Surface | New contract | 0.2.x compatibility |
|---|---|---|
| Python distribution | forecast-update | No compatibility guarantee for package-index names from earlier experiments |
| Python import | forecast_update | forecast_quality_engine and timber remain |
| CLI | forecast-update and forecast-update-foundation | forecast-quality-engine, forecast-quality-engine-foundation, timber and timber-foundation remain |
| Inference token | FORECAST_UPDATE_API_TOKEN | FORECAST_QUALITY_ENGINE_API_TOKEN and TIMBER_API_TOKEN remain temporarily accepted |
| Governance token | FORECAST_UPDATE_FOUNDATION_API_TOKEN | FORECAST_QUALITY_ENGINE_FOUNDATION_API_TOKEN and TIMBER_FOUNDATION_API_TOKEN remain temporarily accepted |
| C++ | forecast_update_kernel build target | forecast_quality_engine_kernel and timber_kernel aliases remain |
| Rust | forecast-update-kernel crate | Existing timber-kernel identity is not required by Python imports |
| Julia | ForecastUpdateAudit package wrapper | TimberAudit remains as a compatibility module |

Use only one Python import namespace inside any single application. Loading identical source modules through different package names can create distinct class identities and confusing type checks.

## GitHub repository slug

The requested repository name is Forecast. The repository is currently still ZYcerope/timber because the connected GitHub maintenance interface cannot edit repository settings. After the owner renames it in GitHub Settings → General → Repository name, review clone URLs, badges, package metadata, PyPI Trusted Publisher settings, and any external references.

GitHub documents that repository pages, issues, stars, and Git operations are redirected after a rename, but recommends updating existing local clone remotes. See the official [repository rename documentation](https://docs.github.com/en/repositories/creating-and-managing-repositories/renaming-a-repository).

## Release contract

The Python distribution uses four numeric components for this project archive. Native crates keep SemVer three-component versions and share the 0.2.2 compatibility line. The Git tag is v0.2.2.2. A matching tag, a successful release workflow, a package-index upload and a GitHub Release are separate pieces of evidence; none should be inferred from a version string in source.
