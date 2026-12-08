import re

from sqlalchemy.orm import Session

from app_resource.repositories.audit_repository import (
    AuditRepositoryMB,
)


class AuditServiceMB:

    SENSITIVE_PATTERNS = (
        r"password\s*[:=]\s*\S+",
        r"access[_-]?token\s*[:=]\s*\S+",
        r"refresh[_-]?token\s*[:=]\s*\S+",
        r"otp\s*[:=]\s*\S+",
        r"secret\s*[:=]\s*\S+",
    )

    def __init__(self, db: Session):
        self.db = db
        self.audit_repository = AuditRepositoryMB(db)

    def sanitize_audit_descriptionMB(
        self,
        description: str | None,
    ) -> str | None:

        if description is None:
            return None

        sanitized_description = description

        for pattern in self.SENSITIVE_PATTERNS:
            sanitized_description = re.sub(
                pattern,
                "[REDACTED]",
                sanitized_description,
                flags=re.IGNORECASE,
            )

        return sanitized_description[:4000]

    def record_user_actionMB(
        self,
        user_id: int | None,
        action: str,
        resource_type: str | None = None,
        resource_id: str | int | None = None,
        description: str | None = None,
        ip_address: str | None = None,
    ):

        if not action or not action.strip():
            raise ValueError("Audit action is required")

        audit_data = {
            "user_id": user_id,
            "action": action.strip(),
            "resource_type": resource_type,
            "resource_id": (
                str(resource_id)
                if resource_id is not None
                else None
            ),
            "description": self.sanitize_audit_descriptionMB(
                description
            ),
            "ip_address": ip_address,
        }

        try:
            audit_log = self.audit_repository.create_audit_logMB(
                audit_data
            )

            self.db.commit()
            self.db.refresh(audit_log)

            return audit_log

        except Exception:
            self.db.rollback()
            raise

    def record_authentication_eventMB(
        self,
        user_id: int | None,
        action: str,
        description: str | None = None,
        ip_address: str | None = None,
    ):

        return self.record_user_actionMB(
            user_id=user_id,
            action=action,
            resource_type="authentication",
            description=description,
            ip_address=ip_address,
        )

    def record_authorization_eventMB(
        self,
        user_id: int,
        action: str,
        resource_type: str | None = None,
        resource_id: str | int | None = None,
        description: str | None = None,
        ip_address: str | None = None,
    ):

        return self.record_user_actionMB(
            user_id=user_id,
            action=action,
            resource_type=resource_type or "authorization",
            resource_id=resource_id,
            description=description,
            ip_address=ip_address,
        )

    def record_security_eventMB(
        self,
        user_id: int | None,
        action: str,
        description: str | None = None,
        ip_address: str | None = None,
    ):

        return self.record_user_actionMB(
            user_id=user_id,
            action=action,
            resource_type="security",
            description=description,
            ip_address=ip_address,
        )

    def get_audit_logsMB(
      self,
      limit: int = 100,
      offset: int = 0,
      action: str | None = None,
      resource_type: str | None = None,
      user_id: int | None = None,
):
      return self.audit_repository.get_audit_logsMB(
        limit=limit,
        offset=offset,
        action=action,
        resource_type=resource_type,
        user_id=user_id,
    )


    def get_user_audit_logsMB(
        self,
        user_id: int,
        limit: int = 100,
        offset: int = 0,
    ):

        return self.audit_repository.get_user_audit_logsMB(
            user_id=user_id,
            limit=limit,
            offset=offset,
        )

    def get_resource_audit_logsMB(
        self,
        resource_type: str,
        resource_id: str,
        limit: int = 100,
        offset: int = 0,
    ):

        return self.audit_repository.get_resource_audit_logsMB(
            resource_type=resource_type,
            resource_id=resource_id,
            limit=limit,
            offset=offset,
        )