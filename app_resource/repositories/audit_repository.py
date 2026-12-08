
from sqlalchemy import select
from sqlalchemy.orm import Session

from app_resource.models.audit_log import AuditLogModelMB


class AuditRepositoryMB:

    def __init__(self, db: Session):
        self.db = db

    def create_audit_logMB(self, audit_data: dict):
        audit_log = AuditLogModelMB(**audit_data)

        self.db.add(audit_log)
        self.db.flush()
        self.db.refresh(audit_log)

        return audit_log

    def get_audit_logsMB(
        self,
        limit: int = 100,
        offset: int = 0,
        action: str | None = None,
        resource_type: str | None = None,
        user_id: int | None = None,
    ):
        statement = select(AuditLogModelMB)

        if action:
            statement = statement.where(
                AuditLogModelMB.action == action
            )

        if resource_type:
            statement = statement.where(
                AuditLogModelMB.resource_type == resource_type
            )

        if user_id is not None:
            statement = statement.where(
                AuditLogModelMB.user_id == user_id
            )

        statement = (
            statement
            .order_by(
                AuditLogModelMB.created_at.desc(),
                AuditLogModelMB.id.desc(),
            )
            .limit(limit)
            .offset(offset)
        )

        return list(self.db.scalars(statement).all())

    def get_user_audit_logsMB(
        self,
        user_id: int,
        limit: int = 100,
        offset: int = 0,
    ):
        statement = (
            select(AuditLogModelMB)
            .where(AuditLogModelMB.user_id == user_id)
            .order_by(
                AuditLogModelMB.created_at.desc(),
                AuditLogModelMB.id.desc(),
            )
            .limit(limit)
            .offset(offset)
        )

        return list(self.db.scalars(statement).all())

    def get_resource_audit_logsMB(
        self,
        resource_type: str,
        resource_id: str,
        limit: int = 100,
        offset: int = 0,
    ):
        statement = (
            select(AuditLogModelMB)
            .where(
                AuditLogModelMB.resource_type == resource_type,
                AuditLogModelMB.resource_id == resource_id,
            )
            .order_by(
                AuditLogModelMB.created_at.desc(),
                AuditLogModelMB.id.desc(),
            )
            .limit(limit)
            .offset(offset)
        )

        return list(self.db.scalars(statement).all())
