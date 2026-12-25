# Continuous integration and release procedure

This guide describes the release path for Forecast Update 0.2.2.2 and later versions.

## 1. Prepare a release candidate

- Update the version in pyproject.toml and src/forecast_update/__init__.py.
- Align CITATION.cff, native version metadata and the dated CHANGELOG.md entry.
- Keep the Rust and Julia SemVer versions on the matching three-component compatibility line.
- Run scripts/check_version.py.
- Review the complete file diff and all dependency advisory changes.

## 2. Verify the candidate

Run Python, native, security, optional integration, and distribution checks from the root README. All required GitHub Actions checks should pass on the exact release commit. The only permitted dependency-audit exception is the exact LightGBM CVE recorded in README.md and docs/DEPENDENCIES.md; it must be removed once an upstream fix is published.

## 3. Configure PyPI Trusted Publishing

Create the PyPI project and configure a Trusted Publisher using GitHub Actions:
- Owner: ZYcerope
- Repository: Forecast
- Workflow: release.yml
- Environment: pypi

Create the matching GitHub environment named pypi and add protection rules. The publisher receives a short-lived OIDC token. Do not store a long-lived PyPI API token in repository secrets.

See the official [PyPI Trusted Publisher guide](https://docs.pypi.org/trusted-publishers/using-a-publisher/) and [GitHub OIDC configuration guide](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-pypi).

## 4. Publish from a reviewed tag

After the release commit is reviewed and all required checks are green, create and push the version tag, for example v0.2.2.2. The release workflow verifies the tag/version contract, runs checks, builds a wheel and source distribution, validates metadata, publishes to PyPI through Trusted Publishing, and creates the GitHub Release.

A tag alone does not prove that the package upload or GitHub Release succeeded. Confirm the workflow run, package index, checksums, attestations, and release page after completion.

## 5. Rollback and corrections

PyPI releases are immutable. Do not overwrite an uploaded file. Correct a bad release by preparing a new patch version, documenting the issue, and publishing a new distribution. If a release is unsafe, use the package index's yank mechanism where appropriate and communicate the supported version clearly.
