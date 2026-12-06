
from app_resource.models.role import RoleModelMB
from app_resource.models.permission import PermissionModelMB
from app_resource.models.role_permission import RolePermissionModelMB

from app_resource.repositories.permission_repository import (
    PermissionRepositoryMB,
)

from app_resource.utils.authorization_seed import (
    initialize_authorization_dataMB,
)


def test_initialize_authorization_data_creates_default_rolesMB(
    db_session,
):

    initialize_authorization_dataMB(db_session)

    expected_roles = [
        "super_admin",
        "admin",
        "instructor",
        "assistant_instructor",
        "student",
    ]

    role_repository_codes = {
        role.code
        for role in db_session.query(RoleModelMB).all()
    }

    for role_code in expected_roles:
        assert role_code in role_repository_codes


def test_initialize_authorization_data_creates_permissionsMB(
    db_session,
):

    initialize_authorization_dataMB(db_session)

    expected_permissions = [
        "user.read",
        "role.create",
        "role.assign",
        "permission.read",
        "permission.assign",
        "audit_logs.read",
        "course.create",
        "course.read",
        "lesson.create",
        "assignment.grade",
        "submission.create",
    ]

    permission_codes = {
        permission.code
        for permission in db_session.query(
            PermissionModelMB
        ).all()
    }

    for permission_code in expected_permissions:
        assert permission_code in permission_codes


def test_default_admin_receives_management_permissionsMB(
    db_session,
):

    initialize_authorization_dataMB(db_session)

    role = db_session.query(RoleModelMB).filter_by(
        code="admin"
    ).one()

    permission_repository = PermissionRepositoryMB(
        db_session
    )

    permissions = permission_repository.get_role_permissionsMB(
        role.id,
        active_only=True,
    )

    permission_codes = {
        permission.code
        for permission in permissions
    }

    assert "role.create" in permission_codes
    assert "role.assign" in permission_codes
    assert "permission.read" in permission_codes
    assert "permission.assign" in permission_codes
    assert "audit_logs.read" in permission_codes


def test_default_student_receives_limited_permissionsMB(
    db_session,
):

    initialize_authorization_dataMB(db_session)

    role = db_session.query(RoleModelMB).filter_by(
        code="student"
    ).one()

    permissions = PermissionRepositoryMB(
        db_session
    ).get_role_permissionsMB(
        role.id,
        active_only=True,
    )

    permission_codes = {
        permission.code
        for permission in permissions
    }

    assert "course.read" in permission_codes
    assert "lesson.read" in permission_codes
    assert "submission.create" in permission_codes

    assert "course.delete" not in permission_codes
    assert "role.assign" not in permission_codes
    assert "permission.assign" not in permission_codes


def test_authorization_seed_is_idempotentMB(
    db_session,
):

    initialize_authorization_dataMB(db_session)

    first_role_count = db_session.query(
        RoleModelMB
    ).count()

    first_permission_count = db_session.query(
        PermissionModelMB
    ).count()

    first_assignment_count = db_session.query(
        RolePermissionModelMB
    ).count()

    initialize_authorization_dataMB(db_session)

    second_role_count = db_session.query(
        RoleModelMB
    ).count()

    second_permission_count = db_session.query(
        PermissionModelMB
    ).count()

    second_assignment_count = db_session.query(
        RolePermissionModelMB
    ).count()

    assert first_role_count == second_role_count
    assert first_permission_count == second_permission_count
    assert first_assignment_count == second_assignment_count
