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
