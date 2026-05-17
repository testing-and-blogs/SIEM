# Management API (Sprint 3 Foundation)

This service is the FastAPI control plane for onboarding, RBAC orchestration, provisioning, runtime settings, and audit visibility.

## Included In This Sprint Step

- FastAPI service scaffold with versioned `/api` endpoints.
- Health and readiness endpoints:
  - `GET /api/health`
  - `GET /api/ready`
- Authentication middleware for Bearer JWT validation against Keycloak JWKS.
- Base SQLAlchemy models:
  - `Application`
  - `Environment`
  - `RoleBinding`
  - `RuntimeSetting`
  - `ProvisioningTask`
  - `AuditEvent`
- Alembic migration setup with initial schema migration.
- Dockerfile that runs migrations before service startup.

## Current API Surface

- `GET /api/health`
- `GET /api/ready`
- `GET /api/me` (protected)
- Applications:
  - `GET/POST /api/applications`
  - `GET/PATCH/DELETE /api/applications/{id}`
  - `GET/POST /api/applications/{id}/environments`
- Environments:
  - `GET/PATCH/DELETE /api/environments/{id}`
- Role bindings:
  - `GET/POST /api/role-bindings`
  - `GET/PATCH/DELETE /api/role-bindings/{id}`
- Log sources:
  - `GET/POST /api/log-sources`
  - `GET/PATCH/DELETE /api/log-sources/{id}`
- Metric targets:
  - `GET/POST /api/metric-targets`
  - `GET/PATCH/DELETE /api/metric-targets/{id}`
- Runtime settings:
  - `GET /api/runtime-settings`
  - `PATCH /api/runtime-settings`
- Audit events:
  - `GET /api/audit-events`
- Provisioning:
  - `POST /api/provisioning/run`
  - `GET /api/provisioning/tasks`
  - `GET /api/provisioning/tasks/{id}`
  - supported `target_system`: `grafana`, `observability`, `wazuh`, `backup`, `hardening`, `release`
  - supported `task_type`: `grafana_sync`, `observability_sync`, `wazuh_sync`, `backup_sync`, `hardening_sync`, `release_candidate_sync`

## Local Dev (Without Docker)

```powershell
cd management-api
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8080
```

## Docker Runtime

This service is wired into `compose/docker-compose.yml` and starts as part of profile `core`.

## Conda Validation

From repository root:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\sprint3_acceptance.ps1 -CondaEnv siem-api
conda run -n siem-api python scripts/sprint4_smoke.py
```
