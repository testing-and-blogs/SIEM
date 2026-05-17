# High-Level Design

## Purpose

The platform centralizes monitoring and security visibility across applications, servers, containers, and developer systems. It supports dynamic application onboarding, role-based access, SSO, logs, metrics, SIEM alerts, backups, and operational management.

## Deployment Topology

The first production target is one hardened Docker host, suitable for EC2 or an equivalent Linux server. All externally reachable traffic enters through Nginx. Internal services communicate only on private Docker networks.

The topology must later support migration to split hosts or Kubernetes without changing the identity, onboarding, or permission model.

## Major Components

| Layer | Component | Responsibility |
| --- | --- | --- |
| Gateway | Nginx | TLS termination, routing, access-mode enforcement |
| Identity | Keycloak | SSO, users, groups, application role mapping |
| Control plane | Management API | Application registry, provisioning, settings, audit |
| Control plane | Management UI | Admin portal for platform operators |
| Logs | Loki | Application and operational log storage |
| Metrics | Prometheus | Metrics storage and scraping |
| Collection | Alloy | Logs and metrics collector configuration |
| Dashboards | Grafana | Logs, metrics, dashboards, alerts |
| SIEM | Wazuh | Endpoint security, alerts, compliance, investigations |
| Durability | PostgreSQL and volumes | Persistent config, identity, and service data |

## Access Modes

- `public_https`: subdomain-based public HTTPS access with strong authentication.
- `vpn_allowlist`: HTTPS access restricted to VPN or approved IP ranges.
- `private_lan`: private network access only, used for internal deployments.

Only Nginx should be exposed externally. Loki, Prometheus, databases, Wazuh API, and collector endpoints remain private.

## Data Durability

The system uses a hybrid durability model:

- Management and Keycloak databases can run as local PostgreSQL containers or external PostgreSQL/RDS-compatible databases.
- Grafana, Loki, Prometheus, and Wazuh use persistent Docker volumes for the first deployment.
- Backups include database dumps, volume archives, Keycloak realm exports, Grafana dashboard exports, generated configs, and Wazuh configuration.

## Trust Boundaries

- Users authenticate through Keycloak.
- The Management API is the control plane for app onboarding and permission workflows.
- Grafana enforces application and environment visibility through folders and teams.
- Wazuh enforces SIEM permissions through Wazuh RBAC integrated with Keycloak SSO.
- Collectors never receive broad administrative credentials.

