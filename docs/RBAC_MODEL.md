# RBAC Model

## Identity Source

Keycloak is the source of truth for users, groups, identity provider federation, SSO sessions, and high-level role assignments.

## Platform Roles

| Role | Responsibility |
| --- | --- |
| Super Admin | Full access to all applications, dashboards, SIEM, users, roles, settings, and backups |
| Monitoring Admin | Manage observability sources, dashboards, alerts, collectors, and provisioning |
| Security Analyst | View and investigate Wazuh alerts, incidents, compliance events, and security dashboards |
| Application Admin | Manage dashboards and access for assigned app/environment scope |
| Developer | View logs and metrics for assigned app/environment scope |
| Viewer | Read-only access to assigned dashboards |

## Group Naming

Keycloak groups should follow this pattern:

```text
/platform/super-admins
/platform/monitoring-admins
/platform/security-analysts
/apps/{application}/{environment}/admins
/apps/{application}/{environment}/developers
/apps/{application}/{environment}/viewers
```

## Grafana Mapping

Grafana teams mirror application/environment groups:

```text
team-{application}-{environment}-admins
team-{application}-{environment}-developers
team-{application}-{environment}-viewers
team-platform-super-admins
team-platform-monitoring-admins
```

Grafana folders use:

```text
{APPLICATION} / {ENVIRONMENT}
```

Folder permissions:

| Team | Permission |
| --- | --- |
| Super Admins | Admin |
| Monitoring Admins | Admin |
| App Admins | Admin on assigned app/environment |
| Developers | View or Edit based on policy |
| Viewers | View |

## Wazuh Mapping

Wazuh uses Keycloak SSO for authentication and Wazuh RBAC for authorization.

Recommended Wazuh role mapping:

- Super Admin: Wazuh administrator role.
- Security Analyst: alert, agent, incident, and compliance read access.
- Monitoring Admin: limited operational visibility where required.
- App roles: no default Wazuh access unless explicitly granted.

## Permission Rules

- Deny by default.
- Scope app roles by application and environment.
- Never grant global Grafana admin to application teams.
- Never reuse shared admin accounts for daily operation.
- Every permission change must be audited.

