from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.encoders import jsonable_encoder
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import get_actor, get_principal_or_system
from app.api.utils import pagination_params, validate_application_environment_scope
from app.db.session import get_db
from app.models.provisioning_task import ProvisioningTask
from app.schemas.provisioning import ProvisioningRunRequest, ProvisioningRunResponse, ProvisioningTaskOut
from app.services.audit import record_audit_event
from app.services.provisioning import (
    enqueue_backup_sync_for_environment,
    enqueue_hardening_sync_for_environment,
    enqueue_observability_sync_for_environment,
    enqueue_release_candidate_sync_for_environment,
    enqueue_task,
    enqueue_wazuh_sync_for_environment,
    execute_task,
)

router = APIRouter(tags=["provisioning"])


@router.get("/api/provisioning/tasks")
def list_provisioning_tasks(
    pager: tuple[int, int] = Depends(pagination_params),
    target_system: str | None = Query(default=None),
    status_filter: str | None = Query(default=None, alias="status"),
    db: Session = Depends(get_db),
):
    page, page_size = pager
    filters = []
    if target_system:
        filters.append(ProvisioningTask.target_system == target_system)
    if status_filter:
        filters.append(ProvisioningTask.status == status_filter)

    total = db.scalar(select(func.count()).select_from(ProvisioningTask).where(*filters)) or 0
    offset = (page - 1) * page_size
    items = (
        db.execute(
            select(ProvisioningTask)
            .where(*filters)
            .order_by(ProvisioningTask.created_at.desc())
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
        "items": [ProvisioningTaskOut.model_validate(item).model_dump(mode="json") for item in items],
    }


@router.get("/api/provisioning/tasks/{task_id}", response_model=ProvisioningTaskOut)
def get_provisioning_task(task_id: uuid.UUID, db: Session = Depends(get_db)):
    task = db.get(ProvisioningTask, task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Provisioning task not found")
    return task


@router.post("/api/provisioning/run", response_model=ProvisioningRunResponse, status_code=status.HTTP_202_ACCEPTED)
def run_provisioning(
    payload: ProvisioningRunRequest,
    db: Session = Depends(get_db),
    principal: dict = Depends(get_principal_or_system),
):
    validate_application_environment_scope(
        db,
        application_id=payload.application_id,
        environment_id=payload.environment_id,
    )
    task_type_map = {
        "grafana": "grafana_sync",
        "observability": "observability_sync",
        "wazuh": "wazuh_sync",
        "backup": "backup_sync",
        "hardening": "hardening_sync",
        "release": "release_candidate_sync",
    }
    expected_task_type = task_type_map[payload.target_system]
    if payload.task_type != expected_task_type:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"task_type must be '{expected_task_type}' for target_system '{payload.target_system}'",
        )

    if payload.target_system == "observability":
        task, created = enqueue_observability_sync_for_environment(
            db,
            application_id=payload.application_id,
            environment_id=payload.environment_id,
            dry_run=payload.dry_run,
            force=payload.force,
        )
    elif payload.target_system == "wazuh":
        task, created = enqueue_wazuh_sync_for_environment(
            db,
            application_id=payload.application_id,
            environment_id=payload.environment_id,
            dry_run=payload.dry_run,
            force=payload.force,
        )
    elif payload.target_system == "backup":
        task, created = enqueue_backup_sync_for_environment(
            db,
            application_id=payload.application_id,
            environment_id=payload.environment_id,
            dry_run=payload.dry_run,
            force=payload.force,
        )
    elif payload.target_system == "hardening":
        task, created = enqueue_hardening_sync_for_environment(
            db,
            application_id=payload.application_id,
            environment_id=payload.environment_id,
            dry_run=payload.dry_run,
            force=payload.force,
        )
    elif payload.target_system == "release":
        task, created = enqueue_release_candidate_sync_for_environment(
            db,
            application_id=payload.application_id,
            environment_id=payload.environment_id,
            dry_run=payload.dry_run,
            force=payload.force,
        )
    else:
        task_payload = {
            "application_id": str(payload.application_id),
            "environment_id": str(payload.environment_id),
            "application_slug": payload.metadata.get("application_slug", ""),
            "environment_name": payload.metadata.get("environment_name", ""),
            "dry_run": payload.dry_run,
            "metadata": payload.metadata,
        }

        # If caller did not pass slug/name metadata, load canonical values from DB in sprint 6 starter.
        if not task_payload["application_slug"] or not task_payload["environment_name"]:
            from app.models.application import Application
            from app.models.environment import Environment

            app_obj = db.get(Application, payload.application_id)
            env_obj = db.get(Environment, payload.environment_id)
            if app_obj is None or env_obj is None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid application/environment")
            task_payload["application_slug"] = app_obj.slug
            task_payload["environment_name"] = env_obj.name

        task, created = enqueue_task(
            db,
            task_type=payload.task_type,
            target_system=payload.target_system,
            payload=task_payload,
            force=payload.force,
        )
    executed = False
    if payload.execute_now:
        execute_task(db, task)
        executed = True

    record_audit_event(
        db,
        actor=get_actor(principal),
        action="provisioning.run",
        resource_type="provisioning_task",
        resource_id=str(task.id),
        after=jsonable_encoder(ProvisioningTaskOut.model_validate(task)),
        message="Created and executed provisioning task" if executed else "Created provisioning task",
    )
    db.commit()
    db.refresh(task)

    return ProvisioningRunResponse(
        created=created,
        executed=executed,
        task=ProvisioningTaskOut.model_validate(task),
    )
