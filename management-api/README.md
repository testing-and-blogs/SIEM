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
