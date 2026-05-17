from __future__ import annotations

import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class RoleBindingCreate(BaseModel):
    principal_type: Literal["user", "group"]
    principal_ref: str = Field(min_length=1, max_length=255)
    role: str = Field(min_length=1, max_length=80)
    application_id: uuid.UUID | None = None
    environment_id: uuid.UUID | None = None


class RoleBindingUpdate(BaseModel):
    principal_type: Literal["user", "group"] | None = None
    principal_ref: str | None = Field(default=None, min_length=1, max_length=255)
    role: str | None = Field(default=None, min_length=1, max_length=80)
    application_id: uuid.UUID | None = None
    environment_id: uuid.UUID | None = None


class RoleBindingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    principal_type: str
    principal_ref: str
    role: str
    application_id: uuid.UUID | None
    environment_id: uuid.UUID | None
    created_by: str | None
    created_at: datetime
    updated_at: datetime
