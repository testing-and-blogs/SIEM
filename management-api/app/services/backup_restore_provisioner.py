from __future__ import annotations

from datetime import UTC, datetime
from typing import Any


class BackupRestoreProvisioner:
    """
    Sprint 9 starter provisioner.

    Generates deterministic backup and restore plans. Later sprint steps will
    execute archive/encryption and restore workflows with actual service hooks.
    """

    def build_plan(self, payload: dict[str, Any]) -> dict[str, Any]:
        application_slug = str(payload.get("application_slug", "")).strip()
        environment_name = str(payload.get("environment_name", "")).strip()
        runtime_settings = dict(payload.get("runtime_settings", {}))

        if not application_slug or not environment_name:
            raise ValueError("application_slug and environment_name are required for backup provisioning")

        snapshot_prefix = f"{application_slug}-{environment_name}-{datetime.now(UTC).strftime('%Y%m%d')}"
        return {
            "scope": {
                "application": application_slug,
                "environment": environment_name,
            },
            "artifacts": {
                "db_dumps": [
                    "management-postgres.sql.gz",
                    "keycloak-postgres.sql.gz",
                ],
                "volume_archives": [
                    "grafana-data.tar.gz.enc",
                    "loki-data.tar.gz.enc",
                    "prometheus-data.tar.gz.enc",
                    "wazuh-data.tar.gz.enc",
                ],
                "config_archives": [
                    "generated-alloy-config.tar.gz.enc",
                    "generated-prometheus-file-sd.tar.gz.enc",
                    "keycloak-realm-export.json.enc",
                ],
                "archive_prefix": snapshot_prefix,
            },
            "encryption": {
                "mode": runtime_settings.get("backup_encryption_mode", "aes256-gcm"),
                "password_source": "BACKUP_ENCRYPTION_PASSWORD",
            },
            "retention": {
                "days": runtime_settings.get("backup_retention", "14d"),
                "schedule": runtime_settings.get("backup_schedule", "daily@02:00"),
            },
            "restore_order": [
                "stop services",
                "restore databases",
                "restore volumes",
                "restore generated configs",
                "start core services",
                "start observability services",
                "start siem services",
                "run validation checks",
            ],
            "validation_checks": [
                "management api can read applications and role bindings",
                "keycloak users/groups/clients present",
                "grafana dashboards and folder permissions present",
                "loki and prometheus data loads",
                "wazuh dashboard and indexer ready",
            ],
        }

    def run(self, payload: dict[str, Any]) -> dict[str, Any]:
        dry_run = bool(payload.get("dry_run", True))
        plan = self.build_plan(payload)
        return {
            "mode": "dry_run" if dry_run else "apply_stub",
            "plan": plan,
            "message": (
                "Backup and restore plan generated only"
                if dry_run
                else "Backup apply stub executed; archive/restore integration pending"
            ),
        }
