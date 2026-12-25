# GitHub Actions workflows

| Workflow | Trigger | Responsibility |
|---|---|---|
| quality.yml | push, pull request, manual | Python matrix, property and unit tests, Rust, C++ sanitizers, Julia, optional integrations and distributions |
| security.yml | push, pull request, weekly schedule, manual | Secret scanning, Python dependency audit, Bandit and RustSec |
| release.yml | version tag push | Re-run release gates, build and validate distributions, publish to PyPI with OIDC, then create a GitHub Release |

The release workflow uses separate verification and publishing jobs. The publish job receives write and OIDC permissions only after the verification job succeeds.

Before the first package release, configure the PyPI Trusted Publisher and a protected GitHub environment named pypi. Do not add a long-lived PyPI API token to repository secrets.
