# Test Strategy

## Test Levels

| Level | Coverage |
| --- | --- |
| Unit | API services, validators, provisioning planners, authorization helpers |
| Integration | PostgreSQL, Keycloak, Grafana API, config generation |
| Docker smoke | Compose startup, health checks, network routing |
| RBAC | App/environment access isolation and role behavior |
| Provisioning | Idempotent creation of teams, folders, configs, targets, dashboards |
| SIEM | Wazuh SSO, RBAC mapping, agent visibility, alert visibility |
| Backup/restore | DB dumps, volume archives, restore validation |
| Acceptance | End-to-end app onboarding and access verification |

## Required Scenarios

- Super Admin can manage all resources.
- App Admin can manage only assigned application/environment.
- Developer can view assigned logs and metrics only.
- Viewer has read-only assigned access.
- Unassigned users cannot view app dashboards or logs.
- Application creation provisions Grafana and collector assets.
- Retention updates create audit events and apply config changes.
- Backup and restore works in local DB mode.
- External DB mode can run migrations and DB dump workflow.

## Release Gate

A release candidate cannot pass unless:

- all critical tests pass
- restore validation is completed
- access isolation is verified
- secrets are absent from Git
- production readiness checklist is complete

