# Threat model and security controls

## Scope

Timber is a research and local governance workflow, not a hosted financial service. Security controls are applied to data ingestion, model execution, artifact integrity, SQLite records, read-only APIs, native reference kernels, dependencies, and CI. The baseline is OWASP ASVS 5.0.0, used as a checklist rather than a certification claim.

## Assets

- Governance records, applicants, proposal rationales, decisions, and audit payloads.
- Local SQLite database and journal files.
- Input datasets, experiment profiles, model artifacts, and benchmark reports.
- API bearer tokens, CI credentials, and package metadata.
- Build and dependency information used to reproduce a run.

## Trust boundaries

1. Local filesystem to CSV loader.
2. JSON profiles to experiment registry.
3. HTTP client to governance reporting API.
4. Process to SQLite database and audit journal.
5. Python runtime to native code and third-party packages.
6. Pull requests and repository content to GitHub Actions runners.

## Threats and controls

| Threat | Control | Verification |
|---|---|---|
| Oversized CSV and memory exhaustion | File-byte, row, and column limits; no automatic archive decompression | Loader boundary tests |
| Duplicate or malformed fields | Header uniqueness and strict schema validation | Loader tests |
| Public disclosure of governance records | Bearer token required; fail-closed without configured token | API authentication tests |
| Token guessing and comparison leakage | High-entropy token format and constant-time comparison | API tests; secret-manager policy |
| Browser caching, framing, or MIME sniffing | No-store, CSP, X-Frame-Options, nosniff, no-referrer | Response-header tests |
| SQLite disclosure | Regular non-symlink database file; owner-only POSIX mode | Filesystem tests |
| Audit-chain memory exhaustion | Streaming verification in bounded batches | Audit regression tests |
| Native numeric overflow | Checked integer arithmetic and finite-result checks | Rust/C++ tests |
| Vulnerable dependencies | pip-audit and cargo-audit in CI; Dependabot | Security workflow |
| Committed secrets | Gitleaks scan | Security workflow |
| Workflow supply-chain compromise | Full action SHA pins; read-only token permissions | Workflow review |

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

The repository does not provide hosted key management, TLS termination, multi-tenant authorization, an identity provider, WAF/rate limiting, backup encryption, or an external penetration test. Those controls belong to the deployment architecture.

Run dependency and secret scans on pushes, pull requests, and weekly. Reassess the threat model when routes, persistence, file ingestion, model loading, or permission boundaries change.
