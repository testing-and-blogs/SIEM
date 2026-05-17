# API Specification

## Purpose

The Management API is the control plane for application onboarding, role assignments, runtime settings, provisioning, and audit visibility. The browser UI must call only this API, never Grafana, Keycloak, Loki, Prometheus, Alloy, or Wazuh directly.

## Conventions

- Base path: `/api`
- Format: JSON
- Authentication: Keycloak-issued OIDC access token
- Authorization: platform role plus application/environment role binding
- IDs: UUID for internal resources
- Time: UTC ISO 8601 timestamps
- Pagination: `page`, `page_size`, `total`, `items`
- Audit: every write action creates an audit event

## Error Shape

```json
{
  "error": {
    "code": "RESOURCE_NOT_FOUND",
    "message": "Application not found",
    "request_id": "req_123",
    "details": {}
  }
}
```

## Endpoint Groups

| Resource | Endpoints |
| --- | --- |
| Health | `GET /api/health`, `GET /api/ready` |
| Applications | `GET/POST /api/applications`, `GET/PATCH/DELETE /api/applications/{id}` |
| Environments | `GET/POST /api/applications/{id}/environments`, `PATCH/DELETE /api/environments/{id}` |
| Role bindings | `GET/POST /api/role-bindings`, `PATCH/DELETE /api/role-bindings/{id}` |
| Log sources | `GET/POST /api/log-sources`, `PATCH/DELETE /api/log-sources/{id}` |
| Metric targets | `GET/POST /api/metric-targets`, `PATCH/DELETE /api/metric-targets/{id}` |
| Runtime settings | `GET/PATCH /api/runtime-settings` |
| Provisioning | `POST /api/provisioning/run`, `GET /api/provisioning/tasks` |
| Audit | `GET /api/audit-events` |

## Authorization Rules

- Super Admin can access all endpoints.
- Monitoring Admin can manage observability resources and provisioning.
- Security Analyst can view SIEM-related status and security audit events.
- Application Admin can manage assigned application/environment scopes.
- Developer can view assigned application/environment logs and metrics metadata.
- Viewer can view assigned dashboards and read-only metadata.

## Write Behavior

All writes must be idempotent where external systems are involved. Provisioning tasks must record success, failure, retries, and target system state.

