# Centralized Monitoring and SIEM Platform

This repository started as a documentation-first foundation for a production-ready centralized monitoring and SIEM platform. It now includes initial implementation for Docker platform bootstrap, identity bootstrap, and Management API core scaffolding.

The target platform provides centralized application logs, infrastructure metrics, security monitoring, dynamic application onboarding, SSO, role-based access, backup and restore, and operational runbooks.

## Architecture Snapshot

- Nginx provides the external gateway and access-mode enforcement.
- Keycloak provides SSO, users, groups, and role mapping.
- A FastAPI management backend scaffold now exists for onboarding, provisioning workflows, runtime settings, and audit logs.
- A Next.js/React management UI shell now exists and is being expanded.
- Grafana, Loki, Prometheus, Alloy, Node Exporter, and cAdvisor provide logs, metrics, dashboards, and collector workflows.
- Wazuh provides SIEM, endpoint monitoring, alerts, and security investigation workflows.
- PostgreSQL supports local Docker and external managed database modes for Management and Keycloak data.

## Repository Guide

- `docs/` contains the full architecture, deployment, security, operations, and roadmap documentation.
- `compose/` contains Docker Compose files and profiles.
- `nginx/` contains reverse proxy templates and access-mode configs.
- `keycloak/` contains realm, client, role, and group mapping assets.
- `management-api/` contains the FastAPI backend scaffold.
- `management-ui/` contains the Next.js/React frontend scaffold.
- `grafana/`, `loki/`, `prometheus/`, `alloy/`, and `wazuh/` contain service configuration baselines.
- `scripts/` contains deployment, validation, and healthcheck automation (backup/restore scripting planned).
- `logs/` and `backups/` are local runtime areas and are ignored by Git except placeholders.

## Current Stage

Current stage is active implementation:

- Sprint 1 (Docker foundation): completed baseline.
- Sprint 2 (identity and SSO foundation): completed baseline.
- Sprint 3 (management API core): completed baseline.
- Sprint 4 (application and RBAC APIs): completed baseline.
- Sprint 5 (management UI core): completed baseline.
- Sprint 6 (Grafana provisioning): in progress.
- Sprint 7 (Loki, Prometheus, and Alloy provisioning): in progress.
- Sprint 8 (Wazuh SIEM integration): in progress.
- Sprint 9 (Backup and restore): in progress.
- Sprint 10 (Production hardening): in progress.
- Sprint 11 (End-to-end release candidate): in progress.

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

## Sprint 3 Management API Core (Completed Baseline)

- FastAPI scaffold with `/api/health`, `/api/ready`, and `/api/me`
- JWT auth middleware using Keycloak JWKS
- SQLAlchemy core models and Alembic migration baseline
- Conda-based Sprint 3 acceptance script: `scripts/sprint3_acceptance.ps1`

## Sprint 4 Application/RBAC APIs (Completed Baseline)

- CRUD APIs added for applications, environments, role-bindings, log-sources, and metric-targets
- Runtime settings and audit events APIs added
- Audit events are recorded for all writes on supported resources
- Conda-based Sprint 4 smoke script: `scripts/sprint4_smoke.py`

## Sprint 5 Management UI Core (Completed Baseline)

- Next.js/React app scaffold with shared app shell and navigation
- Token-based login and protected route middleware
- API-connected pages for applications, application environments, runtime settings, and audit events
- Server-action forms for core create/update/delete flows
- Dockerfile and compose wiring for `management-ui`

## Sprint 6 Grafana Provisioning (In Progress)

- Provisioning task endpoints added:
  - `POST /api/provisioning/run`
  - `GET /api/provisioning/tasks`
  - `GET /api/provisioning/tasks/{id}`
- Grafana provisioner worker stub added with deterministic team/folder/permission planning
- Idempotency-key support added to provisioning tasks
- Environment creation now enqueues Grafana sync provisioning tasks

## Sprint 7 Observability Provisioning (In Progress)

- Provisioning API now supports observability sync runs:
  - `target_system=observability`
  - `task_type=observability_sync`
- Observability provisioner worker stub added to generate deterministic:
  - Loki label conventions
  - Alloy scrape plan previews from active log sources
  - Prometheus file_sd target previews from active metric targets
- Environment creation, log source writes, and metric target writes now enqueue observability sync provisioning tasks

## Sprint 8 Wazuh Provisioning (In Progress)

- Provisioning API now supports Wazuh sync runs:
  - `target_system=wazuh`
  - `task_type=wazuh_sync`
- Wazuh provisioner worker stub added to generate deterministic:
  - SSO client/realm expectation metadata
  - Wazuh RBAC mapping plan from app/environment role bindings
  - agent onboarding profile/group scaffold
- Environment creation and role-binding writes now enqueue Wazuh sync provisioning tasks

## Sprint 9 Backup And Restore Provisioning (In Progress)

- Provisioning API now supports backup sync runs:
  - `target_system=backup`
  - `task_type=backup_sync`
- Backup/restore provisioner worker stub added to generate deterministic:
  - backup artifact scope and naming conventions
  - encryption/retention/schedule plan from runtime settings
  - restore order and validation checks
- Environment creation now enqueues backup sync provisioning tasks

## Sprint 10 Production Hardening Provisioning (In Progress)

- Provisioning API now supports hardening sync runs:
  - `target_system=hardening`
  - `task_type=hardening_sync`
- Production hardening provisioner worker stub added to generate deterministic:
  - access mode and TLS hardening plan
  - host hardening checklist
  - service resource profile defaults
  - readiness and monitoring checks
- Environment creation now enqueues hardening sync provisioning tasks

## Sprint 11 Release Candidate Provisioning (In Progress)

- Provisioning API now supports release candidate sync runs:
  - `target_system=release`
  - `task_type=release_candidate_sync`
- Release candidate provisioner worker stub added to generate deterministic:
  - end-to-end validation checklist
  - release artifact expectations
  - gate profile and exit criteria
- Environment creation now enqueues release candidate sync provisioning tasks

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
