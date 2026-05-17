from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.encoders import jsonable_encoder
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import get_actor, get_principal_or_system
from app.db.session import get_db
from app.models.environment import Environment
from app.schemas.environment import EnvironmentOut, EnvironmentUpdate
from app.services.audit import record_audit_event

router = APIRouter(tags=["environments"])


@router.get("/api/environments/{environment_id}", response_model=EnvironmentOut)
def get_environment(environment_id: uuid.UUID, db: Session = Depends(get_db)):
    env = db.get(Environment, environment_id)
    if env is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Environment not found")
    return env


@router.patch("/api/environments/{environment_id}", response_model=EnvironmentOut)
def update_environment(
    environment_id: uuid.UUID,
    payload: EnvironmentUpdate,
    db: Session = Depends(get_db),
    principal: dict = Depends(get_principal_or_system),
):
    env = db.get(Environment, environment_id)
    if env is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Environment not found")

    before = jsonable_encoder(EnvironmentOut.model_validate(env))
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(env, field, value)

    try:
        db.flush()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Environment name already exists for this application",
        ) from exc

    record_audit_event(
        db,
        actor=get_actor(principal),
        action="environment.update",
        resource_type="environment",
        resource_id=str(env.id),
        before=before,
        after=jsonable_encoder(EnvironmentOut.model_validate(env)),
    )
    db.commit()
    db.refresh(env)
    return env


@router.delete("/api/environments/{environment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_environment(
    environment_id: uuid.UUID,
    db: Session = Depends(get_db),
    principal: dict = Depends(get_principal_or_system),
):
    env = db.get(Environment, environment_id)
    if env is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Environment not found")

    before = jsonable_encoder(EnvironmentOut.model_validate(env))
    resource_id = str(env.id)
    db.delete(env)
    record_audit_event(
        db,
        actor=get_actor(principal),
        action="environment.delete",
        resource_type="environment",
        resource_id=resource_id,
        before=before,
    )
    db.commit()
    return None
