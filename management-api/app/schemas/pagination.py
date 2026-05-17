from typing import Any

from pydantic import BaseModel, Field


class PaginatedResponse(BaseModel):
    page: int = Field(ge=1)
    page_size: int = Field(ge=1)
    total: int = Field(ge=0)
    items: list[Any]
