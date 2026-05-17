# Sprint Plan

## Tracking Rules

- Sprint duration: 2 weeks by default.
- Status values: `Not Started`, `In Progress`, `Blocked`, `Done`.
- Tracking lives in Markdown first and can later migrate to Jira, Linear, or another tool.
- Update cadence: refresh this file after each meaningful implementation commit.
- Keep `Current step` and `Next execution step` synchronized with actual repository state.

## Sprint Overview

| Sprint | Goal | Status |
| --- | --- | --- |
| Sprint 0 | Documentation completion | Done |
| Sprint 1 | Docker foundation | Done |
| Sprint 2 | Identity and SSO foundation | Done |
| Sprint 3 | Management API core | Done |
| Sprint 4 | Application and RBAC APIs | Done |
| Sprint 5 | Management UI core | Done |
| Sprint 6 | Grafana provisioning | In Progress |
| Sprint 7 | Loki, Prometheus, and Alloy provisioning | In Progress |
| Sprint 8 | Wazuh SIEM integration | In Progress |
| Sprint 9 | Backup and restore | In Progress |
| Sprint 10 | Production hardening | In Progress |
| Sprint 11 | End-to-end release candidate | In Progress |

## Active Completion Checklist (Living)

Last updated: 2026-05-17

### Sprint 6 Remaining Steps

- [ ] Replace Grafana dry-run stub with real Grafana API apply/reconcile flow.
- [ ] Add idempotent reconciliation for teams, folders, permissions, and dashboard seeds.
- [ ] Add failure categorization and retry-safe error handling for Grafana calls.

### Sprint 7 Remaining Steps

- [ ] Write generated Alloy config to managed generated paths.
- [ ] Write generated Prometheus `file_sd` targets to managed generated paths.
- [ ] Add syntax validation and controlled reload flow for Alloy and Prometheus.

### Sprint 8 Remaining Steps

- [ ] Implement real Wazuh SSO/RBAC apply flow beyond planning stubs.
- [ ] Add app/environment role-to-Wazuh-role reconciliation with drift handling.
- [ ] Add agent onboarding script/profile generation and validation hooks.

### Sprint 9 Remaining Steps

- [ ] Implement real backup archive and encryption execution flow.
- [ ] Implement restore execution flow (DB, volumes, generated configs) in correct order.
- [ ] Add restore validation automation and evidence output.

### Sprint 10 Remaining Steps

- [ ] Implement enforceable TLS/access-mode hardening apply logic.
- [ ] Implement resource profile enforcement and readiness-gate checks.
- [ ] Implement operational hardening report with pass/fail outputs per control.

### Sprint 11 Remaining Steps

- [x] Implement release-candidate apply orchestration across all provisioning domains.
- [x] Generate release artifacts (`release-candidate-checklist`, provisioning summary, validation output).
- [x] Implement final release gate decision (`pass`/`fail`) with blocking reasons.
- [ ] Run end-to-end release validation in a clean environment and record results.

## Sprint 0: Documentation Completion

- Scope: API spec, data model, provisioning design, configuration, test strategy, threat model, release plan, ADRs, and sprint plan.
- Deliverables: complete docs and README index updates.
- Dependencies: initial documentation foundation.
- Acceptance: all docs exist, README is updated, and changes are committed.
- Status: Done

## Sprint 1: Docker Foundation

- Scope: Compose profiles, Nginx base routing, networks, volumes, environment loading, health checks, validation scripts.
- Deliverables: runnable core Docker structure.
- Dependencies: Sprint 0.
- Acceptance: core services can be started and inspected through Docker Compose.
- Status: Done

Completed in repository:

- Compose profiles and baseline service wiring added.
- Nginx base routing configuration added.
- Base observability configs and Grafana provisioning seeds added.
- Validation/startup/healthcheck scripts added.

## Sprint 2: Identity And SSO Foundation

- Scope: Keycloak realm, clients, groups, roles, SSO flows for Portal and Grafana.
- Deliverables: importable Keycloak config.
- Dependencies: Sprint 1.
- Acceptance: Keycloak starts with expected realm, clients, roles, and groups.
- Status: Done

Completed in repository:

- Add importable Keycloak realm with platform roles, group hierarchy, and baseline OIDC clients.
- Wire Keycloak startup import in Compose.
- Baseline OIDC wiring for Grafana.

## Sprint 3: Management API Core

- Scope: FastAPI app, DB connection, migrations, health endpoint, auth middleware, base models, audit framework.
- Deliverables: protected API skeleton with migrations.
- Dependencies: Sprint 2.
- Acceptance: API starts, migrations run, health works, protected routes require auth.
- Status: Done

Completed in repository:

- FastAPI service scaffold with auth middleware, health/ready endpoints, SQLAlchemy models, and Alembic migration baseline.
- Conda-based acceptance script validates:
  - migrations run
  - health and readiness endpoints work
  - protected route rejects missing token

## Sprint 4: Application And RBAC APIs

- Scope: application, environment, role binding, log source, metric target, runtime setting, and audit APIs.
- Deliverables: CRUD APIs and tests.
- Dependencies: Sprint 3.
- Acceptance: core workflows are tested and audit events are recorded.
- Status: Done

Completed in repository:

- Implemented CRUD APIs for:
  - applications
  - environments
  - role-bindings
  - log-sources
  - metric-targets
- Implemented runtime settings API:
  - `GET /api/runtime-settings`
  - `PATCH /api/runtime-settings`
- Implemented audit events API:
  - `GET /api/audit-events`
- Added audit event creation on all write operations for supported resources.
- Added Conda-based smoke workflow to verify CRUD and audit event recording across these APIs.

## Sprint 5: Management UI Core

- Scope: Next.js/React shell, login, navigation, application list/detail, environment management, settings, audit views.
- Deliverables: usable admin portal shell.
- Dependencies: Sprint 4.
- Acceptance: UI manages core records through the API.
- Status: Done

Completed in repository:

- Next.js/React management UI shell scaffold created.
- Token-based login page and auth middleware guard added.
- Protected session workflow with sign-out action added.
- Application management UI supports:
  - create/delete applications
  - application detail view
  - environment create/update/delete
- Runtime settings UI supports patch updates through form actions.
- Audit events and settings views are API-connected.
- Docker build and compose wiring added for management-ui service.

## Sprint 6: Grafana Provisioning

- Scope: Grafana teams, folders, permissions, datasources, starter dashboards.
- Deliverables: idempotent Grafana provisioning worker.
- Dependencies: Sprint 4.
- Acceptance: application/environment creation provisions Grafana assets.
- Status: In Progress

Current step:

- Added provisioning task API surface:
  - `POST /api/provisioning/run`
  - `GET /api/provisioning/tasks`
  - `GET /api/provisioning/tasks/{id}`
- Added Grafana provisioner worker stub with deterministic folder/team/permission planning.
- Added idempotency-key support to provisioning tasks.
- Environment creation now enqueues Grafana sync provisioning tasks.

## Sprint 7: Loki, Prometheus, And Alloy Provisioning

- Scope: generated collector configs, metric discovery, validation, reload workflows.
- Deliverables: dynamic logs and metrics onboarding.
- Dependencies: Sprint 6.
- Acceptance: log and metric sources can be configured and verified.
- Status: In Progress

Current step:

- Added observability provisioning target support:
  - `target_system=observability`
  - `task_type=observability_sync`
- Added observability provisioner worker stub with deterministic generation for:
  - Loki label conventions
  - Alloy scrape plan preview from active log sources
  - Prometheus file_sd target preview from active metric targets
- Environment, log source, and metric target writes now enqueue observability sync tasks.
- Extended smoke checks to execute and validate observability provisioning flow.

## Sprint 8: Wazuh SIEM Integration

- Scope: Wazuh profile, SSO config, RBAC mapping, agent onboarding docs/scripts, SIEM validation.
- Deliverables: integrated SIEM deployment path.
- Dependencies: Sprint 2.
- Acceptance: Wazuh dashboard is reachable, roles are mapped, and agent onboarding is documented.
- Status: In Progress

Current step:

- Added Wazuh provisioning target support:
  - `target_system=wazuh`
  - `task_type=wazuh_sync`
- Added Wazuh provisioner worker stub with deterministic generation for:
  - Keycloak SSO expectation metadata
  - Wazuh RBAC mapping plan from scoped role bindings
  - Agent onboarding profile/group scaffold
- Environment creation now enqueues Wazuh sync provisioning tasks.
- Role binding create/update/delete now enqueues Wazuh sync tasks for scoped app/environment mappings.
- Extended smoke checks to execute and validate Wazuh provisioning flow.

## Sprint 9: Backup And Restore

- Scope: DB dumps, volume backup, config backup, encryption, restore scripts, restore validation.
- Deliverables: backup and restore automation.
- Dependencies: Sprint 7 and Sprint 8.
- Acceptance: backup and restore workflow is tested in a clean environment.
- Status: In Progress

Current step:

- Added backup provisioning target support:
  - `target_system=backup`
  - `task_type=backup_sync`
- Added backup/restore provisioner worker stub with deterministic generation for:
  - backup scope and artifact naming
  - encryption/retention/schedule runtime settings usage
  - restore order and validation checklist
- Environment creation now enqueues backup sync provisioning tasks.
- Extended smoke checks to execute and validate backup provisioning flow.

## Sprint 10: Production Hardening

- Scope: TLS/access modes, host hardening checklist, resource limits, retention, stack monitoring, readiness checks.
- Deliverables: production readiness package.
- Dependencies: Sprint 9.
- Acceptance: readiness checklist passes for single-host deployment.
- Status: In Progress

Current step:

- Added hardening provisioning target support:
  - `target_system=hardening`
  - `task_type=hardening_sync`
- Added production hardening provisioner worker stub with deterministic generation for:
  - access mode and TLS plan
  - host hardening checklist
  - service resource profile defaults
  - readiness and stack monitoring checks
- Environment creation now enqueues hardening sync provisioning tasks.
- Extended smoke checks to execute and validate hardening provisioning flow.

## Sprint 11: End-To-End Release Candidate

- Scope: SSO, RBAC, app onboarding, provisioning, logs, metrics, SIEM, backup/restore, restart persistence.
- Deliverables: release candidate.
- Dependencies: Sprint 10.
- Acceptance: release candidate is documented, tagged, and ready for controlled deployment.
- Status: In Progress

Current step:

- Added release provisioning target support:
  - `target_system=release`
  - `task_type=release_candidate_sync`
- Added release candidate provisioner worker stub with deterministic generation for:
  - end-to-end validation checklist
  - release artifact expectations
  - gate profile and exit criteria
- Environment creation now enqueues release candidate sync provisioning tasks.
- Extended smoke checks to execute and validate release candidate provisioning flow.
- Started release apply-flow orchestration implementation:
  - aggregate latest provisioning status per target system for gate inputs
  - generate release artifact payload outputs in task result
  - evaluate release gate with pass/fail and blocking reasons
- Release gate evaluation now uses aggregated per-target task counts (succeeded/failed/pending/running).

Next execution step:

- Persist release artifacts to a managed output location and add retention/cleanup strategy.
- Expand release gate checks from provisioning status to end-to-end service checks (SSO, RBAC, data-path, restore validation).
- Run full clean-environment RC validation and record results in release evidence artifacts.
