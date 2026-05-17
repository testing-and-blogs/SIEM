# ADR 0003: Use Wazuh For SIEM

## Status

Accepted

## Decision

Use Wazuh for SIEM, endpoint monitoring, security alerts, file integrity monitoring, agent management, and compliance-oriented visibility.

## Rationale

Wazuh provides a production-ready open-source SIEM capability and avoids building custom security detection from scratch.

## Consequences

- Wazuh remains a separate security domain with Wazuh RBAC.
- Wazuh SSO and RBAC mapping require careful validation.
- Wazuh data and certificates must be backed up.

