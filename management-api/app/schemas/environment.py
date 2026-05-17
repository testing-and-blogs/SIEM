from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class EnvironmentCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    status: str = Field(default="active", max_length=50)
    retention_override: str | None = Field(default=None, max_length=50)


class EnvironmentUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    status: str | None = Field(default=None, max_length=50)
    retention_override: str | None = Field(default=None, max_length=50)


class EnvironmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    application_id: uuid.UUID
    name: str
    status: str
    retention_override: str | None
    created_at: datetime
    updated_at: datetime
