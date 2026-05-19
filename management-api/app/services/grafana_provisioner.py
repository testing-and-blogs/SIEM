from __future__ import annotations

from typing import Any

import httpx

from app.core.config import get_settings


class GrafanaProvisioner:
    """
    Grafana provisioner for teams, folders, and permissions.
    """

    def __init__(self):
        settings = get_settings()
        self.base_url = settings.grafana_url
        self.auth = (settings.grafana_admin_user, settings.grafana_admin_password)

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

    def _ensure_team(self, client: httpx.Client, team_name: str) -> int:
        resp = client.get(f"{self.base_url}/api/teams/search", params={"name": team_name})
        resp.raise_for_status()
        teams = resp.json().get("teams", [])
        for t in teams:
            if t["name"] == team_name:
                return t["id"]

        resp = client.post(f"{self.base_url}/api/teams", json={"name": team_name})
        resp.raise_for_status()
        return resp.json()["teamId"]

    def _ensure_folder(self, client: httpx.Client, folder_title: str) -> str:
        resp = client.get(f"{self.base_url}/api/folders")
        resp.raise_for_status()
        folders = resp.json()
        for f in folders:
            if f["title"] == folder_title:
                return f["uid"]

        resp = client.post(f"{self.base_url}/api/folders", json={"title": folder_title})
        resp.raise_for_status()
        return resp.json()["uid"]

    def _apply_permissions(self, client: httpx.Client, folder_uid: str, permissions_plan: dict[str, str]):
        # Get all teams to map names to IDs
        resp = client.get(f"{self.base_url}/api/teams/search", params={"perpage": 1000})
        resp.raise_for_status()
        team_map = {t["name"]: t["id"] for t in resp.json().get("teams", [])}

        items = []
        for team_name, role in permissions_plan.items():
            if team_name in team_map:
                permission_level = 1 if role == "View" else 2 if role == "Edit" else 4  # 1:View, 2:Edit, 4:Admin
                items.append({"teamId": team_map[team_name], "permission": permission_level})

        if items:
            resp = client.post(f"{self.base_url}/api/folders/{folder_uid}/permissions", json={"items": items})
            resp.raise_for_status()

    def run(self, payload: dict[str, Any]) -> dict[str, Any]:
        application_slug = str(payload.get("application_slug", "")).strip()
        environment_name = str(payload.get("environment_name", "")).strip()
        dry_run = bool(payload.get("dry_run", True))

        if not application_slug or not environment_name:
            raise ValueError("application_slug and environment_name are required for grafana provisioning")

        plan = self.build_plan(application_slug=application_slug, environment_name=environment_name)

        if dry_run:
            return {
                "mode": "dry_run",
                "plan": plan,
                "message": "Grafana provisioning plan generated only",
            }

        try:
            with httpx.Client(auth=self.auth) as client:
                # 1. Ensure teams exist
                for team_name in plan["teams"]:
                    self._ensure_team(client, team_name)

                # 2. Ensure folder exists
                folder_uid = self._ensure_folder(client, plan["folder"])

                # 3. Apply permissions
                # Note: We also need to ensure platform teams exist if we want to map them
                platform_teams = ["team-platform-super-admins", "team-platform-monitoring-admins"]
                for pt in platform_teams:
                    self._ensure_team(client, pt)

                self._apply_permissions(client, folder_uid, plan["permissions"])

            return {
                "mode": "apply",
                "plan": plan,
                "message": "Grafana provisioning successfully applied",
            }
        except Exception as exc:
            return {
                "mode": "apply",
                "plan": plan,
                "status": "failed",
                "error": str(exc),
                "message": f"Grafana provisioning failed: {str(exc)}",
            }
