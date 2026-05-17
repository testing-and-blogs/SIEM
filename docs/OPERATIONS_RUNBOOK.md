# Operations Runbook

## Daily Checks

- Confirm containers are healthy.
- Confirm disk usage is below warning thresholds.
- Confirm backup jobs completed.
- Review Wazuh alerts.
- Review failed login and admin audit events.
- Confirm Loki and Prometheus ingestion is active.

## Service Health

Key health areas:

- Nginx routes
- Keycloak login
- Management API health endpoint
- Grafana datasource health
- Loki readiness
- Prometheus targets
- Alloy collector status
- Wazuh manager, indexer, and dashboard status

## Restart Order

Recommended restart order:

1. databases
2. Keycloak
3. Management API
4. Management UI
5. Loki and Prometheus
6. Grafana
7. Alloy and exporters
8. Wazuh Indexer
9. Wazuh Manager
10. Wazuh Dashboard
11. Nginx

## Common Incidents

### Users cannot login

Check Keycloak health, DNS, Nginx route, client secrets, redirect URIs, and clock sync.

### Grafana dashboards are missing

Check Grafana provisioning logs, Management API provisioning tasks, folder permissions, and dashboard export/import status.

### Logs are missing

Check Alloy config, log path permissions, Loki readiness, labels, and application log output.

### Metrics are missing

Check Prometheus targets, service discovery files, exporter health, and network access.

### Wazuh alerts are missing

Check agent enrollment, Wazuh Manager status, indexer health, and dashboard index patterns.

### Disk is filling

Check Loki retention, Prometheus retention, Wazuh index retention, backup retention, and large application logs.

## Break-Glass Access

Break-glass local admin credentials must be stored securely outside Git and rotated after use.

