# Deployment Design

## Target

The first deployment target is a single hardened Docker host. This may be an EC2 instance or equivalent Linux server with Docker Engine and Docker Compose installed.

## Service Profiles

Planned Compose profiles:

- `core`: Nginx, Keycloak, Management API, Management UI, databases.
- `observability`: Grafana, Loki, Prometheus, Alloy, Node Exporter, cAdvisor.
- `siem`: Wazuh Manager, Wazuh Indexer, Wazuh Dashboard.
- `backup`: backup scheduler and restore tooling.

## Environment Configuration

Deployment is controlled through environment variables documented in `.env.example`.

Important configuration areas:

- access mode
- base domains
- TLS settings
- local or external database mode
- retention settings
- backup schedule
- OAuth client secrets

## Database Modes

Management and Keycloak databases support:

- local Docker PostgreSQL for self-contained deployment
- external PostgreSQL/RDS-compatible database for stronger durability

The application should use the same migration process in both modes.

## Access Modes

`public_https` should configure domain-based HTTPS routing.

`vpn_allowlist` should configure HTTPS routing plus IP allowlist rules.

`private_lan` should bind services only for private network access.

## Deployment Stages

1. Prepare host, DNS, firewall, Docker, and storage.
2. Generate secrets and complete environment configuration.
3. Start core identity and management services.
4. Start observability services.
5. Start SIEM services.
6. Configure SSO clients and role mappings.
7. Validate backups.
8. Onboard the first real application.

## Operational Notes

All persistent services must use named volumes or configured external storage. Containers should include health checks, restart policies, and resource limits when implemented.

