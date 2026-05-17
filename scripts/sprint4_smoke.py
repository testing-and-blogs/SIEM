from __future__ import annotations

import os
import sys
from pathlib import Path

from fastapi.testclient import TestClient


def fail(message: str) -> None:
    print(f"[FAIL] {message}")
    raise SystemExit(1)


def expect_status(response, expected: int, name: str) -> None:
    if response.status_code != expected:
        fail(f"{name}: expected {expected}, got {response.status_code}, body={response.text}")


def main() -> None:
    repo_root = Path(__file__).resolve().parents[1]
    management_api_dir = repo_root / "management-api"
    db_path = management_api_dir / "smoke_test.db"

    if db_path.exists():
        db_path.unlink()

    db_url = f"sqlite+pysqlite:///{str(db_path).replace('\\', '/')}"
    os.environ["MANAGEMENT_DATABASE_URL"] = db_url
    os.environ["AUTH_ENABLED"] = "false"

    os.chdir(management_api_dir)
    from alembic.config import main as alembic_main

    alembic_main(argv=["-c", "alembic.ini", "upgrade", "head"])

    if str(management_api_dir) not in sys.path:
        sys.path.insert(0, str(management_api_dir))

    from app.db.session import SessionLocal
    from app.main import app
    from app.models.audit_event import AuditEvent

    client = TestClient(app)

    create_app = client.post(
        "/api/applications",
        json={"slug": "hrms", "name": "HRMS", "owner": "ops-team", "status": "active"},
    )
    expect_status(create_app, 201, "create application")
    application_id = create_app.json()["id"]

    create_env = client.post(
        f"/api/applications/{application_id}/environments",
        json={"name": "dev", "status": "active"},
    )
    expect_status(create_env, 201, "create environment")
    environment_id = create_env.json()["id"]

    run_provisioning = client.post(
        "/api/provisioning/run",
        json={
            "target_system": "grafana",
            "task_type": "grafana_sync",
            "application_id": application_id,
            "environment_id": environment_id,
            "dry_run": True,
            "execute_now": True,
        },
    )
    expect_status(run_provisioning, 202, "run provisioning")
    provisioning_task = run_provisioning.json().get("task", {})
    if provisioning_task.get("status") != "succeeded":
        fail(f"Expected provisioning task succeeded, found {provisioning_task.get('status')}")

    create_rb = client.post(
        "/api/role-bindings",
        json={
            "principal_type": "group",
            "principal_ref": "/apps/hrms/dev/developers",
            "role": "developer",
            "application_id": application_id,
            "environment_id": environment_id,
        },
    )
    expect_status(create_rb, 201, "create role binding")
    role_binding_id = create_rb.json()["id"]

    create_log_source = client.post(
        "/api/log-sources",
        json={
            "application_id": application_id,
            "environment_id": environment_id,
            "source_type": "file",
            "path_or_selector": "/var/log/hrms-api.log",
            "labels": {"service": "api", "source": "django"},
            "enabled": True,
        },
    )
    expect_status(create_log_source, 201, "create log source")
    log_source_id = create_log_source.json()["id"]

    create_metric_target = client.post(
        "/api/metric-targets",
        json={
            "application_id": application_id,
            "environment_id": environment_id,
            "job_name": "hrms-api",
            "target": "hrms-api:9100",
            "labels": {"service": "api"},
            "enabled": True,
        },
    )
    expect_status(create_metric_target, 201, "create metric target")
    metric_target_id = create_metric_target.json()["id"]

    run_observability_provisioning = client.post(
        "/api/provisioning/run",
        json={
            "target_system": "observability",
            "task_type": "observability_sync",
            "application_id": application_id,
            "environment_id": environment_id,
            "dry_run": True,
            "execute_now": True,
        },
    )
    expect_status(run_observability_provisioning, 202, "run observability provisioning")
    observability_task = run_observability_provisioning.json().get("task", {})
    if observability_task.get("status") != "succeeded":
        fail(f"Expected observability provisioning succeeded, found {observability_task.get('status')}")

    run_wazuh_provisioning = client.post(
        "/api/provisioning/run",
        json={
            "target_system": "wazuh",
            "task_type": "wazuh_sync",
            "application_id": application_id,
            "environment_id": environment_id,
            "dry_run": True,
            "execute_now": True,
        },
    )
    expect_status(run_wazuh_provisioning, 202, "run wazuh provisioning")
    wazuh_task = run_wazuh_provisioning.json().get("task", {})
    if wazuh_task.get("status") != "succeeded":
        fail(f"Expected wazuh provisioning succeeded, found {wazuh_task.get('status')}")

    run_backup_provisioning = client.post(
        "/api/provisioning/run",
        json={
            "target_system": "backup",
            "task_type": "backup_sync",
            "application_id": application_id,
            "environment_id": environment_id,
            "dry_run": True,
            "execute_now": True,
        },
    )
    expect_status(run_backup_provisioning, 202, "run backup provisioning")
    backup_task = run_backup_provisioning.json().get("task", {})
    if backup_task.get("status") != "succeeded":
        fail(f"Expected backup provisioning succeeded, found {backup_task.get('status')}")

    run_hardening_provisioning = client.post(
        "/api/provisioning/run",
        json={
            "target_system": "hardening",
            "task_type": "hardening_sync",
            "application_id": application_id,
            "environment_id": environment_id,
            "dry_run": True,
            "execute_now": True,
        },
    )
    expect_status(run_hardening_provisioning, 202, "run hardening provisioning")
    hardening_task = run_hardening_provisioning.json().get("task", {})
    if hardening_task.get("status") != "succeeded":
        fail(f"Expected hardening provisioning succeeded, found {hardening_task.get('status')}")

    run_release_provisioning = client.post(
        "/api/provisioning/run",
        json={
            "target_system": "release",
            "task_type": "release_candidate_sync",
            "application_id": application_id,
            "environment_id": environment_id,
            "dry_run": False,
            "execute_now": True,
        },
    )
    expect_status(run_release_provisioning, 202, "run release provisioning")
    release_task = run_release_provisioning.json().get("task", {})
    if release_task.get("status") != "succeeded":
        fail(f"Expected release provisioning succeeded, found {release_task.get('status')}")
    release_result = (release_task.get("payload") or {}).get("result", {})
    release_gate = release_result.get("release_gate", {})
    if release_gate.get("decision") != "pass":
        fail(
            "Expected release gate pass, found "
            f"{release_gate.get('decision')}, reasons={release_gate.get('blocking_reasons')}"
        )
    artifacts = release_result.get("artifacts", {})
    expected_artifacts = {
        "release-candidate-checklist.md",
        "provisioning-task-summary.json",
        "smoke-validation-output.txt",
    }
    if not expected_artifacts.issubset(set(artifacts.keys())):
        fail("Expected release artifacts were not generated")

    update_app = client.patch(f"/api/applications/{application_id}", json={"name": "HRMS Platform"})
    expect_status(update_app, 200, "update application")

    update_env = client.patch(f"/api/environments/{environment_id}", json={"retention_override": "14d"})
    expect_status(update_env, 200, "update environment")

    update_rb = client.patch(f"/api/role-bindings/{role_binding_id}", json={"role": "application-admin"})
    expect_status(update_rb, 200, "update role binding")

    update_log_source = client.patch(f"/api/log-sources/{log_source_id}", json={"enabled": False})
    expect_status(update_log_source, 200, "update log source")

    update_metric_target = client.patch(f"/api/metric-targets/{metric_target_id}", json={"enabled": False})
    expect_status(update_metric_target, 200, "update metric target")

    patch_runtime = client.patch(
        "/api/runtime-settings",
        json={
            "items": [
                {"key": "loki_retention", "value": "30d", "description": "Default Loki retention"},
                {"key": "prometheus_retention", "value": "15d", "description": "Default Prometheus retention"},
                {"key": "backup_retention", "value": "14d", "description": "Default backup retention"},
                {"key": "backup_schedule", "value": "daily@02:00", "description": "Default backup schedule"},
                {"key": "access_mode", "value": "private_lan", "description": "Default network access mode"},
                {"key": "resource_profile", "value": "balanced", "description": "Default resource profile"},
                {"key": "release_candidate_tag", "value": "v0.11-rc1", "description": "Default release tag"},
                {"key": "release_gate_profile", "value": "strict", "description": "Default release gate profile"},
            ]
        },
    )
    expect_status(patch_runtime, 200, "patch runtime settings")

    list_runtime = client.get("/api/runtime-settings")
    expect_status(list_runtime, 200, "get runtime settings")
    runtime_items = list_runtime.json().get("items", [])
    if len(runtime_items) < 8:
        fail(f"Expected at least 8 runtime settings, found {len(runtime_items)}")

    list_audit = client.get("/api/audit-events")
    expect_status(list_audit, 200, "list audit events")
    if list_audit.json().get("total", 0) < 10:
        fail("Expected audit events to be recorded for write operations")

    list_provisioning = client.get("/api/provisioning/tasks")
    expect_status(list_provisioning, 200, "list provisioning tasks")
    if list_provisioning.json().get("total", 0) < 6:
        fail("Expected at least six provisioning tasks")

    list_log_sources = client.get("/api/log-sources")
    expect_status(list_log_sources, 200, "list log sources")
    if list_log_sources.json().get("total", 0) < 1:
        fail("Expected at least one log source in listing")

    list_metric_targets = client.get("/api/metric-targets")
    expect_status(list_metric_targets, 200, "list metric targets")
    if list_metric_targets.json().get("total", 0) < 1:
        fail("Expected at least one metric target in listing")

    delete_rb = client.delete(f"/api/role-bindings/{role_binding_id}")
    expect_status(delete_rb, 204, "delete role binding")

    delete_log_source = client.delete(f"/api/log-sources/{log_source_id}")
    expect_status(delete_log_source, 204, "delete log source")

    delete_metric_target = client.delete(f"/api/metric-targets/{metric_target_id}")
    expect_status(delete_metric_target, 204, "delete metric target")

    delete_env = client.delete(f"/api/environments/{environment_id}")
    expect_status(delete_env, 204, "delete environment")

    delete_app = client.delete(f"/api/applications/{application_id}")
    expect_status(delete_app, 204, "delete application")

    db = SessionLocal()
    try:
        event_count = db.query(AuditEvent).count()
    finally:
        db.close()

    if event_count < 16:
        fail(f"Expected at least 16 audit events, found {event_count}")

    print("[PASS] Sprint 4/6/7/8/9/10/11 smoke checks succeeded")


if __name__ == "__main__":
    main()
