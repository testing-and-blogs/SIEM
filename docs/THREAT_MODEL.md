# Threat Model

## Trust Boundaries

- User browser to Nginx.
- Nginx to internal services.
- Management API to external platform APIs.
- Collectors to monitoring backend.
- Backup jobs to backup storage.

## Key Assets

- User identities and sessions.
- Application logs.
- Security alerts.
- Database contents.
- OAuth client secrets.
- Backup archives.
- Generated collector configs.

## Threats And Mitigations

| Threat | Mitigation |
| --- | --- |
| Unauthorized dashboard access | Deny-by-default RBAC, folder permissions, SSO groups |
| Secret leakage in Git | `.gitignore`, `.env.example`, review gates |
| Sensitive data in logs | logging policy, masking guidance, retention controls |
| Privilege escalation | scoped roles, audit logs, least privilege service accounts |
| Public exposure of internal ports | Nginx-only exposure and private Docker networks |
| Broken backup restore | scheduled restore validation |
| Malicious config generation | validation before activation and audited changes |
| Collector abuse | limited credentials and scoped network access |

## Security Review Points

- OAuth redirect URIs.
- Grafana role mapping.
- Wazuh RBAC mapping.
- Nginx access mode.
- Database exposure.
- Backup encryption.
- Audit event completeness.

