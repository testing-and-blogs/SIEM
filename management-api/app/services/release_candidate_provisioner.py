from __future__ import annotations

from typing import Any


class ReleaseCandidateProvisioner:
    """
    Sprint 11 starter provisioner.

    Produces a deterministic end-to-end release candidate plan. Later steps
    will execute checks against real services and produce signed artifacts.
    """

    def build_plan(self, payload: dict[str, Any]) -> dict[str, Any]:
        application_slug = str(payload.get("application_slug", "")).strip()
        environment_name = str(payload.get("environment_name", "")).strip()
        runtime_settings = dict(payload.get("runtime_settings", {}))

        if not application_slug or not environment_name:
            raise ValueError("application_slug and environment_name are required for release candidate provisioning")

        counts = {
            "role_bindings": int(payload.get("role_bindings_count", 0)),
            "log_sources": int(payload.get("log_sources_count", 0)),
            "metric_targets": int(payload.get("metric_targets_count", 0)),
        }
        release_tag = str(runtime_settings.get("release_candidate_tag", "v0.11-rc1"))
        gate_profile = str(runtime_settings.get("release_gate_profile", "strict"))

        return {
            "scope": {
                "application": application_slug,
                "environment": environment_name,
                "release_tag": release_tag,
            },
            "gate_profile": gate_profile,
            "inventory": counts,
            "end_to_end_checks": [
                "sso login path for management ui and grafana",
                "rbac scope for application admins, developers, viewers, security analysts",
                "application onboarding create/update/delete flow",
                "grafana/observability/wazuh/backup/hardening provisioning task success",
                "logs and metrics data-path readiness",
                "backup and restore validation checklist completion",
                "restart persistence verification",
            ],
            "release_artifacts": [
                "release-candidate-checklist.md",
                "provisioning-task-summary.json",
                "smoke-validation-output.txt",
            ],
            "exit_criteria": [
                "all critical checks passed",
                "no failed provisioning tasks for in-scope systems",
                "known risks documented with owner and mitigation",
            ],
        }

    def run(self, payload: dict[str, Any]) -> dict[str, Any]:
        dry_run = bool(payload.get("dry_run", True))
        plan = self.build_plan(payload)
        return {
            "mode": "dry_run" if dry_run else "apply_stub",
            "plan": plan,
            "message": (
                "Release candidate plan generated only"
                if dry_run
                else "Release candidate apply stub executed; full e2e orchestration pending"
            ),
        }
