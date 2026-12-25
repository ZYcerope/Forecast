# API deployment security checklist

The built-in APIs are local application components. They are not a complete internet-facing security perimeter.

## Before exposing an API

- Generate a unique random bearer token of at least 32 URL-safe characters for each environment.
- Inject it through a secret manager or protected runtime environment variable. Never commit it to the repository, image, notebook, or CI log.
- Use HTTPS at a trusted reverse proxy or API gateway. Do not expose a plain HTTP listener to untrusted networks.
- Bind the application to a private interface and restrict inbound traffic with network policy.
- Add gateway-level rate limits, request timeouts, body-size limits, and abuse monitoring. The application does not implement distributed rate limiting.
- Rotate tokens after suspected exposure and remove revoked values from deployment configuration.
- Keep production data, audit databases, backups, and application logs outside public web roots.
- Restrict access to audit exports and ensure logs do not include bearer headers or sensitive feature values.
- Run the security workflow and a deployment-specific review before handling real data.

## Runtime configuration

Inference API:

    FORECAST_QUALITY_ENGINE_API_TOKEN=<secret-from-secret-manager>

Governance reporting API:

    FORECAST_QUALITY_ENGINE_FOUNDATION_API_TOKEN=<different-secret>

During the 0.2.x migration window, the governance API also accepts TIMBER_FOUNDATION_API_TOKEN and the inference API accepts TIMBER_API_TOKEN. Remove old variables after all deployments have migrated.

## Explicit limitations

A bearer token is not user identity, role-based access control, tenant isolation, or delegated authorization. Security headers are defence-in-depth, not a substitute for TLS or a reverse proxy. The demo inference endpoint uses a transparent mean baseline and does not load a trained production model. No penetration-test or compliance certification is implied.
