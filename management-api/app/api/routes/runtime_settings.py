from __future__ import annotations

from fastapi import APIRouter, Depends, status
from fastapi.encoders import jsonable_encoder
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_actor, get_principal_or_system
from app.db.session import get_db
from app.models.runtime_setting import RuntimeSetting
from app.schemas.runtime_setting import RuntimeSettingOut, RuntimeSettingsPatch
from app.services.audit import record_audit_event

router = APIRouter(tags=["runtime-settings"])


@router.get("/api/runtime-settings")
def get_runtime_settings(db: Session = Depends(get_db)):
    items = db.execute(select(RuntimeSetting).order_by(RuntimeSetting.key.asc())).scalars().all()
    return {"items": [RuntimeSettingOut.model_validate(item).model_dump(mode="json") for item in items]}


@router.patch("/api/runtime-settings", status_code=status.HTTP_200_OK)
def patch_runtime_settings(
    payload: RuntimeSettingsPatch,
    db: Session = Depends(get_db),
    principal: dict = Depends(get_principal_or_system),
):
    before_items = db.execute(select(RuntimeSetting).order_by(RuntimeSetting.key.asc())).scalars().all()
    before_state = [RuntimeSettingOut.model_validate(item).model_dump(mode="json") for item in before_items]

    for item in payload.items:
        existing = db.execute(select(RuntimeSetting).where(RuntimeSetting.key == item.key)).scalar_one_or_none()
        if existing is None:
            db.add(
                RuntimeSetting(
                    key=item.key,
                    value=item.value,
                    description=item.description,
                )
            )
            continue

        existing.value = item.value
        existing.description = item.description

    db.flush()
    after_items = db.execute(select(RuntimeSetting).order_by(RuntimeSetting.key.asc())).scalars().all()
    after_state = [RuntimeSettingOut.model_validate(item).model_dump(mode="json") for item in after_items]

    record_audit_event(
        db,
        actor=get_actor(principal),
        action="runtime-settings.patch",
        resource_type="runtime_setting",
        before=jsonable_encoder(before_state),
        after=jsonable_encoder(after_state),
    )
    db.commit()
    return {"items": after_state}
