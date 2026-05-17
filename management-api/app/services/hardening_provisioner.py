from __future__ import annotations

from typing import Any


class ProductionHardeningProvisioner:
    """
    Sprint 10 starter provisioner.

    Produces a deterministic production-hardening plan. A later step will
    integrate actual host checks and service-level apply/reconcile actions.
    """

    def build_plan(self, payload: dict[str, Any]) -> dict[str, Any]:
        application_slug = str(payload.get("application_slug", "")).strip()
        environment_name = str(payload.get("environment_name", "")).strip()
        runtime_settings = dict(payload.get("runtime_settings", {}))

        if not application_slug or not environment_name:
            raise ValueError("application_slug and environment_name are required for hardening provisioning")

        access_mode = runtime_settings.get("access_mode", "private_lan")
        tls_mode = runtime_settings.get("tls_mode", "self_signed")
        resource_profile = runtime_settings.get("resource_profile", "balanced")
        readiness_profile = runtime_settings.get("readiness_profile", "strict")

        return {
            "scope": {
                "application": application_slug,
                "environment": environment_name,
            },
            "network_and_tls": {
                "access_mode": access_mode,
                "tls_mode": tls_mode,
                "notes": [
                    "Only nginx should be externally reachable.",
                    "Internal service endpoints remain private.",
                ],
            },
            "host_hardening_checklist": [
                "non-root container users where available",
                "least-privilege service credentials",
                "minimal open ports and firewall allowlist",
                "disk and memory pressure alert thresholds",
                "backup encryption password configured",
            ],
            "resource_profile": {
                "selected": resource_profile,
                "targets": {
                    "management-api": {"cpu": "500m", "memory": "512Mi"},
                    "management-ui": {"cpu": "300m", "memory": "256Mi"},
                    "grafana": {"cpu": "500m", "memory": "1Gi"},
                    "loki": {"cpu": "800m", "memory": "2Gi"},
                    "prometheus": {"cpu": "800m", "memory": "2Gi"},
                    "wazuh-manager": {"cpu": "1000m", "memory": "2Gi"},
                },
            },
            "readiness_and_monitoring": {
                "profile": readiness_profile,
                "checks": [
                    "management api /api/health and /api/ready",
                    "keycloak health/ready endpoint",
                    "grafana api health endpoint",
                    "loki /ready and prometheus /-/healthy",
                    "wazuh dashboard reachable through nginx route",
                ],
            },
            "retention_controls": {
                "loki_retention": runtime_settings.get("loki_retention"),
                "prometheus_retention": runtime_settings.get("prometheus_retention"),
                "wazuh_index_retention": runtime_settings.get("wazuh_index_retention"),
                "backup_retention": runtime_settings.get("backup_retention"),
            },
        }

    def run(self, payload: dict[str, Any]) -> dict[str, Any]:
        dry_run = bool(payload.get("dry_run", True))
        plan = self.build_plan(payload)
        return {
            "mode": "dry_run" if dry_run else "apply_stub",
            "plan": plan,
            "message": (
                "Production hardening plan generated only"
                if dry_run
                else "Hardening apply stub executed; enforcement integration pending"
            ),
        }
