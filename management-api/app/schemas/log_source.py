from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class LogSourceCreate(BaseModel):
    application_id: uuid.UUID
    environment_id: uuid.UUID
    source_type: str = Field(min_length=1, max_length=60)
    path_or_selector: str = Field(min_length=1, max_length=500)
    labels: dict[str, Any] | None = None
    enabled: bool = True


class LogSourceUpdate(BaseModel):
    application_id: uuid.UUID | None = None
    environment_id: uuid.UUID | None = None
    source_type: str | None = Field(default=None, min_length=1, max_length=60)
    path_or_selector: str | None = Field(default=None, min_length=1, max_length=500)
    labels: dict[str, Any] | None = None
    enabled: bool | None = None


class LogSourceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    application_id: uuid.UUID
    environment_id: uuid.UUID
    source_type: str
    path_or_selector: str
    labels: dict | None
    enabled: bool
    created_at: datetime
    updated_at: datetime
