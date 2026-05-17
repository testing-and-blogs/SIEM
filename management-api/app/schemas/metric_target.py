from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class MetricTargetCreate(BaseModel):
    application_id: uuid.UUID
    environment_id: uuid.UUID
    job_name: str = Field(min_length=1, max_length=120)
    target: str = Field(min_length=1, max_length=400)
    labels: dict[str, Any] | None = None
    enabled: bool = True


class MetricTargetUpdate(BaseModel):
    application_id: uuid.UUID | None = None
    environment_id: uuid.UUID | None = None
    job_name: str | None = Field(default=None, min_length=1, max_length=120)
    target: str | None = Field(default=None, min_length=1, max_length=400)
    labels: dict[str, Any] | None = None
    enabled: bool | None = None


class MetricTargetOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    application_id: uuid.UUID
    environment_id: uuid.UUID
    job_name: str
    target: str
    labels: dict | None
    enabled: bool
    created_at: datetime
    updated_at: datetime
