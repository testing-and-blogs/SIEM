from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.encoders import jsonable_encoder
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import get_actor, get_principal_or_system
from app.api.utils import pagination_params, validate_application_environment_scope
from app.db.session import get_db
from app.models.log_source import LogSource
from app.schemas.log_source import LogSourceCreate, LogSourceOut, LogSourceUpdate
from app.services.audit import record_audit_event
from app.services.provisioning import enqueue_observability_sync_for_environment

router = APIRouter(tags=["log-sources"])


@router.get("/api/log-sources")
def list_log_sources(
    pager: tuple[int, int] = Depends(pagination_params),
    application_id: uuid.UUID | None = Query(default=None),
    environment_id: uuid.UUID | None = Query(default=None),
    enabled: bool | None = Query(default=None),
    db: Session = Depends(get_db),
):
    page, page_size = pager
    filters = []
    if application_id is not None:
        filters.append(LogSource.application_id == application_id)
    if environment_id is not None:
        filters.append(LogSource.environment_id == environment_id)
    if enabled is not None:
        filters.append(LogSource.enabled == enabled)

    total = db.scalar(select(func.count()).select_from(LogSource).where(*filters)) or 0
    offset = (page - 1) * page_size
    items = (
        db.execute(
            select(LogSource).where(*filters).order_by(LogSource.created_at.desc()).offset(offset).limit(page_size)
        )
        .scalars()
        .all()
    )

    return {
        "page": page,
        "page_size": page_size,
        "total": total,
        "items": [LogSourceOut.model_validate(item).model_dump(mode="json") for item in items],
    }


@router.post("/api/log-sources", response_model=LogSourceOut, status_code=status.HTTP_201_CREATED)
def create_log_source(
    payload: LogSourceCreate,
    db: Session = Depends(get_db),
    principal: dict = Depends(get_principal_or_system),
):
    data = payload.model_dump()
    validate_application_environment_scope(
        db,
        application_id=data["application_id"],
        environment_id=data["environment_id"],
    )
    source = LogSource(**data)
    db.add(source)
    try:
        db.flush()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unable to create log source") from exc

    provisioning_note = None
    try:
        task, created = enqueue_observability_sync_for_environment(
            db,
            application_id=source.application_id,
            environment_id=source.environment_id,
            dry_run=True,
            force=False,
        )
        provisioning_note = (
            f"observability task {task.id} created"
            if created
            else f"observability task {task.id} reused"
        )
    except Exception as exc:
        provisioning_note = f"observability task enqueue failed: {exc}"

    record_audit_event(
        db,
        actor=get_actor(principal),
        action="log-source.create",
        resource_type="log_source",
        resource_id=str(source.id),
        after=jsonable_encoder(LogSourceOut.model_validate(source)),
        message=provisioning_note,
    )
    db.commit()
    db.refresh(source)
    return source


@router.get("/api/log-sources/{log_source_id}", response_model=LogSourceOut)
def get_log_source(log_source_id: uuid.UUID, db: Session = Depends(get_db)):
    source = db.get(LogSource, log_source_id)
    if source is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Log source not found")
    return source


@router.patch("/api/log-sources/{log_source_id}", response_model=LogSourceOut)
def update_log_source(
    log_source_id: uuid.UUID,
    payload: LogSourceUpdate,
    db: Session = Depends(get_db),
    principal: dict = Depends(get_principal_or_system),
):
    source = db.get(LogSource, log_source_id)
    if source is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Log source not found")

    before = jsonable_encoder(LogSourceOut.model_validate(source))
    update_data = payload.model_dump(exclude_unset=True)

    new_app_id = update_data.get("application_id", source.application_id)
    new_env_id = update_data.get("environment_id", source.environment_id)
    validate_application_environment_scope(
        db,
        application_id=new_app_id,
        environment_id=new_env_id,
    )

    for field, value in update_data.items():
        setattr(source, field, value)

    try:
        db.flush()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unable to update log source") from exc

    provisioning_note = None
    try:
        task, created = enqueue_observability_sync_for_environment(
            db,
            application_id=source.application_id,
            environment_id=source.environment_id,
            dry_run=True,
            force=False,
        )
        provisioning_note = (
            f"observability task {task.id} created"
            if created
            else f"observability task {task.id} reused"
        )
    except Exception as exc:
        provisioning_note = f"observability task enqueue failed: {exc}"

    record_audit_event(
        db,
        actor=get_actor(principal),
        action="log-source.update",
        resource_type="log_source",
        resource_id=str(source.id),
        before=before,
        after=jsonable_encoder(LogSourceOut.model_validate(source)),
        message=provisioning_note,
    )
    db.commit()
    db.refresh(source)
    return source


@router.delete("/api/log-sources/{log_source_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_log_source(
    log_source_id: uuid.UUID,
    db: Session = Depends(get_db),
    principal: dict = Depends(get_principal_or_system),
):
    source = db.get(LogSource, log_source_id)
    if source is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Log source not found")

    before = jsonable_encoder(LogSourceOut.model_validate(source))
    provisioning_note = None
    application_id = source.application_id
    environment_id = source.environment_id
    db.delete(source)

    try:
        task, created = enqueue_observability_sync_for_environment(
            db,
            application_id=application_id,
            environment_id=environment_id,
            dry_run=True,
            force=False,
        )
        provisioning_note = (
            f"observability task {task.id} created"
            if created
            else f"observability task {task.id} reused"
        )
    except Exception as exc:
        provisioning_note = f"observability task enqueue failed: {exc}"

    record_audit_event(
        db,
        actor=get_actor(principal),
        action="log-source.delete",
        resource_type="log_source",
        resource_id=str(log_source_id),
        before=before,
        message=provisioning_note,
    )
    db.commit()
    return None
