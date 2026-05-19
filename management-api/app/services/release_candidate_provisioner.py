from __future__ import annotations

import json
import os
from typing import Any

from app.core.config import get_settings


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

    def _evaluate_gate(self, *, plan: dict[str, Any], payload: dict[str, Any]) -> dict[str, Any]:
        gate_profile = str(plan.get("gate_profile", "strict"))
        status_snapshot = dict(payload.get("provisioning_status_snapshot", {}))
        required_targets = ["grafana", "observability", "wazuh", "backup", "hardening"]

        blocking_reasons: list[str] = []
        for target in required_targets:
            target_data = dict(status_snapshot.get(target, {}))
            target_status = str(target_data.get("status", "missing"))
            succeeded_count = int(target_data.get("succeeded_count", 0))
            failed_count = int(target_data.get("failed_count", 0))
            if succeeded_count < 1:
                blocking_reasons.append(f"{target} has no succeeded provisioning task")
            if failed_count > 0:
                blocking_reasons.append(f"{target} has {failed_count} failed provisioning task(s)")
            if target_status == "missing":
                blocking_reasons.append(f"{target} has no provisioning history in scope")

        decision = "pass"
        if gate_profile == "strict" and blocking_reasons:
            decision = "fail"

        return {
            "profile": gate_profile,
            "required_targets": required_targets,
            "blocking_reasons": blocking_reasons,
            "decision": decision,
        }

    def _build_artifacts(self, *, plan: dict[str, Any], gate: dict[str, Any], payload: dict[str, Any]) -> dict[str, str]:
        scope = dict(plan.get("scope", {}))
        status_snapshot = dict(payload.get("provisioning_status_snapshot", {}))
        checklist_lines = [
            f"# Release Candidate Checklist - {scope.get('release_tag', 'v0.11-rc1')}",
            "",
            f"- Application: {scope.get('application', '')}",
            f"- Environment: {scope.get('environment', '')}",
            f"- Gate profile: {gate.get('profile', 'strict')}",
            f"- Gate decision: {gate.get('decision', 'fail')}",
            "",
            "## Required Target Status",
        ]
        for target in gate.get("required_targets", []):
            target_data = dict(status_snapshot.get(target, {}))
            target_status = target_data.get("status", "missing")
            succeeded_count = int(target_data.get("succeeded_count", 0))
            failed_count = int(target_data.get("failed_count", 0))
            mark = "x" if succeeded_count > 0 and failed_count == 0 else " "
            checklist_lines.append(
                f"- [{mark}] {target}: {target_status} "
                f"(succeeded={succeeded_count}, failed={failed_count})"
            )

        checklist_lines.append("")
        checklist_lines.append("## Blocking Reasons")
        reasons = gate.get("blocking_reasons", [])
        if reasons:
            checklist_lines.extend([f"- {reason}" for reason in reasons])
        else:
            checklist_lines.append("- none")

        summary_json = json.dumps(
            {
                "scope": scope,
                "gate": gate,
                "inventory": plan.get("inventory", {}),
                "provisioning_status_snapshot": status_snapshot,
            },
            indent=2,
            sort_keys=True,
        )
        validation_lines = [
            f"release_tag={scope.get('release_tag', 'v0.11-rc1')}",
            f"gate_profile={gate.get('profile', 'strict')}",
            f"gate_decision={gate.get('decision', 'fail')}",
            f"blocking_reasons_count={len(reasons)}",
        ]
        return {
            "release-candidate-checklist.md": "\n".join(checklist_lines).strip() + "\n",
            "provisioning-task-summary.json": summary_json + "\n",
            "smoke-validation-output.txt": "\n".join(validation_lines) + "\n",
        }

    def run(self, payload: dict[str, Any]) -> dict[str, Any]:
        settings = get_settings()
        dry_run = bool(payload.get("dry_run", True))
        plan = self.build_plan(payload)
        gate = self._evaluate_gate(plan=plan, payload=payload)
        artifacts = self._build_artifacts(plan=plan, gate=gate, payload=payload)

        if dry_run:
            return {
                "mode": "dry_run",
                "plan": plan,
                "release_gate": gate,
                "artifacts": artifacts,
                "message": "Release candidate plan generated only",
            }

        try:
            # Persist artifacts to disk
            release_dir = os.path.join(
                settings.release_artifacts_path,
                f"{plan['scope']['application']}-{plan['scope']['environment']}-{plan['scope']['release_tag']}",
            )
            os.makedirs(release_dir, exist_ok=True)

            persisted_paths = {}
            for filename, content in artifacts.items():
                file_path = os.path.join(release_dir, filename)
                with open(file_path, "w") as f:
                    f.write(content)
                persisted_paths[filename] = file_path

            return {
                "mode": "apply",
                "plan": plan,
                "release_gate": gate,
                "artifacts": artifacts,
                "persisted_paths": persisted_paths,
                "message": "Release candidate apply flow executed with gate evaluation and artifact generation",
            }
        except Exception as exc:
            return {
                "mode": "apply",
                "plan": plan,
                "release_gate": gate,
                "status": "failed",
                "error": str(exc),
                "message": f"Release candidate apply failed: {str(exc)}",
            }
