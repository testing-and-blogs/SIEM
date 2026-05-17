from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.encoders import jsonable_encoder
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import get_actor, get_principal_or_system
from app.api.utils import pagination_params
from app.db.session import get_db
from app.models.application import Application
from app.models.environment import Environment
from app.schemas.application import ApplicationCreate, ApplicationOut, ApplicationUpdate
from app.schemas.environment import EnvironmentCreate, EnvironmentOut
from app.services.audit import record_audit_event
from app.services.provisioning import (
    enqueue_backup_sync_for_environment,
    enqueue_grafana_sync_for_environment,
    enqueue_hardening_sync_for_environment,
    enqueue_observability_sync_for_environment,
    enqueue_release_candidate_sync_for_environment,
    enqueue_wazuh_sync_for_environment,
)

router = APIRouter(tags=["applications"])


@router.get("/api/applications")
def list_applications(
    pager: tuple[int, int] = Depends(pagination_params),
    db: Session = Depends(get_db),
):
    page, page_size = pager
    total = db.scalar(select(func.count()).select_from(Application)) or 0
    offset = (page - 1) * page_size

    items = (
        db.execute(select(Application).order_by(Application.created_at.desc()).offset(offset).limit(page_size))
        .scalars()
        .all()
    )
    return {
        "page": page,
        "page_size": page_size,
        "total": total,
        "items": [ApplicationOut.model_validate(item).model_dump(mode="json") for item in items],
    }


@router.post("/api/applications", response_model=ApplicationOut, status_code=status.HTTP_201_CREATED)
def create_application(
    payload: ApplicationCreate,
    db: Session = Depends(get_db),
    principal: dict = Depends(get_principal_or_system),
):
    app = Application(**payload.model_dump())
    db.add(app)
    try:
        db.flush()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Application slug already exists") from exc

    record_audit_event(
        db,
        actor=get_actor(principal),
        action="application.create",
        resource_type="application",
        resource_id=str(app.id),
        after=jsonable_encoder(ApplicationOut.model_validate(app)),
    )
    db.commit()
    db.refresh(app)
    return app


@router.get("/api/applications/{application_id}", response_model=ApplicationOut)
def get_application(application_id: uuid.UUID, db: Session = Depends(get_db)):
    app = db.get(Application, application_id)
    if app is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")
    return app


@router.patch("/api/applications/{application_id}", response_model=ApplicationOut)
def update_application(
    application_id: uuid.UUID,
    payload: ApplicationUpdate,
    db: Session = Depends(get_db),
    principal: dict = Depends(get_principal_or_system),
):
    app = db.get(Application, application_id)
    if app is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")

    before = jsonable_encoder(ApplicationOut.model_validate(app))
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(app, field, value)

    try:
        db.flush()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Application slug already exists") from exc

    record_audit_event(
        db,
        actor=get_actor(principal),
        action="application.update",
        resource_type="application",
        resource_id=str(app.id),
        before=before,
        after=jsonable_encoder(ApplicationOut.model_validate(app)),
    )
    db.commit()
    db.refresh(app)
    return app


@router.delete("/api/applications/{application_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_application(
    application_id: uuid.UUID,
    db: Session = Depends(get_db),
    principal: dict = Depends(get_principal_or_system),
):
    app = db.get(Application, application_id)
    if app is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")

    before = jsonable_encoder(ApplicationOut.model_validate(app))
    resource_id = str(app.id)
    db.delete(app)
    record_audit_event(
        db,
        actor=get_actor(principal),
        action="application.delete",
        resource_type="application",
        resource_id=resource_id,
        before=before,
    )
    db.commit()
    return None


@router.get("/api/applications/{application_id}/environments")
def list_application_environments(
    application_id: uuid.UUID,
    pager: tuple[int, int] = Depends(pagination_params),
    db: Session = Depends(get_db),
):
    application = db.get(Application, application_id)
    if application is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")

    page, page_size = pager
    total = db.scalar(
        select(func.count()).select_from(Environment).where(Environment.application_id == application_id)
    ) or 0
    offset = (page - 1) * page_size
    items = (
        db.execute(
            select(Environment)
            .where(Environment.application_id == application_id)
            .order_by(Environment.created_at.desc())
            .offset(offset)
            .limit(page_size)
        )
        .scalars()
        .all()
    )
    return {
        "page": page,
        "page_size": page_size,
        "total": total,
        "items": [EnvironmentOut.model_validate(item).model_dump(mode="json") for item in items],
    }


@router.post(
    "/api/applications/{application_id}/environments",
    response_model=EnvironmentOut,
    status_code=status.HTTP_201_CREATED,
)
def create_environment_for_application(
    application_id: uuid.UUID,
    payload: EnvironmentCreate,
    db: Session = Depends(get_db),
    principal: dict = Depends(get_principal_or_system),
):
    application = db.get(Application, application_id)
    if application is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")

    env = Environment(application_id=application_id, **payload.model_dump())
    db.add(env)
    try:
        db.flush()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Environment name already exists for this application",
        ) from exc

    provisioning_notes: list[str] = []
    try:
        provisioning_task, provisioning_created = enqueue_grafana_sync_for_environment(
            db,
            application_id=application_id,
            environment_id=env.id,
            dry_run=True,
            force=False,
        )
        provisioning_notes.append(
            f"grafana task {provisioning_task.id} created"
            if provisioning_created
            else f"grafana task {provisioning_task.id} reused"
        )
    except Exception as exc:
        provisioning_notes.append(f"grafana task enqueue failed: {exc}")

    try:
        observability_task, observability_created = enqueue_observability_sync_for_environment(
            db,
            application_id=application_id,
            environment_id=env.id,
            dry_run=True,
            force=False,
        )
        provisioning_notes.append(
            f"observability task {observability_task.id} created"
            if observability_created
            else f"observability task {observability_task.id} reused"
        )
    except Exception as exc:
        provisioning_notes.append(f"observability task enqueue failed: {exc}")

    try:
        wazuh_task, wazuh_created = enqueue_wazuh_sync_for_environment(
            db,
            application_id=application_id,
            environment_id=env.id,
            dry_run=True,
            force=False,
        )
        provisioning_notes.append(
            f"wazuh task {wazuh_task.id} created"
            if wazuh_created
            else f"wazuh task {wazuh_task.id} reused"
        )
    except Exception as exc:
        provisioning_notes.append(f"wazuh task enqueue failed: {exc}")

    try:
        backup_task, backup_created = enqueue_backup_sync_for_environment(
            db,
            application_id=application_id,
            environment_id=env.id,
            dry_run=True,
            force=False,
        )
        provisioning_notes.append(
            f"backup task {backup_task.id} created"
            if backup_created
            else f"backup task {backup_task.id} reused"
        )
    except Exception as exc:
        provisioning_notes.append(f"backup task enqueue failed: {exc}")

    try:
        hardening_task, hardening_created = enqueue_hardening_sync_for_environment(
            db,
            application_id=application_id,
            environment_id=env.id,
            dry_run=True,
            force=False,
        )
        provisioning_notes.append(
            f"hardening task {hardening_task.id} created"
            if hardening_created
            else f"hardening task {hardening_task.id} reused"
        )
    except Exception as exc:
        provisioning_notes.append(f"hardening task enqueue failed: {exc}")

    try:
        release_task, release_created = enqueue_release_candidate_sync_for_environment(
            db,
            application_id=application_id,
            environment_id=env.id,
            dry_run=True,
            force=False,
        )
        provisioning_notes.append(
            f"release task {release_task.id} created"
            if release_created
            else f"release task {release_task.id} reused"
        )
    except Exception as exc:
        provisioning_notes.append(f"release task enqueue failed: {exc}")

    record_audit_event(
        db,
        actor=get_actor(principal),
        action="environment.create",
        resource_type="environment",
        resource_id=str(env.id),
        after=jsonable_encoder(EnvironmentOut.model_validate(env)),
        message="; ".join(provisioning_notes) if provisioning_notes else None,
    )
    db.commit()
    db.refresh(env)
    return env
