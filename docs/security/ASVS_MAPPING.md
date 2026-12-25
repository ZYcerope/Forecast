# OWASP ASVS 5.0 mapping

Forecast Update uses OWASP ASVS 5.0.0 as a review framework. This is a scoped checklist, not a claim of ASVS conformance or certification.

| Area | Current control | Verification / remaining gap |
|---|---|---|
| Input validation | CSV byte/row/column limits; typed API path and query constraints | Unit tests cover positive and negative boundaries |
| Authentication | Bearer token for proposal, programme and audit routes; fail-closed when unset | Rotation and identity provider remain deployment responsibilities |
| Authorization | Read-only reporting endpoints only | Multi-user roles and tenant isolation are not implemented |
| Session management | Stateless bearer token | Token lifecycle and revocation belong to deployment secrets |
| Cryptography | SHA-256 for integrity; constant-time token comparison | Hashes are not signatures; TLS/key management are external |
| Error handling | Sanitized API validation errors; generic unauthenticated responses | Review new exception paths for disclosure |
| Data protection | Private SQLite file mode and no-store API responses | Backups, snapshots and host encryption require deployment controls |
| Audit | Append-only hash-linked journal; streamed verification | Audit chain does not prove control of the host or database |
| File handling | Strict regular-file CSV ingestion and safe artifact path checks | OS sandboxing remains external |
| Dependency security | pip-audit and cargo-audit; Dependabot | Preserve release-specific dependency resolutions |
| Build pipeline | Full SHA action pins; read-only build token; OIDC publishing after verification | Branch protection and required checks must be enabled in repository settings |
| Native safety | Rust overflow checks; C++ ASan/UBSan lane | Fuzzing and platform sanitizer coverage remain future work |

A documented requirement is not an implementation claim unless code or CI enforces it.

Reference: https://owasp.org/www-project-application-security-verification-standard/
