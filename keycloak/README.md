# Keycloak Foundation Assets

This folder contains Sprint 2 identity and SSO bootstrap assets.

## Realm Import

- Realm file: `realm/siem-platform-realm.json`
- Compose mounts this file into `/opt/keycloak/data/import`.
- Keycloak starts with `--import-realm`, so the realm is imported on first boot.

## Included Baseline

- Platform roles:
  - `super-admin`
  - `monitoring-admin`
  - `security-analyst`
  - `application-admin`
  - `developer`
  - `viewer`
- Group hierarchy baseline:
  - `/platform/super-admins`
  - `/platform/monitoring-admins`
  - `/platform/security-analysts`
  - `/apps/_template/{local,dev,staging,production}/{admins,developers,viewers}`
- OIDC clients:
  - `management-ui` (public client)
  - `management-api` (confidential service client)
  - `grafana` (confidential client)
  - `wazuh` (confidential client)

## Important

- Replace default client secrets before production.
- Realm import is idempotent only for first creation by default. If realm already exists in DB, updates require explicit admin/API changes or a reset in local dev.
