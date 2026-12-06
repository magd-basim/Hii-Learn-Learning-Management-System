from sqlalchemy.orm import Session

from app_resource.database.database import SessionLocal
from app_resource.models.permission import PermissionModelMB
from app_resource.models.role import RoleModelMB
from app_resource.models.role_permission import RolePermissionModelMB


def create_audit_read_permissionMB(db: Session):

    permission = db.query(PermissionModelMB).filter(
        PermissionModelMB.code == "audit_logs.read"
    ).first()

    if not permission:

        permission = PermissionModelMB(
            code="audit_logs.read",
            resource="audit_logs",
            action="read",
            description="Read system audit logs",
            is_active=True,
        )

        db.add(permission)
        db.flush()

    admin_role = db.query(RoleModelMB).filter(
        RoleModelMB.code == "admin"
    ).first()

    if not admin_role:
        raise ValueError(
            "Admin role was not found. Run the existing authorization seed first."
        )

    existing_assignment = db.query(RolePermissionModelMB).filter(
        RolePermissionModelMB.role_id == admin_role.id,
        RolePermissionModelMB.permission_id == permission.id,
    ).first()

    if not existing_assignment:

        db.add(
            RolePermissionModelMB(
                role_id=admin_role.id,
                permission_id=permission.id,
            )
        )

    db.commit()

    return {
        "permission": permission.code,
        "assigned_role": admin_role.code,
    }


def initialize_advanced_authorization_dataMB(db: Session):

    try:
        return create_audit_read_permissionMB(db)

    except Exception:
        db.rollback()
        raise


if __name__ == "__main__":

    db = SessionLocal()

    try:
        result = initialize_advanced_authorization_dataMB(db)
        print(result)

    finally:
        db.close()