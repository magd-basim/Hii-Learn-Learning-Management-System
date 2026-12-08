from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app_resource.api.dependencies import (
    get_db_sessionMB,
    require_permissionMB,
)
from app_resource.schemas.audit_log import AuditLogResponseSchemaMB
from app_resource.services.audit_service import AuditServiceMB


router = APIRouter(tags=["Audit Logs"])

@router.get(
    "/admin/audit-logs",
    response_model=list[AuditLogResponseSchemaMB],
    dependencies=[
        Depends(require_permissionMB("audit_logs.read"))
    ],
)
def get_audit_logs_endpointMB(
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    action: str | None = None,
    resource_type: str | None = None,
    user_id: int | None = Query(default=None, gt=0),
    db: Session = Depends(get_db_sessionMB),
):
    audit_service = AuditServiceMB(db)

    return audit_service.get_audit_logsMB(
        limit=limit,
        offset=offset,
        action=action,
        resource_type=resource_type,
        user_id=user_id,
    )

@router.get(
    "/admin/audit-logs/users/{user_id}",
    response_model=list[AuditLogResponseSchemaMB],
    dependencies=[
        Depends(require_permissionMB("audit_logs.read"))
    ],
)
def get_user_audit_logs_endpointMB(
    user_id: int,
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db_sessionMB),
):

    audit_service = AuditServiceMB(db)

    return audit_service.get_user_audit_logsMB(
        user_id=user_id,
        limit=limit,
        offset=offset,
    )