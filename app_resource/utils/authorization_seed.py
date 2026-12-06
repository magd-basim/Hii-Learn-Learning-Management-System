from sqlalchemy.orm import Session

from app_resource.database.database import SessionLocal
from app_resource.models.role import RoleModelMB
from app_resource.repositories.role_repository import RoleRepositoryMB


DEFAULT_ROLES = [
    {
        "name": "Super Admin",
        "code": "super_admin",
        "description": "System-wide highest administrative role",
        "scope_type": "system",
    },
    {
        "name": "Admin",
        "code": "admin",
        "description": "System-wide administrative role",
        "scope_type": "system",
    },
    {
        "name": "Instructor",
        "code": "instructor",
        "description": "Course instructor role",
        "scope_type": "course",
    },
    {
        "name": "Assistant Instructor",
        "code": "assistant_instructor",
        "description": "Course assistant instructor role",
        "scope_type": "course",
    },
    {
        "name": "Student",
        "code": "student",
        "description": "Course student role",
        "scope_type": "course",
    },
]


def seed_authorization_dataMB(db: Session):

    role_repository = RoleRepositoryMB(db)

    created_roles = []
    existing_roles = []

    try:
        for role_data in DEFAULT_ROLES:

            existing_role = role_repository.get_role_by_codeMB(
                role_data["code"]
            )

            if existing_role:
                existing_roles.append(existing_role)
                continue

            role = RoleModelMB(
                **role_data,
                is_system=True,
                is_active=True,
            )

            db.add(role)
            db.flush()

            created_roles.append(role)

        db.commit()

        return {
            "created": [
                role.code for role in created_roles
            ],
            "existing": [
                role.code for role in existing_roles
            ],
        }

    except Exception:
        db.rollback()
        raise


if __name__ == "__main__":

    db = SessionLocal()

    try:
        result = seed_authorization_dataMB(db)
        print(result)

    finally:
        db.close()