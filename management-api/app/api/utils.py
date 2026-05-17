from __future__ import annotations

from fastapi import Query


def pagination_params(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=200),
) -> tuple[int, int]:
    return page, page_size
