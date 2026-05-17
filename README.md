# Centralized Monitoring and SIEM Platform

This repository is the documentation-first foundation for a production-ready centralized monitoring and SIEM platform. It defines the architecture, operations model, security controls, RBAC approach, deployment model, and development roadmap before service implementation begins.

The target platform provides centralized application logs, infrastructure metrics, security monitoring, dynamic application onboarding, SSO, role-based access, backup and restore, and operational runbooks.

## Architecture Snapshot

- Nginx provides the external gateway and access-mode enforcement.
- Keycloak provides SSO, users, groups, and role mapping.
- A future FastAPI management backend owns application onboarding, provisioning workflows, runtime settings, and audit logs.
- A future Next.js/React UI provides the admin portal.
- Grafana, Loki, Prometheus, Alloy, Node Exporter, and cAdvisor provide logs, metrics, dashboards, and collector workflows.
- Wazuh provides SIEM, endpoint monitoring, alerts, and security investigation workflows.
- PostgreSQL supports local Docker and external managed database modes for Management and Keycloak data.

## Repository Guide

- `docs/` contains the full architecture, deployment, security, operations, and roadmap documentation.
- `compose/` will contain Docker Compose files and profiles.
- `nginx/` will contain reverse proxy templates and access-mode configs.
- `keycloak/` will contain realm, client, role, and group mapping assets.
- `management-api/` will contain the FastAPI backend.
- `management-ui/` will contain the Next.js/React frontend.
- `grafana/`, `loki/`, `prometheus/`, `alloy/`, and `wazuh/` will contain service configuration.
- `scripts/` will contain deployment, validation, backup, restore, and config-generation automation.
- `logs/` and `backups/` are local runtime areas and are ignored by Git except placeholders.

## Current Stage

This stage is documentation and repository foundation only. No application services are implemented yet. Development should start only after the documentation is reviewed and accepted.

## Phase 2 Bootstrap (Now Added)

Initial Docker foundation scaffolding is now present:

- Compose stack with profiles in `compose/docker-compose.yml`.
- Baseline Nginx, Loki, Prometheus, Alloy, and Grafana provisioning configs.
- Helper scripts:
  - `scripts/validate.ps1`
  - `scripts/up.ps1`
  - `scripts/healthcheck.ps1`

Use:

```powershell
pwsh ./scripts/validate.ps1
pwsh ./scripts/up.ps1 -Profiles core
pwsh ./scripts/up.ps1 -Profiles core,observability
pwsh ./scripts/healthcheck.ps1
```

## Sprint 2 Identity Foundation (Now Added)

- Importable Keycloak realm baseline at `keycloak/realm/siem-platform-realm.json`
- Core platform roles, baseline group hierarchy, and OIDC clients for Management UI/API, Grafana, and Wazuh
- Compose wiring to auto-import realm on Keycloak startup

## Documentation Index

- [Project Idea](docs/PROJECT_IDEA.md)
- [Business Requirements Document](docs/BRD.md)
- [Software Requirements Specification](docs/SRS.md)
- [API Specification](docs/API_SPEC.md)
- [Data Model](docs/DATA_MODEL.md)
- [Provisioning Design](docs/PROVISIONING_DESIGN.md)
- [Configuration](docs/CONFIGURATION.md)
- [Test Strategy](docs/TEST_STRATEGY.md)
- [Threat Model](docs/THREAT_MODEL.md)
- [High-Level Design](docs/HLD.md)
- [Low-Level Design](docs/LLD.md)
- [RBAC Model](docs/RBAC_MODEL.md)
- [Security](docs/SECURITY.md)
- [Deployment](docs/DEPLOYMENT.md)
- [Backup and Restore](docs/BACKUP_RESTORE.md)
- [Application Onboarding](docs/APP_ONBOARDING.md)
- [Operations Runbook](docs/OPERATIONS_RUNBOOK.md)
- [Development Roadmap](docs/DEVELOPMENT_ROADMAP.md)
- [Release Plan](docs/RELEASE_PLAN.md)
- [Sprint Plan](docs/SPRINT_PLAN.md)
- [Architecture Decision Records](docs/adr/)
