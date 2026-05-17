# Data Model

## Core Entities

| Entity | Purpose |
| --- | --- |
| Application | A business application managed by the platform |
| Environment | A scoped runtime environment under an application |
| Principal | A Keycloak user or group reference |
| RoleBinding | Assignment of a principal to a platform or app/environment role |
| LogSource | File, container, syslog, or future source sent to Loki |
| MetricTarget | Prometheus scrape target or service discovery entry |
| RuntimeSetting | Mutable platform setting such as retention or access mode |
| ProvisioningTask | Idempotent task applied to Grafana, Keycloak, Alloy, Prometheus, or Wazuh |
| AuditEvent | Immutable record of administrative activity |
| BackupRecord | Metadata for backup and restore executions |

## Entity Fields

### Application

- `id`
- `slug`
- `name`
- `owner`
- `status`
- `created_at`
- `updated_at`

### Environment

- `id`
- `application_id`
- `name`
- `status`
- `retention_override`
- `created_at`
- `updated_at`

### RoleBinding

- `id`
- `principal_type`
- `principal_ref`
- `role`
- `application_id`
- `environment_id`
- `created_at`
- `created_by`

### LogSource

- `id`
- `application_id`
- `environment_id`
- `source_type`
- `path_or_selector`
- `labels`
- `enabled`

### MetricTarget

- `id`
- `application_id`
- `environment_id`
- `job_name`
- `target`
- `labels`
- `enabled`

### ProvisioningTask

- `id`
- `task_type`
- `target_system`
- `status`
- `payload`
- `attempt_count`
- `last_error`
- `created_at`
- `updated_at`

### AuditEvent

- `id`
- `actor`
- `action`
- `resource_type`
- `resource_id`
- `before`
- `after`
- `created_at`

## Data Rules

- Application slugs must be unique.
- Environment names must be unique inside an application.
- Role bindings must be deny-by-default.
- Audit events must not be modified after creation.
- Runtime setting changes must create provisioning tasks when service config changes are required.

