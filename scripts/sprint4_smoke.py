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

    update_app = client.patch(f"/api/applications/{application_id}", json={"name": "HRMS Platform"})
    expect_status(update_app, 200, "update application")

    update_env = client.patch(f"/api/environments/{environment_id}", json={"retention_override": "14d"})
    expect_status(update_env, 200, "update environment")

    update_rb = client.patch(f"/api/role-bindings/{role_binding_id}", json={"role": "application-admin"})
    expect_status(update_rb, 200, "update role binding")

    delete_rb = client.delete(f"/api/role-bindings/{role_binding_id}")
    expect_status(delete_rb, 204, "delete role binding")

    delete_env = client.delete(f"/api/environments/{environment_id}")
    expect_status(delete_env, 204, "delete environment")

    delete_app = client.delete(f"/api/applications/{application_id}")
    expect_status(delete_app, 204, "delete application")

    db = SessionLocal()
    try:
        event_count = db.query(AuditEvent).count()
    finally:
        db.close()

    if event_count < 9:
        fail(f"Expected at least 9 audit events, found {event_count}")

    print("[PASS] Sprint 4 CRUD + audit smoke checks succeeded")


if __name__ == "__main__":
    main()
