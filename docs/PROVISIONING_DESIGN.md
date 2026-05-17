# Provisioning Design

## Purpose

Provisioning converts application, environment, and permission records into actual state in Keycloak, Grafana, Loki, Prometheus, Alloy, and Wazuh.

## Principles

- Idempotent tasks.
- Validate before applying.
- Prefer additive updates over destructive changes.
- Record every attempt.
- Keep generated config separate from hand-authored config.
- Roll back failed generated config activation where possible.

## Keycloak Provisioning

- Create platform groups and application/environment groups.
- Map users and groups to roles.
- Create or update OAuth clients for Portal, Grafana, and Wazuh.
- Keep Keycloak as the source of truth for authentication.

## Grafana Provisioning

- Create teams that mirror Keycloak groups.
- Create folders per application/environment.
- Apply folder permissions based on role bindings.
- Provision starter dashboards from templates.
- Validate datasource availability before dashboard provisioning.

## Loki And Alloy Provisioning

- Generate labels using `application`, `environment`, `service`, `source`, and `host`.
- Generate Alloy scrape blocks from active log sources.
- Validate generated Alloy config before activation.
- Reload Alloy after successful validation.

## Prometheus Provisioning

- Generate file discovery targets from active metric targets.
- Validate target files as well-formed YAML or JSON.
- Reload Prometheus after target updates.

## Wazuh Provisioning

- Configure SSO with Keycloak.
- Map security users to Wazuh RBAC roles.
- Maintain agent onboarding documentation and future automation hooks.
- Keep application roles separate from SIEM roles unless explicitly granted.

## Failure Handling

Provisioning failure must not remove the previous working configuration. Failed tasks remain visible in the portal with error detail and retry actions.

