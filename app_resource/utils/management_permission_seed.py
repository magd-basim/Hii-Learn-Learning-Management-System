from sqlalchemy.orm import Session

from app_resource.database.database import SessionLocal
from app_resource.models.permission import PermissionModelMB
from app_resource.models.role import RoleModelMB
from app_resource.models.role_permission import RolePermissionModelMB


DEFAULT_ADMIN_PERMISSIONS = [
    {
        "code": "role.create",
        "resource": "role",
        "action": "create",
        "description": "Create roles",
    },
    {
        "code": "role.read",
        "resource": "role",
        "action": "read",
        "description": "Read roles",
    },
    {
        "code": "role.update",
        "resource": "role",
        "action": "update",
        "description": "Update roles",
    },
    {
        "code": "role.delete",
        "resource": "role",
        "action": "delete",
        "description": "Delete roles",
    },
    {
        "code": "role.assign",
        "resource": "role",
        "action": "assign",
        "description": "Assign and revoke roles",
    },
    {
        "code": "permission.read",
        "resource": "permission",
        "action": "read",
        "description": "Read permissions",
    },
    {
        "code": "permission.assign",
        "resource": "permission",
        "action": "assign",
        "description": "Assign permissions to roles",
    },
    {
        "code": "permission.remove",
        "resource": "permission",
        "action": "remove",
        "description": "Remove permissions from roles",
    },
    {
        "code": "audit_logs.read",
        "resource": "audit_logs",
        "action": "read",
        "description": "Read system audit logs",
    },
]


def initialize_management_permissionsMB(
    db: Session,
):

    admin_role = db.query(RoleModelMB).filter(
        RoleModelMB.code == "admin"
    ).first()

    if not admin_role:
        raise ValueError(
            "Admin role was not found. "
            "Run authorization seed first."
        )

    created_permissions = []
    existing_permissions = []
    assigned_permissions = []

    try:
        for permission_data in DEFAULT_ADMIN_PERMISSIONS:

            permission = db.query(PermissionModelMB).filter(
                PermissionModelMB.code == permission_data["code"]
            ).first()

            if not permission:

                permission = PermissionModelMB(
                    **permission_data,
                    is_active=True,
                )

                db.add(permission)
                db.flush()

                created_permissions.append(permission.code)

            else:
                existing_permissions.append(permission.code)

                if not permission.is_active:
                    permission.is_active = True

            assignment = db.query(RolePermissionModelMB).filter(
                RolePermissionModelMB.role_id == admin_role.id,
                RolePermissionModelMB.permission_id == permission.id,
            ).first()

            if not assignment:

                db.add(
                    RolePermissionModelMB(
                        role_id=admin_role.id,
                        permission_id=permission.id,
                    )
                )

                assigned_permissions.append(permission.code)

        db.commit()

        return {
            "created_permissions": created_permissions,
            "existing_permissions": existing_permissions,
            "assigned_permissions": assigned_permissions,
            "admin_role": admin_role.code,
        }

    except Exception:
        db.rollback()
        raise


if __name__ == "__main__":

    db = SessionLocal()

    try:
        result = initialize_management_permissionsMB(db)
        print(result)

    finally:
        db.close()