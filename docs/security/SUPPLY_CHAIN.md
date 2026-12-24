# Software supply-chain policy

## Python dependencies

- Core and optional dependencies use bounded major-version ranges.
- CI audits the installed environment and declared requirements with pip-audit.
- Dependabot checks Python dependencies weekly.
- Before publishing, generate a platform-specific lock or constraints file and retain hashes. Broad version ranges are not a reproducible lock.

## Rust dependencies

- Keep the crate manifest narrow and avoid unreviewed Git dependencies.
- CI generates a lockfile and checks advisories with cargo-audit.
- Review transitive dependency changes before updating a lockfile.

## GitHub Actions

- Actions are pinned to full commit SHAs.
- Workflow tokens default to read-only repository contents.
- Do not execute untrusted pull-request code in privileged workflows.
- Keep secrets out of logs, build arguments, cache keys, and artifacts.

## Secrets

- Gitleaks scans repository history and pull requests.
- Environment files, SQLite databases, and generated model/report artifacts are ignored by Git.
- Rotate a credential after accidental exposure; deleting a leaked commit is not a substitute for rotation.

## Release gate

A release candidate must pass unit tests, native tests, dependency audit, secret scan, wheel build, and a clean installation check. Preserve the source commit and resolved dependency versions with release artifacts.
