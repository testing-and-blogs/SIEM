from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class ProvisioningRunRequest(BaseModel):
    target_system: Literal["grafana", "observability", "wazuh", "backup", "hardening", "release"] = "grafana"
    task_type: Literal[
        "grafana_sync",
        "observability_sync",
        "wazuh_sync",
        "backup_sync",
        "hardening_sync",
        "release_candidate_sync",
    ] = "grafana_sync"
    application_id: uuid.UUID
    environment_id: uuid.UUID
    dry_run: bool = True
    execute_now: bool = True
    force: bool = False
    metadata: dict[str, Any] = Field(default_factory=dict)


class ProvisioningTaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    task_type: str
    target_system: str
    idempotency_key: str | None
    status: str
    payload: dict[str, Any] | None
    attempt_count: int
    last_error: str | None
    created_at: datetime
    updated_at: datetime


class ProvisioningRunResponse(BaseModel):
    created: bool
    executed: bool
    task: ProvisioningTaskOut
