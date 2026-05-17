from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.utils import pagination_params
from app.db.session import get_db
from app.models.audit_event import AuditEvent
from app.schemas.audit_event import AuditEventOut

router = APIRouter(tags=["audit-events"])


@router.get("/api/audit-events")
def list_audit_events(
    pager: tuple[int, int] = Depends(pagination_params),
    actor: str | None = Query(default=None),
    action: str | None = Query(default=None),
    resource_type: str | None = Query(default=None),
    resource_id: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    page, page_size = pager
    filters = []
    if actor:
        filters.append(AuditEvent.actor == actor)
    if action:
        filters.append(AuditEvent.action == action)
    if resource_type:
        filters.append(AuditEvent.resource_type == resource_type)
    if resource_id:
        filters.append(AuditEvent.resource_id == resource_id)

    total = db.scalar(select(func.count()).select_from(AuditEvent).where(*filters)) or 0
    offset = (page - 1) * page_size
    items = (
        db.execute(
            select(AuditEvent).where(*filters).order_by(AuditEvent.created_at.desc()).offset(offset).limit(page_size)
        )
        .scalars()
        .all()
    )
    return {
        "page": page,
        "page_size": page_size,
        "total": total,
        "items": [AuditEventOut.model_validate(item).model_dump(mode="json") for item in items],
    }
