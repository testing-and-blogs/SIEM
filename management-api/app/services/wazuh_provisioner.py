from __future__ import annotations

from typing import Any


class WazuhProvisioner:
    """
    Sprint 8 starter provisioner.

    Builds deterministic SSO/RBAC and agent onboarding plans for Wazuh.
    A later sprint step will call real Wazuh APIs and apply/reconcile roles.
    """

    def _build_role_mapping(self, *, role_bindings: list[dict[str, Any]]) -> dict[str, list[str]]:
        mapping = {
            "wazuh_administrator": [],
            "wazuh_security_analyst_readonly": [],
            "wazuh_monitoring_observer": [],
        }

        for item in role_bindings:
            principal_ref = str(item.get("principal_ref", "")).strip()
            role = str(item.get("role", "")).strip().lower()
            if not principal_ref:
                continue
            if role in {"super-admin", "application-admin"}:
                mapping["wazuh_administrator"].append(principal_ref)
            elif role == "security-analyst":
                mapping["wazuh_security_analyst_readonly"].append(principal_ref)
            elif role in {"monitoring-admin", "developer", "viewer"}:
                mapping["wazuh_monitoring_observer"].append(principal_ref)

        for key in mapping:
            mapping[key] = sorted(set(mapping[key]))
        return mapping

    def build_plan(self, payload: dict[str, Any]) -> dict[str, Any]:
        application_slug = str(payload.get("application_slug", "")).strip()
        environment_name = str(payload.get("environment_name", "")).strip()
        role_bindings = list(payload.get("role_bindings", []))
        runtime_settings = dict(payload.get("runtime_settings", {}))

        if not application_slug or not environment_name:
            raise ValueError("application_slug and environment_name are required for wazuh provisioning")

        role_mapping = self._build_role_mapping(role_bindings=role_bindings)
        agent_group = f"{application_slug}-{environment_name}"
        return {
            "sso": {
                "oidc_client_id": "wazuh",
                "expected_realm": "siem-platform",
                "group_claim": "groups",
                "app_scope_group_prefix": f"/apps/{application_slug}/{environment_name}",
            },
            "rbac": {
                "deny_by_default": True,
                "mapping": role_mapping,
                "notes": [
                    "Application roles do not receive global SIEM access by default.",
                    "Security analysts are mapped to read-focused investigation access.",
                ],
            },
            "agent_onboarding": {
                "group": agent_group,
                "labels": {
                    "application": application_slug,
                    "environment": environment_name,
                },
                "profile_stub": f"wazuh-agent-{agent_group}",
            },
            "retention": {
                "wazuh_index_retention": runtime_settings.get("wazuh_index_retention"),
            },
        }

    def run(self, payload: dict[str, Any]) -> dict[str, Any]:
        dry_run = bool(payload.get("dry_run", True))
        plan = self.build_plan(payload)
        return {
            "mode": "dry_run" if dry_run else "apply_stub",
            "plan": plan,
            "message": (
                "Wazuh provisioning plan generated only"
                if dry_run
                else "Wazuh apply stub executed; API integration pending"
            ),
        }
