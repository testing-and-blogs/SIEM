from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ApplicationCreate(BaseModel):
    slug: str = Field(min_length=2, max_length=120)
    name: str = Field(min_length=2, max_length=200)
    owner: str | None = Field(default=None, max_length=200)
    status: str = Field(default="active", max_length=50)


class ApplicationUpdate(BaseModel):
    slug: str | None = Field(default=None, min_length=2, max_length=120)
    name: str | None = Field(default=None, min_length=2, max_length=200)
    owner: str | None = Field(default=None, max_length=200)
    status: str | None = Field(default=None, max_length=50)


class ApplicationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    slug: str
    name: str
    owner: str | None
    status: str
    created_at: datetime
    updated_at: datetime
