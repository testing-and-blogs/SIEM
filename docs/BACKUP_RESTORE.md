# Backup and Restore

## Backup Scope

Backups must cover:

- Management database
- Keycloak database
- Keycloak realm export
- Grafana data and dashboard exports
- Loki data
- Prometheus data
- Wazuh manager, indexer, dashboard data, certificates, and configuration
- generated Alloy and Prometheus configs
- deployment environment templates without real secrets

## Database Backup Modes

Local DB mode:

- run logical dumps from PostgreSQL containers
- archive related named volumes

External DB mode:

- run logical dumps using configured connection strings
- document provider snapshots where available

## Volume Backups

Volume backups should be compressed and encrypted. Backup archives must not be committed to Git.

## Retention

Default backup retention is controlled by deployment configuration. A practical first default is 14 days, but production retention should match business and compliance needs.

## Restore Strategy

Restore order:

1. Stop affected services.
2. Restore databases.
3. Restore service volumes.
4. Restore generated configs.
5. Start identity and management services.
6. Start observability services.
7. Start SIEM services.
8. Validate SSO, dashboards, logs, metrics, and Wazuh alerts.

## Validation

Backups are not considered valid until a restore test has been completed in a separate environment.

Minimum validation:

- Management API can read applications and role bindings.
- Keycloak users, groups, and clients exist.
- Grafana dashboards and folder permissions exist.
- Loki and Prometheus start with restored data.
- Wazuh dashboard and indexer start successfully.

