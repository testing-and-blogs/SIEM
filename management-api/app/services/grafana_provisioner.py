from __future__ import annotations

from typing import Any


class GrafanaProvisioner:
    """
    Sprint 6 starter provisioner.

    This worker currently builds a deterministic provisioning plan and returns it.
    In a later step it will call Grafana APIs for teams/folders/permissions/dashboards.
    """

    def build_plan(self, *, application_slug: str, environment_name: str) -> dict[str, Any]:
        team_prefix = f"team-{application_slug}-{environment_name}"
        return {
            "folder": f"{application_slug.upper()} / {environment_name.upper()}",
            "teams": [
                f"{team_prefix}-admins",
                f"{team_prefix}-developers",
                f"{team_prefix}-viewers",
            ],
            "permissions": {
                "team-platform-super-admins": "Admin",
                "team-platform-monitoring-admins": "Admin",
                f"{team_prefix}-admins": "Admin",
                f"{team_prefix}-developers": "View",
                f"{team_prefix}-viewers": "View",
            },
            "dashboards_seed": ["platform-overview"],
            "datasources_expected": ["Loki", "Prometheus"],
        }

    def run(self, payload: dict[str, Any]) -> dict[str, Any]:
        application_slug = str(payload.get("application_slug", "")).strip()
        environment_name = str(payload.get("environment_name", "")).strip()
        dry_run = bool(payload.get("dry_run", True))

        if not application_slug or not environment_name:
            raise ValueError("application_slug and environment_name are required for grafana provisioning")

        plan = self.build_plan(application_slug=application_slug, environment_name=environment_name)
        return {
            "mode": "dry_run" if dry_run else "apply_stub",
            "plan": plan,
            "message": (
                "Grafana provisioning plan generated only"
                if dry_run
                else "Grafana apply stub executed; API integration pending"
            ),
        }
