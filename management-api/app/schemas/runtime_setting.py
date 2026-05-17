from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class RuntimeSettingItem(BaseModel):
    key: str = Field(min_length=1, max_length=120)
    value: Any = None
    description: str | None = None


class RuntimeSettingsPatch(BaseModel):
    items: list[RuntimeSettingItem] = Field(default_factory=list)


class RuntimeSettingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    key: str
    value: Any = None
    description: str | None
    created_at: datetime
    updated_at: datetime
