from __future__ import annotations

import os
import sqlite3
import sys
from pathlib import Path

from fastapi.testclient import TestClient


def fail(message: str) -> None:
    print(f"[FAIL] {message}")
    raise SystemExit(1)


def check_migration_artifacts(sqlite_path: Path) -> None:
    if not sqlite_path.exists():
        fail(f"Expected SQLite DB at {sqlite_path} after migration run")

    connection = sqlite3.connect(sqlite_path)
    try:
        cursor = connection.cursor()
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name IN ('applications', 'audit_events', 'role_bindings', 'environments')"
        )
        tables = {row[0] for row in cursor.fetchall()}
    finally:
        connection.close()

    required = {"applications", "audit_events", "role_bindings", "environments"}
    missing = required - tables
    if missing:
        fail(f"Missing migrated tables: {sorted(missing)}")


def run_api_smoke_checks() -> None:
    from app.main import app

    client = TestClient(app)

    health_response = client.get("/api/health")
    if health_response.status_code != 200:
        fail(f"/api/health expected 200, got {health_response.status_code}")

    ready_response = client.get("/api/ready")
    if ready_response.status_code != 200:
        fail(f"/api/ready expected 200, got {ready_response.status_code}, body={ready_response.text}")

    me_response = client.get("/api/me")
    if me_response.status_code != 401:
        fail(f"/api/me expected 401 without token, got {me_response.status_code}")

    print("[PASS] /api/health == 200")
    print("[PASS] /api/ready == 200")
    print("[PASS] /api/me == 401 when token missing")


def main() -> None:
    repo_root = Path(__file__).resolve().parents[1]
    sqlite_path = repo_root / "management-api" / "smoke_test.db"
    check_migration_artifacts(sqlite_path)

    management_api_path = repo_root / "management-api"
    if str(management_api_path) not in sys.path:
        sys.path.insert(0, str(management_api_path))

    run_api_smoke_checks()
    print("[PASS] Sprint 3 acceptance smoke checks succeeded")


if __name__ == "__main__":
    main()
