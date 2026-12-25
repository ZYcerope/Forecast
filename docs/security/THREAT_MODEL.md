# Forecast Update threat model and security controls

## Scope

Forecast Update is a research and local forecasting workflow, not a hosted financial service. Security controls apply to data ingestion, model execution, artifact integrity, SQLite records, read-only APIs, native reference kernels, dependencies, and CI. OWASP ASVS 5.0.0 is used as a checklist, not a certification claim.

## Assets

- Governance records, applicants, proposal rationales, decisions, and audit payloads.
- Local SQLite database and journal files.
- Input datasets, experiment profiles, model artifacts, and benchmark reports.
- API bearer tokens, CI credentials, package metadata, and release artifacts.
- Build and dependency information used to reproduce a run.

## Trust boundaries

1. Local filesystem to CSV loader.
2. JSON profiles to experiment registry.
3. HTTP client to authenticated governance reporting API.
4. Process to SQLite database and audit journal.
5. Python runtime to native code and third-party packages.
6. Pull requests and repository content to GitHub Actions runners.
7. Tag-triggered build workflow to the isolated publishing job.

## Threats and controls

| Threat | Control | Verification |
|---|---|---|
| Oversized CSV and memory exhaustion | File-byte, row and column limits; no archive decompression | Loader boundary tests |
| Duplicate or malformed fields | Header uniqueness and strict schema validation | Loader tests |
| Public disclosure of governance records | Bearer token required; fail-closed when unconfigured | API authentication tests |
| Token guessing and comparison leakage | High-entropy token format and constant-time comparison | API tests and secret-manager policy |
| Browser caching, framing or MIME sniffing | No-store, CSP, X-Frame-Options, nosniff and no-referrer | Response-header tests |
| SQLite disclosure | Regular non-symlink database file; owner-only POSIX mode | Filesystem tests |
| Audit-chain memory exhaustion | Streaming verification in bounded batches | Audit regression tests |
| Numeric overflow | Checked Rust/C++ arithmetic and finite Python metric results | Native and Python boundary tests |
| Vulnerable dependencies | pip-audit and cargo-audit in CI; Dependabot | Security workflow |
| Committed secrets | Gitleaks scan | Security workflow and release gate |
| Workflow supply-chain compromise | Full action SHA pins; read-only build token; separated OIDC publishing job | Workflow review |
| Unreviewed package release | Version/tag contract, artifact validation, protected pypi environment | Release workflow |

## API deployment requirements

- Provide a unique high-entropy URL-safe bearer token from a deployment secret manager.
- Never put tokens in source code, CLI arguments, screenshots, issue comments, or logs.
- Serve through TLS and bind to a private interface or trusted reverse proxy.
- Apply rate limits, request-size limits, access logging, and network restrictions at the gateway.
- Keep database and backup files private; encrypt storage where the host threat model requires it.
- Rotate credentials after suspected exposure.
- Read-only access is still sensitive: proposal and audit records are confidential.

The application fails closed when no API token is configured. The public health route contains no business data.

## Residual risks

The repository does not provide hosted key management, TLS termination, multi-tenant authorization, an identity provider, WAF/rate limiting, backup encryption, or an external penetration test. Those controls belong to the deployment architecture. A hash chain is not a digital signature and does not prove control of the host or database.

Run dependency and secret scans on pushes, pull requests, and weekly. Reassess this model when routes, persistence, file ingestion, model loading, or permission boundaries change.
