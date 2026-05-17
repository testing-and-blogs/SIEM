# ADR 0001: Use Keycloak For Identity And SSO

## Status

Accepted

## Decision

Use Keycloak as the central identity provider for users, groups, roles, and SSO.

## Rationale

Keycloak supports OIDC/SAML, group mapping, local users, external federation, and self-hosted deployment. It fits the requirement for dynamic authentication and role management across Portal, Grafana, and Wazuh.

## Consequences

- Keycloak becomes a critical service.
- Realm, client, role, and group configuration must be backed up.
- Future enterprise identity providers can federate into Keycloak.

