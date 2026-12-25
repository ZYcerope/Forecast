# Security policy

Forecast Quality Engine is maintained as a research and local workflow reference. Security fixes are applied to the current development branch. Older snapshots may not receive fixes; use the latest reviewed commit and rerun the security workflow before deployment.

## Supported versions

The current 0.2.x development line is the supported maintenance target. No service-level agreement is implied.

## Reporting a vulnerability

Do not publish credentials, personal data, exploit payloads, or an unpatched vulnerability in a public issue. Use GitHub's private vulnerability reporting feature when it is enabled for this repository. Otherwise contact the repository maintainer through GitHub and request a private reporting channel.

Include the affected commit, component, impact, prerequisites, and a minimal reproduction. Avoid uploading real applicant records or production secrets.

## Response expectations

The maintainer will assess severity and affected versions, prepare a fix, add regression tests, and publish an advisory or release note when disclosure is safe. Response times depend on severity and maintainer availability.

## Scope boundaries

This repository is a research and local workflow reference. Testing against third-party systems, accounts, infrastructure, or networks is outside scope unless the owner explicitly authorises it. Do not attempt denial-of-service, data exfiltration, or destructive testing against public deployments.

See the API deployment security guide in docs/security/API_DEPLOYMENT.md for runtime controls and limitations.
