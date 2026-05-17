# Release Plan

## Release Stages

| Version | Goal |
| --- | --- |
| `v0.1-docs` | Complete documentation and sprint tracking |
| `v0.2-docker-foundation` | Compose profiles and base service startup |
| `v0.3-identity` | Keycloak realm, roles, groups, SSO clients |
| `v0.4-api-core` | Management API, DB models, migrations, audit |
| `v0.5-ui-core` | Management UI for core workflows |
| `v0.6-provisioning` | Grafana, Alloy, Prometheus provisioning |
| `v0.7-siem` | Wazuh profile, SSO, RBAC, validation |
| `v0.8-backup-restore` | Backup, restore, validation workflows |
| `v1.0-release-candidate` | End-to-end production-ready single-host release |

## Release Gates

- Documentation updated.
- Tests pass.
- Security checks pass.
- Backup and restore verified.
- No secrets committed.
- Rollback path documented.

## Rollback Criteria

Rollback is required when:

- SSO is broken for admins.
- RBAC exposes cross-application data.
- provisioning corrupts working service configuration.
- data loss is detected.
- restore validation fails.

