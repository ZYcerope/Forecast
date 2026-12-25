# API deployment security

The built-in APIs are local application components, not a complete internet-facing security perimeter.

## Before exposing an API

- Generate a unique random bearer secret with at least 32 URL-safe characters per environment and per service.
- Inject secrets through a deployment secret manager or protected environment variable.
- Never commit a real secret, put it in an image layer, include it in a notebook, or print it in logs.
- Put internet-facing deployments behind HTTPS at a trusted reverse proxy or API gateway.
- Bind the application to a private interface and apply network restrictions.
- Apply gateway-level rate limits, request timeouts, body-size limits, abuse monitoring, and access logging.
- Rotate a credential after suspected exposure and revoke the previous value.
- Keep databases, model files, audit records and backups outside public web roots.
- Review privacy, authorisation, tenant boundaries, backups and observability before using real data.

## Runtime variables

Inference:

    FORECAST_UPDATE_API_TOKEN=<unique-secret>

Governance reporting:

    FORECAST_UPDATE_FOUNDATION_API_TOKEN=<different-unique-secret>

During the 0.2.x migration window, previous environment names remain accepted. Remove them after all deployment environments have migrated.

## Limits

A bearer token is not user identity, role-based access control, delegated authority, or tenant isolation. Security headers are defence-in-depth, not a substitute for HTTPS. The inference endpoint is an explicit mean-baseline demonstration and does not load a trained production model. The governance API is read-only reporting and is not a financial institution, payment system, or legal fiduciary service.

See the threat model and supply-chain policy for current dependency risk and operational boundaries.
