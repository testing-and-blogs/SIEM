# Security Design

## Network Exposure

Only Nginx should be externally reachable. Internal services stay on private Docker networks.

Do not expose these directly:

- PostgreSQL
- Loki
- Prometheus
- Wazuh API
- Wazuh Indexer
- Grafana internal ports
- Keycloak database
- collector reload endpoints

## Access Modes

- `public_https`: public DNS and TLS, with strong authentication and optional IP restrictions.
- `vpn_allowlist`: DNS and TLS restricted to VPN or approved IP ranges.
- `private_lan`: private network access only.

## Secrets

Secrets must be generated per deployment and stored outside Git. `.env.example` documents required values but must never contain real credentials.

Rotate these before production use:

- Keycloak admin password
- database passwords
- Grafana admin password
- OAuth client secrets
- backup encryption password
- Wazuh admin password

## Authentication

Keycloak provides SSO for Portal, Grafana, and Wazuh. Local admin accounts should be break-glass only and documented in the operations runbook.

## Authorization

- Grafana authorization is folder and team based.
- Wazuh authorization is Wazuh RBAC based.
- Management API authorization is enforced through Keycloak roles and application/environment role bindings.

## Audit Logging

The Management API must audit:

- application changes
- environment changes
- user and group assignments
- role changes
- retention changes
- backup configuration changes
- provisioning actions
- failed administrative operations

## Sensitive Log Handling

Application teams must avoid logging:

- passwords
- tokens
- API keys
- cookies
- authorization headers
- private keys
- unmasked PII
- Aadhaar, PAN, or equivalent sensitive identifiers unless legally approved and masked

## Hardening Checklist

- Disable public signup.
- Enforce HTTPS in exposed modes.
- Use least-privilege service accounts.
- Restrict inbound ports.
- Enable backups before production traffic.
- Keep host OS and Docker patched.
- Configure log retention to avoid uncontrolled disk growth.
- Review Wazuh alerts and audit logs regularly.

