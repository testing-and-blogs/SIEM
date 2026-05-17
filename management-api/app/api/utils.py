from __future__ import annotations

import uuid

from fastapi import Query
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.application import Application
from app.models.environment import Environment


def pagination_params(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=200),
) -> tuple[int, int]:
    return page, page_size


def validate_application_environment_scope(
    db: Session,
    *,
    application_id: uuid.UUID | None,
    environment_id: uuid.UUID | None,
) -> None:
    app_obj = None
    env_obj = None

    if application_id is not None:
        app_obj = db.get(Application, application_id)
        if app_obj is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="application_id does not exist")

    if environment_id is not None:
        env_obj = db.get(Environment, environment_id)
        if env_obj is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="environment_id does not exist")

    if app_obj is not None and env_obj is not None and env_obj.application_id != app_obj.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="environment_id is not under the provided application_id",
        )
