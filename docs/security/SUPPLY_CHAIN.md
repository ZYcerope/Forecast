# Software supply-chain policy

## Python dependencies

- Core and optional dependencies use bounded compatibility ranges.
- CI checks that the installed environment resolves consistently and audits third-party dependencies.
- The repository's local editable source package is skipped by pip-audit because it is not yet published to an index. The full declared requirements are audited separately.
- Dependabot checks Python dependencies weekly.
- Before a controlled release or benchmark, preserve exact resolved dependency versions and hashes. Compatibility ranges are not a lockfile.

## Rust dependencies

- Keep the crate manifest focused and avoid unreviewed Git dependencies.
- CI generates a Cargo.lock and checks RustSec advisories with cargo-audit.
- Review transitive dependency changes before updating the lockfile or publishing the crate.
- Cargo package publication is separate from the Python distribution release workflow.

## GitHub Actions

- Third-party actions are pinned to full commit SHAs, not moving major tags.
- Workflow tokens default to read-only repository contents.
- The package publishing job is separate from the build and verification job.
- The PyPI publishing job receives only contents:write and id-token:write after the verification job succeeds.
- Do not execute untrusted pull-request code in a privileged release workflow.
- Dependabot proposes action SHA updates for review.

## Secrets and attestations

- Gitleaks scans repository history and pull requests.
- PyPI Trusted Publishing uses GitHub OIDC and short-lived credentials instead of a long-lived repository API token.
- The PyPA publishing action can generate distribution attestations; do not describe them as proof that application behaviour is correct.
- Environment files, SQLite databases, and generated model/report artifacts are ignored by Git.
- Rotate a credential after accidental exposure; deleting a leaked commit is not a substitute for rotation.

## Release gate

A release candidate must pass unit and property tests, native tests, dependency audit, secret scan, wheel/sdist build, metadata validation, and clean installation checks. Preserve the exact source commit, tag, resolved dependency versions and artifact checksums with release records.
