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
from app.models.metric_target import MetricTarget
from app.schemas.metric_target import MetricTargetCreate, MetricTargetOut, MetricTargetUpdate
from app.services.audit import record_audit_event
from app.services.provisioning import enqueue_observability_sync_for_environment

router = APIRouter(tags=["metric-targets"])


@router.get("/api/metric-targets")
def list_metric_targets(
    pager: tuple[int, int] = Depends(pagination_params),
    application_id: uuid.UUID | None = Query(default=None),
    environment_id: uuid.UUID | None = Query(default=None),
    enabled: bool | None = Query(default=None),
    db: Session = Depends(get_db),
):
    page, page_size = pager
    filters = []
    if application_id is not None:
        filters.append(MetricTarget.application_id == application_id)
    if environment_id is not None:
        filters.append(MetricTarget.environment_id == environment_id)
    if enabled is not None:
        filters.append(MetricTarget.enabled == enabled)

    total = db.scalar(select(func.count()).select_from(MetricTarget).where(*filters)) or 0
    offset = (page - 1) * page_size
    items = (
        db.execute(
            select(MetricTarget).where(*filters).order_by(MetricTarget.created_at.desc()).offset(offset).limit(page_size)
        )
        .scalars()
        .all()
    )
    return {
        "page": page,
        "page_size": page_size,
        "total": total,
        "items": [MetricTargetOut.model_validate(item).model_dump(mode="json") for item in items],
    }


@router.post("/api/metric-targets", response_model=MetricTargetOut, status_code=status.HTTP_201_CREATED)
def create_metric_target(
    payload: MetricTargetCreate,
    db: Session = Depends(get_db),
    principal: dict = Depends(get_principal_or_system),
):
    data = payload.model_dump()
    validate_application_environment_scope(
        db,
        application_id=data["application_id"],
        environment_id=data["environment_id"],
    )
    target = MetricTarget(**data)
    db.add(target)
    try:
        db.flush()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unable to create metric target") from exc

    provisioning_note = None
    try:
        task, created = enqueue_observability_sync_for_environment(
            db,
            application_id=target.application_id,
            environment_id=target.environment_id,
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
        action="metric-target.create",
        resource_type="metric_target",
        resource_id=str(target.id),
        after=jsonable_encoder(MetricTargetOut.model_validate(target)),
        message=provisioning_note,
    )
    db.commit()
    db.refresh(target)
    return target


@router.get("/api/metric-targets/{metric_target_id}", response_model=MetricTargetOut)
def get_metric_target(metric_target_id: uuid.UUID, db: Session = Depends(get_db)):
    target = db.get(MetricTarget, metric_target_id)
    if target is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Metric target not found")
    return target


@router.patch("/api/metric-targets/{metric_target_id}", response_model=MetricTargetOut)
def update_metric_target(
    metric_target_id: uuid.UUID,
    payload: MetricTargetUpdate,
    db: Session = Depends(get_db),
    principal: dict = Depends(get_principal_or_system),
):
    target = db.get(MetricTarget, metric_target_id)
    if target is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Metric target not found")

    before = jsonable_encoder(MetricTargetOut.model_validate(target))
    update_data = payload.model_dump(exclude_unset=True)

    new_app_id = update_data.get("application_id", target.application_id)
    new_env_id = update_data.get("environment_id", target.environment_id)
    validate_application_environment_scope(
        db,
        application_id=new_app_id,
        environment_id=new_env_id,
    )

    for field, value in update_data.items():
        setattr(target, field, value)

    try:
        db.flush()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unable to update metric target") from exc

    provisioning_note = None
    try:
        task, created = enqueue_observability_sync_for_environment(
            db,
            application_id=target.application_id,
            environment_id=target.environment_id,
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
        action="metric-target.update",
        resource_type="metric_target",
        resource_id=str(target.id),
        before=before,
        after=jsonable_encoder(MetricTargetOut.model_validate(target)),
        message=provisioning_note,
    )
    db.commit()
    db.refresh(target)
    return target


@router.delete("/api/metric-targets/{metric_target_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_metric_target(
    metric_target_id: uuid.UUID,
    db: Session = Depends(get_db),
    principal: dict = Depends(get_principal_or_system),
):
    target = db.get(MetricTarget, metric_target_id)
    if target is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Metric target not found")

    before = jsonable_encoder(MetricTargetOut.model_validate(target))
    provisioning_note = None
    application_id = target.application_id
    environment_id = target.environment_id
    db.delete(target)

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
        action="metric-target.delete",
        resource_type="metric_target",
        resource_id=str(metric_target_id),
        before=before,
        message=provisioning_note,
    )
    db.commit()
    return None
