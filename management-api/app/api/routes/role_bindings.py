from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.encoders import jsonable_encoder
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import get_actor, get_principal_or_system
from app.api.utils import pagination_params, validate_application_environment_scope
from app.db.session import get_db
from app.models.role_binding import RoleBinding
from app.schemas.role_binding import RoleBindingCreate, RoleBindingOut, RoleBindingUpdate
from app.services.audit import record_audit_event

router = APIRouter(tags=["role-bindings"])


@router.get("/api/role-bindings")
def list_role_bindings(
    pager: tuple[int, int] = Depends(pagination_params),
    db: Session = Depends(get_db),
):
    page, page_size = pager
    total = db.scalar(select(func.count()).select_from(RoleBinding)) or 0
    offset = (page - 1) * page_size
    items = (
        db.execute(select(RoleBinding).order_by(RoleBinding.created_at.desc()).offset(offset).limit(page_size))
        .scalars()
        .all()
    )
    return {
        "page": page,
        "page_size": page_size,
        "total": total,
        "items": [RoleBindingOut.model_validate(item).model_dump(mode="json") for item in items],
    }


@router.post("/api/role-bindings", response_model=RoleBindingOut, status_code=status.HTTP_201_CREATED)
def create_role_binding(
    payload: RoleBindingCreate,
    db: Session = Depends(get_db),
    principal: dict = Depends(get_principal_or_system),
):
    data = payload.model_dump()
    validate_application_environment_scope(
        db,
        application_id=data["application_id"],
        environment_id=data["environment_id"],
    )
    role_binding = RoleBinding(**data, created_by=get_actor(principal))
    db.add(role_binding)
    try:
        db.flush()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unable to create role binding") from exc

    record_audit_event(
        db,
        actor=get_actor(principal),
        action="role-binding.create",
        resource_type="role_binding",
        resource_id=str(role_binding.id),
        after=jsonable_encoder(RoleBindingOut.model_validate(role_binding)),
    )
    db.commit()
    db.refresh(role_binding)
    return role_binding


@router.get("/api/role-bindings/{role_binding_id}", response_model=RoleBindingOut)
def get_role_binding(role_binding_id: uuid.UUID, db: Session = Depends(get_db)):
    role_binding = db.get(RoleBinding, role_binding_id)
    if role_binding is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role binding not found")
    return role_binding


@router.patch("/api/role-bindings/{role_binding_id}", response_model=RoleBindingOut)
def update_role_binding(
    role_binding_id: uuid.UUID,
    payload: RoleBindingUpdate,
    db: Session = Depends(get_db),
    principal: dict = Depends(get_principal_or_system),
):
    role_binding = db.get(RoleBinding, role_binding_id)
    if role_binding is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role binding not found")

    before = jsonable_encoder(RoleBindingOut.model_validate(role_binding))
    update_data = payload.model_dump(exclude_unset=True)

    new_app_id = update_data.get("application_id", role_binding.application_id)
    new_env_id = update_data.get("environment_id", role_binding.environment_id)
    validate_application_environment_scope(
        db,
        application_id=new_app_id,
        environment_id=new_env_id,
    )

    for field, value in update_data.items():
        setattr(role_binding, field, value)

    try:
        db.flush()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unable to update role binding") from exc

    record_audit_event(
        db,
        actor=get_actor(principal),
        action="role-binding.update",
        resource_type="role_binding",
        resource_id=str(role_binding.id),
        before=before,
        after=jsonable_encoder(RoleBindingOut.model_validate(role_binding)),
    )
    db.commit()
    db.refresh(role_binding)
    return role_binding


@router.delete("/api/role-bindings/{role_binding_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_role_binding(
    role_binding_id: uuid.UUID,
    db: Session = Depends(get_db),
    principal: dict = Depends(get_principal_or_system),
):
    role_binding = db.get(RoleBinding, role_binding_id)
    if role_binding is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role binding not found")

    before = jsonable_encoder(RoleBindingOut.model_validate(role_binding))
    resource_id = str(role_binding.id)
    db.delete(role_binding)
    record_audit_event(
        db,
        actor=get_actor(principal),
        action="role-binding.delete",
        resource_type="role_binding",
        resource_id=resource_id,
        before=before,
    )
    db.commit()
    return None
