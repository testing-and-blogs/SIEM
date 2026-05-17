# Centralized Monitoring and SIEM Platform

This repository started as a documentation-first foundation for a production-ready centralized monitoring and SIEM platform. It now includes initial implementation for Docker platform bootstrap, identity bootstrap, and Management API core scaffolding.

The target platform provides centralized application logs, infrastructure metrics, security monitoring, dynamic application onboarding, SSO, role-based access, backup and restore, and operational runbooks.

## Architecture Snapshot

- Nginx provides the external gateway and access-mode enforcement.
- Keycloak provides SSO, users, groups, and role mapping.
- A FastAPI management backend scaffold now exists for onboarding, provisioning workflows, runtime settings, and audit logs.
- A future Next.js/React UI will provide the admin portal.
- Grafana, Loki, Prometheus, Alloy, Node Exporter, and cAdvisor provide logs, metrics, dashboards, and collector workflows.
- Wazuh provides SIEM, endpoint monitoring, alerts, and security investigation workflows.
- PostgreSQL supports local Docker and external managed database modes for Management and Keycloak data.

## Repository Guide

- `docs/` contains the full architecture, deployment, security, operations, and roadmap documentation.
- `compose/` contains Docker Compose files and profiles.
- `nginx/` contains reverse proxy templates and access-mode configs.
- `keycloak/` contains realm, client, role, and group mapping assets.
- `management-api/` contains the FastAPI backend scaffold.
- `management-ui/` will contain the Next.js/React frontend.
- `grafana/`, `loki/`, `prometheus/`, `alloy/`, and `wazuh/` contain service configuration baselines.
- `scripts/` contains deployment, validation, and healthcheck automation (backup/restore scripting planned).
- `logs/` and `backups/` are local runtime areas and are ignored by Git except placeholders.

## Current Stage

Current stage is active implementation:

- Sprint 1 (Docker foundation): completed baseline.
- Sprint 2 (identity and SSO foundation): completed baseline.
- Sprint 3 (management API core): completed baseline.
- Sprint 4 (application and RBAC APIs): in progress.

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
powershell -ExecutionPolicy Bypass -File .\scripts\validate.ps1
powershell -ExecutionPolicy Bypass -File .\scripts\up.ps1 -Profiles core
powershell -ExecutionPolicy Bypass -File .\scripts\up.ps1 -Profiles core,observability
powershell -ExecutionPolicy Bypass -File .\scripts\healthcheck.ps1
```

## Sprint 2 Identity Foundation (Now Added)

- Importable Keycloak realm baseline at `keycloak/realm/siem-platform-realm.json`
- Core platform roles, baseline group hierarchy, and OIDC clients for Management UI/API, Grafana, and Wazuh
- Compose wiring to auto-import realm on Keycloak startup

## Sprint 3 Management API Core (In Progress)

- FastAPI scaffold with `/api/health`, `/api/ready`, and `/api/me`
- JWT auth middleware using Keycloak JWKS
- SQLAlchemy core models and Alembic migration baseline
- Conda-based Sprint 3 acceptance script: `scripts/sprint3_acceptance.ps1`

## Sprint 4 Application/RBAC APIs (In Progress)

- CRUD APIs added for applications, environments, and role-bindings
- Audit events are recorded for all writes on these resources
- Conda-based Sprint 4 smoke script: `scripts/sprint4_smoke.py`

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
