# Software supply-chain policy

## Python dependencies

- Core and optional dependencies use bounded stable compatibility ranges.
- CI builds an audit manifest from every group in pyproject.toml.
- The dependency graph excludes Matplotlib and SHAP; Plotly handles interactive charts and tree feature importance comes from estimator metadata.
- pip-audit checks every declared third-party dependency.
- One exact exception, CVE-2026-92786 in the latest available LightGBM 4.7.0, is temporarily ignored because the upstream advisory lists no patched release. The application does not load untrusted serialized models and avoids the affected native contribution-prediction path. This exception is documented in README.md and docs/DEPENDENCIES.md and must be removed once a patched release is available.
- Dependabot checks Python dependencies weekly.
- Compatibility ranges are not a lockfile; preserve exact dependency versions and wheel hashes for release and benchmark evidence.

## Rust dependencies

- Keep Cargo dependencies focused and avoid unreviewed Git dependencies.
- CI generates and audits Cargo.lock with cargo-audit.
- Review transitive changes before updating the lock or publishing the crate.

## GitHub Actions

- Third-party actions are pinned to full commit SHAs.
- Workflow tokens default to read-only contents permissions.
- Package publishing is isolated from artifact building and verification.
- The PyPI publishing job receives contents:write and id-token:write only after the release verification job succeeds.
- Do not execute untrusted pull request code in a privileged release job.
- Dependabot proposes action SHA updates for review.

## Secrets and attestations

- Gitleaks scans repository history and pull requests.
- PyPI Trusted Publishing uses GitHub OIDC short-lived credentials rather than a long-lived API token.
- Publication provenance does not prove application correctness.
- Environment files, SQLite databases, caches, and generated model/report artifacts are excluded from Git.
- Rotate credentials after exposure; deleting a commit does not revoke a leaked token.

## Release gate

A release candidate must pass unit and property tests, native conformance, optional integration checks, secret scanning, dependency audit (with only the documented temporary advisory exception), wheel/sdist validation, and clean installation checks. Preserve the exact source commit, tag, dependency resolution and artifact checksums.
