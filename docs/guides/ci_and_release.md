# Continuous integration and release procedure

This guide describes the intended release path for Forecast Update 0.2.2.2 and later versions.

## 1. Prepare a release candidate

- Update the Python project version in pyproject.toml and src/timber/__init__.py.
- Align CITATION.cff and the dated CHANGELOG.md entry.
- Keep Rust and Julia SemVer versions on the matching three-component compatibility line.
- Run scripts/check_version.py.
- Update the release notes and review the complete file diff.

## 2. Verify the candidate

Run the Python and native checks from the root README. The GitHub Actions workflows should complete successfully on the exact commit. Do not publish with unresolved failures or skipped required tests.

## 3. Configure PyPI Trusted Publishing

Create the PyPI project and configure a Trusted Publisher using GitHub Actions:
- Owner: ZYcerope
- Repository: timber until the GitHub repository is renamed; then Forecast
- Workflow: release.yml
- Environment: pypi

Create the matching GitHub environment named pypi and add protection rules where appropriate. The publisher receives a short-lived token through GitHub OIDC. No long-lived PyPI API token should be stored in the repository.

See the official [PyPI Trusted Publisher guide](https://docs.pypi.org/trusted-publishers/using-a-publisher/) and [GitHub OIDC configuration guide](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-pypi).

## 4. Publish from a reviewed tag

After the release commit is reviewed and all required checks are green, create and push the version tag, for example v0.2.2.2. The release workflow verifies the tag/version match, runs checks, builds a wheel and source distribution, validates the artifacts, publishes to PyPI through the Trusted Publisher, and creates the GitHub Release.

A tag alone does not prove that the package upload or GitHub Release succeeded. Confirm the workflow run, package index, checksums and release page after the workflow completes.

## 5. Rollback and corrections

PyPI releases are effectively immutable. Do not overwrite a published file. Correct a bad release by preparing a new patch version, documenting the issue, and publishing a new distribution. If a release is unsafe, use the package index's yank mechanism where appropriate and communicate the supported version clearly.
