# Software Requirements Specification

## Purpose

This document defines the functional and non-functional software requirements for the centralized monitoring and SIEM platform.

## System Overview

The system provides a management portal and backend that integrate with Keycloak, Grafana, Loki, Prometheus, Alloy, and Wazuh. It supports application onboarding, environment management, role assignments, dashboard provisioning, log and metric collection, SIEM access, runtime settings, audit logs, backup, and restore.

## Functional Requirements

| ID | Requirement |
| --- | --- |
| FR-001 | The system must allow admins to create, update, disable, and archive applications. |
| FR-002 | The system must allow admins to create multiple environments per application. |
| FR-003 | The system must allow admins to assign users or groups to application/environment roles. |
| FR-004 | The system must integrate with Keycloak for SSO authentication. |
| FR-005 | The system must synchronize application role mappings to Grafana teams and folder permissions. |
| FR-006 | The system must create Grafana folders for application/environment scopes. |
| FR-007 | The system must provision starter dashboards for logs, metrics, errors, and service health. |
| FR-008 | The system must generate Loki label conventions for each application/environment. |
| FR-009 | The system must generate Alloy collector configuration for log sources. |
| FR-010 | The system must generate Prometheus scrape target configuration for metric targets. |
| FR-011 | The system must reload or apply collector and monitoring configuration safely. |
| FR-012 | The system must allow runtime configuration of log, metric, and SIEM retention settings. |
| FR-013 | The system must record audit events for administrative actions. |
| FR-014 | The system must support Wazuh SSO integration with Keycloak. |
| FR-015 | The system must map security roles to Wazuh RBAC permissions. |
| FR-016 | The system must support backup workflows for databases, volumes, generated configs, dashboards, and Wazuh data. |
| FR-017 | The system must support restore workflows and restore validation. |
| FR-018 | The system must support local and external PostgreSQL database modes for Management and Keycloak databases. |

## Non-Functional Requirements

| ID | Requirement |
| --- | --- |
| NFR-001 | The system must be deployable using Dockerized services. |
| NFR-002 | The first production deployment must run on a hardened single host. |
| NFR-003 | The architecture must allow future migration to multi-host or Kubernetes deployment. |
| NFR-004 | The system must follow deny-by-default authorization. |
| NFR-005 | The system must keep internal services private and expose only the reverse proxy. |
| NFR-006 | The system must support configurable public HTTPS, VPN/IP allowlist, and private/LAN access modes. |
| NFR-007 | The system must keep secrets out of Git. |
| NFR-008 | The system must support persistent storage for stateful services. |
| NFR-009 | The system must provide auditable administrative activity. |
| NFR-010 | The system must support operational health checks and troubleshooting workflows. |

## User Roles

- Super Admin
- Monitoring Admin
- Security Analyst
- Application Admin
- Developer
- Viewer

## Core Workflows

### Application Onboarding

1. Admin creates an application.
2. Admin creates one or more environments.
3. Admin defines log sources and metric targets.
4. Admin assigns users or groups to roles.
5. System provisions Grafana assets and collector configuration.
6. System records audit events and provisioning status.

### Permission Update

1. Admin changes a user or group role binding.
2. System updates Keycloak mappings.
3. System updates Grafana team/folder permissions.
4. System records an audit event.

### Retention Update

1. Admin changes retention settings.
2. System validates the new values.
3. System updates affected service configuration.
4. System reloads or restarts affected services safely.
5. System records an audit event.

### Backup And Restore

1. Backup job exports databases, configs, dashboards, and service data.
2. Backup archive is compressed and encrypted.
3. Restore process restores databases first, then volumes and configs.
4. Validation confirms login, dashboards, logs, metrics, and SIEM functionality.

## External Interfaces

- Keycloak Admin API
- Grafana HTTP API
- Prometheus configuration or file discovery
- Alloy generated configuration
- Wazuh dashboard and RBAC configuration
- PostgreSQL database connections

## Constraints

- No real secrets may be stored in Git.
- Sample applications are excluded from the documentation foundation stage.
- Loki object storage is a future extension.
- Kubernetes deployment is a future extension.

