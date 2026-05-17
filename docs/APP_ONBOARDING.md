# Application Onboarding

## Purpose

Application onboarding defines how a new business application becomes visible in logs, metrics, dashboards, access control, and SIEM workflows.

## Registration Data

Each application should provide:

- application name
- application slug
- owner
- environments
- log sources
- metric targets
- server or container identifiers
- access groups
- dashboard requirements
- retention overrides if needed

## Labels

All logs must include these labels:

```text
application
environment
service
source
host
```

Recommended examples:

```text
application=hrms
environment=production
service=api
source=django
host=hrms-prod-01
```

## Onboarding Workflow

1. Register application and environments.
2. Define owners and access groups.
3. Add log sources and metric targets.
4. Generate collector configuration.
5. Provision Grafana folders, teams, dashboards, and permissions.
6. Configure Wazuh agent and SIEM visibility where needed.
7. Validate logs, metrics, dashboards, and access boundaries.

## Access Validation

After onboarding:

- Super admins can see the application.
- App admins can manage only their assigned scope.
- Developers can view assigned logs and metrics.
- Viewers have read-only access.
- Other app teams cannot see the application dashboards or logs.

## Future Sample Apps

Sample HRMS and ATS applications are intentionally not included in the foundation stage. They should be added later as development fixtures when implementation begins.

