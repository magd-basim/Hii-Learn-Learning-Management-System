
from sqlalchemy.orm import Session

from app_resource.database.database import SessionLocal
from app_resource.models.role import RoleModelMB
from app_resource.repositories.role_repository import RoleRepositoryMB
from app_resource.repositories.permission_repository import (
    PermissionRepositoryMB,
)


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


DEFAULT_PERMISSIONS = [
    # User permissions.
    ("user.read", "user", "read"),
    ("user.update", "user", "update"),
    ("user.delete", "user", "delete"),

    # Role permissions.
    ("role.create", "role", "create"),
    ("role.read", "role", "read"),
    ("role.update", "role", "update"),
    ("role.delete", "role", "delete"),
    ("role.assign", "role", "assign"),

    # Permission management.
    ("permission.read", "permission", "read"),
    ("permission.assign", "permission", "assign"),
    ("permission.remove", "permission", "remove"),

    # Audit permissions.
    ("audit_logs.read", "audit_logs", "read"),

    # Course permissions.
    ("course.create", "course", "create"),
    ("course.read", "course", "read"),
    ("course.update", "course", "update"),
    ("course.delete", "course", "delete"),
    ("course.publish", "course", "publish"),
    ("course.archive", "course", "archive"),
    ("course.assign_instructor", "course", "assign_instructor"),

    # Lesson permissions.
    ("lesson.create", "lesson", "create"),
    ("lesson.read", "lesson", "read"),
    ("lesson.update", "lesson", "update"),
    ("lesson.delete", "lesson", "delete"),

    # Assignment permissions.
    ("assignment.create", "assignment", "create"),
    ("assignment.read", "assignment", "read"),
    ("assignment.update", "assignment", "update"),
    ("assignment.delete", "assignment", "delete"),
    ("assignment.grade", "assignment", "grade"),

    # Enrollment permissions.
    ("enrollment.create", "enrollment", "create"),
    ("enrollment.read", "enrollment", "read"),
    ("enrollment.update", "enrollment", "update"),
    ("enrollment.delete", "enrollment", "delete"),

    # Submission permissions.
    ("submission.create", "submission", "create"),
    ("submission.read", "submission", "read"),
    ("submission.update", "submission", "update"),
    ("submission.delete", "submission", "delete"),
    ("submission.grade", "submission", "grade"),

    # Comment permissions.
    ("comment.create", "comment", "create"),
    ("comment.read", "comment", "read"),
    ("comment.update", "comment", "update"),
    ("comment.delete", "comment", "delete"),

    # File permissions.
    ("file.upload", "file", "upload"),
    ("file.read", "file", "read"),
    ("file.delete", "file", "delete"),

    # Announcement permissions.
    ("announcement.create", "announcement", "create"),
    ("announcement.read", "announcement", "read"),
    ("announcement.update", "announcement", "update"),
    ("announcement.delete", "announcement", "delete"),
    ("announcement.publish", "announcement", "publish"),

    # Discussion permissions.
    ("discussion.create", "discussion", "create"),
    ("discussion.read", "discussion", "read"),
    ("discussion.update", "discussion", "update"),
    ("discussion.delete", "discussion", "delete"),
    ("discussion.close", "discussion", "close"),

    # Discussion reply permissions.
    ("discussion_reply.create", "discussion_reply", "create"),
    ("discussion_reply.update", "discussion_reply", "update"),
    ("discussion_reply.delete", "discussion_reply", "delete"),
]


ROLE_PERMISSION_CODES = {

    "admin": [
        permission[0]
        for permission in DEFAULT_PERMISSIONS
    ],

    "instructor": [
        "course.create",
        "course.read",
        "course.update",
        "course.publish",

        "lesson.create",
        "lesson.read",
        "lesson.update",
        "lesson.delete",

        "assignment.create",
        "assignment.read",
        "assignment.update",
        "assignment.delete",
        "assignment.grade",

        "enrollment.read",

        "submission.read",
        "submission.grade",

        "comment.create",
        "comment.read",
        "comment.update",
        "comment.delete",

        "file.upload",
        "file.read",
        "file.delete",

        "announcement.create",
        "announcement.read",
        "announcement.update",
        "announcement.delete",
        "announcement.publish",

        "discussion.create",
        "discussion.read",
        "discussion.update",
        "discussion.delete",
        "discussion.close",

        "discussion_reply.create",
        "discussion_reply.update",
        "discussion_reply.delete",
    ],

    "assistant_instructor": [
        "course.read",

        "lesson.read",

        "assignment.read",
        "assignment.grade",

        "enrollment.read",

        "submission.read",
        "submission.grade",

        "comment.read",

        "file.read",

        "announcement.read",

        "discussion.create",
        "discussion.read",
        "discussion.update",
        "discussion.close",

        "discussion_reply.create",
        "discussion_reply.update",
        "discussion_reply.delete",
    ],

    "student": [
        "course.read",
        "lesson.read",

        "assignment.read",
        "enrollment.read",

        "submission.create",
        "submission.read",
        "submission.update",

        "comment.create",
        "comment.read",

        "file.read",

        "announcement.read",

        "discussion.create",
        "discussion.read",

        "discussion_reply.create",
    ],
}


def create_default_rolesMB(db: Session):

    role_repository = RoleRepositoryMB(db)

    created_roles = []
    existing_roles = []

    for role_data in DEFAULT_ROLES:

        existing_role = role_repository.get_role_by_codeMB(
            role_data["code"]
        )

        if existing_role:

            existing_roles.append(
                existing_role.code
            )

            continue

        role = RoleModelMB(
            **role_data,
            is_system=True,
            is_active=True,
        )

        db.add(role)
        db.flush()

        created_roles.append(role.code)

    return {
        "created": created_roles,
        "existing": existing_roles,
    }


def create_default_permissionsMB(db: Session):

    permission_repository = PermissionRepositoryMB(db)

    created_permissions = []
    existing_permissions = []

    for code, resource, action in DEFAULT_PERMISSIONS:

        existing_permission = (
            permission_repository.get_permission_by_codeMB(
                code
            )
        )

        if existing_permission:

            existing_permissions.append(code)

            if not existing_permission.is_active:

                permission_repository.update_permissionMB(
                    existing_permission,
                    {
                        "is_active": True,
                    },
                )

            continue

        permission_repository.create_permissionMB({
            "code": code,
            "resource": resource,
            "action": action,
            "description": (
                f"Allows {action} access to {resource} resources"
            ),
            "is_active": True,
        })

        created_permissions.append(code)

    return {
        "created": created_permissions,
        "existing": existing_permissions,
    }


def assign_default_permissionsMB(db: Session):

    role_repository = RoleRepositoryMB(db)
    permission_repository = PermissionRepositoryMB(db)

    assigned_permissions = []
    existing_assignments = []

    for role_code, permission_codes in ROLE_PERMISSION_CODES.items():

        role = role_repository.get_role_by_codeMB(
            role_code
        )

        if not role:
            raise ValueError(
                f"Default role {role_code} was not created"
            )

        for permission_code in permission_codes:

            permission = (
                permission_repository.get_permission_by_codeMB(
                    permission_code
                )
            )

            if not permission:
                raise ValueError(
                    f"Default permission {permission_code} was not created"
                )

            existing_assignment = (
                permission_repository.get_role_permissionMB(
                    role.id,
                    permission.id,
                )
            )

            if existing_assignment:

                existing_assignments.append(
                    f"{role_code}:{permission_code}"
                )

                continue

            permission_repository.assign_permission_to_roleMB(
                role.id,
                permission.id,
            )

            assigned_permissions.append(
                f"{role_code}:{permission_code}"
            )

    return {
        "assigned": assigned_permissions,
        "existing": existing_assignments,
    }


def initialize_authorization_dataMB(db: Session):

    try:

        roles_result = create_default_rolesMB(db)

        permissions_result = create_default_permissionsMB(db)

        assignments_result = assign_default_permissionsMB(db)

        db.commit()

        return {
            "roles": roles_result,
            "permissions": permissions_result,
            "assignments": assignments_result,
        }

    except Exception:

        db.rollback()
        raise


def seed_authorization_dataMB(db: Session):

    return initialize_authorization_dataMB(db)


if __name__ == "__main__":

    db = SessionLocal()

    try:

        result = initialize_authorization_dataMB(db)

        print(result)

    finally:

        db.close()
