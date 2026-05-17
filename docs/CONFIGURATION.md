# Configuration

## Configuration Layers

The platform uses three configuration layers:

1. Deployment environment variables.
2. Runtime settings stored in the Management database.
3. Generated service configuration for Grafana, Alloy, Prometheus, and Wazuh.

## Environment Template

`.env.example` documents required values without real secrets. Real `.env` files are ignored by Git.

## Access Modes

| Mode | Purpose |
| --- | --- |
| `public_https` | Public subdomain access with TLS and SSO |
| `vpn_allowlist` | TLS access restricted to VPN or approved IPs |
| `private_lan` | Private network access only |

## Database Modes

Management and Keycloak databases support:

- `local`: Docker PostgreSQL service.
- `external`: external PostgreSQL/RDS-compatible connection string.

Both modes must use the same migration process.

## Retention Settings

Retention values must be configurable:

- Loki log retention.
- Prometheus metrics retention.
- Wazuh index retention.
- Backup archive retention.

Runtime retention updates must be audited and applied through provisioning tasks.

## Secrets

Secrets must be generated per deployment and never committed:

- database passwords
- OAuth client secrets
- admin passwords
- backup encryption password
- TLS private keys

## Compose Profiles

Planned profiles:

- `core`
- `observability`
- `siem`
- `backup`

