# Development Roadmap

## Phase 1: Documentation and Repository Foundation

- Initialize Git.
- Add ignore rules and environment template.
- Add architecture, deployment, security, RBAC, backup, onboarding, operations, and roadmap docs.
- Keep implementation folders ready for later stages.

## Phase 2: Docker Foundation

- Add Compose files and profiles.
- Add Nginx routing templates.
- Add base service configs for Keycloak, Grafana, Loki, Prometheus, Alloy, and Wazuh.
- Add health checks and validation scripts.

## Phase 3: Management Backend

- Implement FastAPI backend.
- Add database migrations.
- Add application, environment, role binding, runtime setting, provisioning task, and audit models.
- Integrate Keycloak Admin API.
- Integrate Grafana HTTP API.

## Phase 4: Management UI

- Implement Next.js/React admin portal.
- Add screens for applications, environments, users, role bindings, settings, provisioning status, and audit logs.

## Phase 5: Dynamic Provisioning

- Generate Grafana folders, teams, permissions, dashboards, and alerts.
- Generate Alloy and Prometheus config.
- Add validation and safe reload workflows.
- Add runtime retention updates.

## Phase 6: SIEM Integration

- Configure Wazuh SSO with Keycloak.
- Document and implement Wazuh RBAC mappings.
- Add agent onboarding workflows.
- Add SIEM validation checks.

## Phase 7: Backup, Restore, and Production Hardening

- Implement backup and restore scripts.
- Add restore validation.
- Add host hardening checks.
- Add deployment readiness checklist.

