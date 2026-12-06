import pytest

from app_resource.models.permission import PermissionModelMB
from app_resource.models.role import RoleModelMB
from app_resource.models.role_permission import RolePermissionModelMB
from app_resource.models.user import UserModelMB
from app_resource.models.user_role import UserRoleModelMB
from app_resource.models.user_permission import UserPermissionModelMB
from app_resource.models.user_permission_denial import (
    UserPermissionDenialModelMB,
)
from app_resource.services.authorization_service import (
    AuthorizationServiceMB,
)


def create_authorization_userMB(db_session, username: str):

    user = UserModelMB(
        username=username,
        email=f"{username}@example.com",
        hashed_password="test-password-hash",
        first_name="Test",
        last_name="User",
        is_active=True,
        is_verified=True,
        is_locked=False,
        failed_login_attempts=0,
    )

    db_session.add(user)
    db_session.flush()

    return user


def create_course_roleMB(db_session, code: str):

    role = RoleModelMB(
        name=code.replace("_", " ").title(),
        code=code,
        description="Course test role",
        scope_type="course",
        is_system=False,
        is_active=True,
    )

    db_session.add(role)
    db_session.flush()

    return role


def create_course_permissionMB(db_session, code: str):

    resource, action = code.split(".", 1)

    permission = PermissionModelMB(
        code=code,
        resource=resource,
        action=action,
        description="Course test permission",
        is_active=True,
    )

    db_session.add(permission)
    db_session.flush()

    return permission


def assign_course_roleMB(
    db_session,
    user_id: int,
    role_id: int,
    course_id: int,
):

    assignment = UserRoleModelMB(
        user_id=user_id,
        role_id=role_id,
        scope_type="course",
        scope_id=course_id,
        scope_key=f"course:{course_id}",
        is_active=True,
    )

    db_session.add(assignment)
    db_session.flush()

    return assignment


def test_instructor_permission_is_limited_to_assigned_courseMB(
    db_session,
):

    user = create_authorization_userMB(
        db_session,
        "course_instructor_test",
    )

    role = create_course_roleMB(
        db_session,
        "test_course_instructor",
    )

    permission = create_course_permissionMB(
        db_session,
        "course.update",
    )

    db_session.add(
        RolePermissionModelMB(
            role_id=role.id,
            permission_id=permission.id,
        )
    )

    assign_course_roleMB(
        db_session,
        user.id,
        role.id,
        100,
    )

    db_session.flush()

    authorization_service = AuthorizationServiceMB(db_session)

    allowed_course = authorization_service.check_user_permissionMB(
        user_id=user.id,
        permission_code="course.update",
        scope_type="course",
        scope_id=100,
    )

    denied_course = authorization_service.check_user_permissionMB(
        user_id=user.id,
        permission_code="course.update",
        scope_type="course",
        scope_id=200,
    )

    assert allowed_course is True
    assert denied_course is False


def test_direct_permission_grants_access_only_in_its_scopeMB(
    db_session,
):

    user = create_authorization_userMB(
        db_session,
        "direct_permission_test",
    )

    permission = create_course_permissionMB(
        db_session,
        "assignment.read",
    )

    db_session.add(
        UserPermissionModelMB(
            user_id=user.id,
            permission_id=permission.id,
            scope_type="course",
            scope_id=300,
            scope_key="course:300",
            granted_by=None,
            grant_reason="Integration test",
            expires_at=None,
            is_active=True,
        )
    )

    db_session.flush()

    authorization_service = AuthorizationServiceMB(db_session)

    allowed = authorization_service.check_user_permissionMB(
        user_id=user.id,
        permission_code="assignment.read",
        scope_type="course",
        scope_id=300,
    )

    denied = authorization_service.check_user_permissionMB(
        user_id=user.id,
        permission_code="assignment.read",
        scope_type="course",
        scope_id=400,
    )

    assert allowed is True
    assert denied is False


def test_explicit_denial_overrides_role_permissionMB(
    db_session,
):

    user = create_authorization_userMB(
        db_session,
        "permission_denial_test",
    )

    role = create_course_roleMB(
        db_session,
        "test_denial_instructor",
    )

    permission = create_course_permissionMB(
        db_session,
        "assignment.grade",
    )

    db_session.add(
        RolePermissionModelMB(
            role_id=role.id,
            permission_id=permission.id,
        )
    )

    assign_course_roleMB(
        db_session,
        user.id,
        role.id,
        500,
    )

    db_session.add(
        UserPermissionDenialModelMB(
            user_id=user.id,
            permission_id=permission.id,
            scope_type="course",
            scope_id=500,
            scope_key="course:500",
            reason="Explicit security restriction",
            created_by=None,
            expires_at=None,
            is_active=True,
        )
    )

    db_session.flush()

    authorization_service = AuthorizationServiceMB(db_session)

    result = authorization_service.check_user_permissionMB(
        user_id=user.id,
        permission_code="assignment.grade",
        scope_type="course",
        scope_id=500,
    )

    assert result is False