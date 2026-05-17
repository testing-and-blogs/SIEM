# Low-Level Design

## Control Plane

The Management API will be implemented with FastAPI. It owns platform metadata, onboarding workflows, generated collector configuration, Grafana provisioning state, runtime settings, and audit events.

The Management UI will be implemented with Next.js/React and will call the Management API only. It must not call Grafana, Keycloak, Wazuh, Loki, or Prometheus directly from the browser.

## Core Entities

| Entity | Purpose |
| --- | --- |
| Application | Business application such as HRMS, ATS, RPA, or future apps |
| Environment | Runtime context such as local, dev, staging, or production |
| Principal | Keycloak user or group |
| RoleBinding | Assignment of a principal to an application/environment role |
| LogSource | File, container, syslog, or API source collected into Loki |
| MetricTarget | Prometheus scrape target or file discovery target |
| DashboardTemplate | Grafana dashboard template for an app/environment |
| ProvisioningTask | Idempotent task for Grafana, Alloy, Prometheus, or Wazuh setup |
| RuntimeSetting | Mutable settings such as retention and access mode |
| AuditEvent | Immutable record of administrative actions |

## Management API Surface

Planned resource groups:

- `/api/applications`
- `/api/environments`
- `/api/role-bindings`
- `/api/log-sources`
- `/api/metric-targets`
- `/api/runtime-settings`
- `/api/provisioning/tasks`
- `/api/audit-events`
- `/api/health`

All write operations must create audit events and must be idempotent where provisioning is involved.

## Provisioning Workflow

When an application or environment is created:

1. Store metadata in the Management DB.
2. Create or update Keycloak groups and role mappings.
3. Create or update Grafana teams.
4. Create or update Grafana folders and permissions.
5. Generate baseline dashboards from templates.
6. Generate Loki label conventions and Alloy scrape rules.
7. Generate Prometheus file discovery targets.
8. Reload affected services through controlled reload endpoints or restart-safe scripts.
9. Record provisioning status and audit events.

## Config Reload Strategy

Generated configuration must be written to dedicated generated areas and validated before being activated. The worker should apply configuration atomically where possible:

- write new config to a temporary file
- validate syntax
- move into active generated config path
- reload or restart the affected service
- mark the provisioning task successful or failed

## Runtime Settings

Retention, access mode, enabled collectors, and backup schedule are runtime settings. Changes must be stored in the database, audited, and applied by a provisioning worker.

## Failure Handling

Provisioning tasks must be retryable. Partial failure should not corrupt existing working service configuration. Each task records status, error message, retry count, and last attempt time.

