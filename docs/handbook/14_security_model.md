# Security model

Timber applies controls to data ingestion, local governance records, model execution, artifact integrity, the read-only API, native reference kernels, dependencies, and CI. Security properties are enforced in code and tested; documentation alone is not a control.

## Security invariants

- Untrusted CSV files are bounded by file size, row count, and column count.
- Input headers are unique and schema validation is strict.
- Proposal and audit API routes require a high-entropy bearer token; missing configuration fails closed.
- API responses containing governance data are not cacheable and include browser security headers.
- On-disk SQLite databases are regular files with owner-only POSIX permissions.
- SQLite trusted schema execution is disabled and secure deletion is enabled where supported.
- Audit-chain verification processes bounded batches rather than loading the entire journal.
- Native numerical routines reject invalid inputs and arithmetic overflow.
- CI scans Python dependencies, Python source, Rust advisories, and repository secrets.
- GitHub Actions use immutable commit SHA references and read-only repository permissions.

## Deployment procedure

1. Classify input data and identify confidential fields.
2. Validate file type, size, encoding, row count, column count, schema, and chronology.
3. Use a least-privilege filesystem account for datasets, databases, and model artifacts.
4. Provide API tokens only through a deployment secret manager.
5. Put remotely reachable APIs behind TLS, network allow-lists, rate limits, and request-size controls.
6. Preserve dependency resolution and source revision for each run.
7. Run dependency, secret, static-analysis, unit, and native sanitizer checks before merging.
8. Review residual risks and deployment controls before exposing a service.

## Verification

- [ ] API tests cover missing, incorrect, and valid bearer credentials.
- [ ] Database tests verify file mode and symlink rejection.
- [ ] CSV tests cover file, row, column, and schema limits.
- [ ] Rust and C++ tests cover arithmetic overflow.
- [ ] C++ CI runs AddressSanitizer and UndefinedBehaviorSanitizer.
- [ ] pip-audit, Bandit, cargo-audit, and Gitleaks run in CI.
- [ ] Actions are pinned by full commit SHA and token permissions are read-only.

A passing test only proves the tested condition for the tested revision. It is not a penetration test, certification, or guarantee that the software cannot be compromised.
