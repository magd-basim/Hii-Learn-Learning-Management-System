import pytest

from app_resource.core.exceptions import (
    UserAlreadyExistsErrorMB,
)
from app_resource.models.user import UserModelMB
from app_resource.schemas.permission import (
    PermissionCreateSchemaMB,
    PermissionUpdateSchemaMB,
)
from app_resource.schemas.role import (
    RoleCreateSchemaMB,
    UserRoleAssignmentCreateSchemaMB,
)
from app_resource.services.permission_service import PermissionServiceMB
from app_resource.services.role_service import RoleServiceMB


@pytest.fixture
def permission_service(db_session):

    return PermissionServiceMB(db_session)


@pytest.fixture
def permission_test_user(db_session):

    user = UserModelMB(
        username="permission_test_user",
        email="permission_test_user@example.com",
        hashed_password="test-password-hash",
        first_name="Permission",
        last_name="Tester",
        is_active=True,
        is_verified=True,
    )

    db_session.add(user)
    db_session.flush()
    db_session.refresh(user)

    return user


def test_create_permission_successfullyMB(permission_service):

    permission = permission_service.create_permissionMB(
        PermissionCreateSchemaMB(
            code="course.read_test",
            resource="course",
            action="read",
            description="Read course information",
        )
    )

    assert permission.id is not None
    assert permission.code == "course.read_test"
    assert permission.resource == "course"
    assert permission.action == "read"
    assert permission.is_active is True


def test_duplicate_permission_code_is_rejectedMB(
    permission_service,
):

    permission_data = PermissionCreateSchemaMB(
        code="course.update_test",
        resource="course",
        action="update",
    )

    permission_service.create_permissionMB(permission_data)

    with pytest.raises(UserAlreadyExistsErrorMB):

        permission_service.create_permissionMB(permission_data)


def test_assign_permission_to_roleMB(
    db_session,
    permission_service,
):

    role_service = RoleServiceMB(db_session)

    role = role_service.create_roleMB(
        RoleCreateSchemaMB(
            name="Permission Manager",
            code="permission_manager_test",
            scope_type="system",
        )
    )

    permission = permission_service.create_permissionMB(
        PermissionCreateSchemaMB(
            code="permission.manage_test",
            resource="permission",
            action="manage",
        )
    )

    assignment = permission_service.assign_permission_to_roleMB(
        role_id=role.id,
        permission_id=permission.id,
    )

    assert assignment.role_id == role.id
    assert assignment.permission_id == permission.id


def test_duplicate_role_permission_is_rejectedMB(
    db_session,
    permission_service,
):

    role_service = RoleServiceMB(db_session)

    role = role_service.create_roleMB(
        RoleCreateSchemaMB(
            name="Duplicate Permission Role",
            code="duplicate_permission_role_test",
            scope_type="system",
        )
    )

    permission = permission_service.create_permissionMB(
        PermissionCreateSchemaMB(
            code="duplicate.permission_test",
            resource="duplicate",
            action="permission",
        )
    )

    permission_service.assign_permission_to_roleMB(
        role.id,
        permission.id,
    )

    with pytest.raises(UserAlreadyExistsErrorMB):

        permission_service.assign_permission_to_roleMB(
            role.id,
            permission.id,
        )


def test_get_user_effective_permissionsMB(
    db_session,
    permission_service,
    permission_test_user,
):

    role_service = RoleServiceMB(db_session)

    role = role_service.create_roleMB(
        RoleCreateSchemaMB(
            name="Course Reader",
            code="course_reader_test",
            scope_type="course",
        )
    )

    permission = permission_service.create_permissionMB(
        PermissionCreateSchemaMB(
            code="course.read_effective_test",
            resource="course",
            action="read",
        )
    )

    permission_service.assign_permission_to_roleMB(
        role.id,
        permission.id,
    )

    role_service.assign_role_to_userMB(
        UserRoleAssignmentCreateSchemaMB(
            user_id=permission_test_user.id,
            role_id=role.id,
            scope_type="course",
            scope_id=25,
        )
    )

    effective_permissions = (
        permission_service.get_user_effective_permissionsMB(
            user_id=permission_test_user.id,
            scope_type="course",
            scope_id=25,
        )
    )

    assert len(effective_permissions) == 1
    assert (
        effective_permissions[0].code
        == "course.read_effective_test"
    )


def test_inactive_permission_is_not_effectiveMB(
    db_session,
    permission_service,
    permission_test_user,
):

    role_service = RoleServiceMB(db_session)

    role = role_service.create_roleMB(
        RoleCreateSchemaMB(
            name="Inactive Permission Role",
            code="inactive_permission_role_test",
            scope_type="system",
        )
    )

    permission = permission_service.create_permissionMB(
        PermissionCreateSchemaMB(
            code="system.inactive_test",
            resource="system",
            action="inactive",
        )
    )

    permission_service.assign_permission_to_roleMB(
        role.id,
        permission.id,
    )

    permission_service.update_permissionMB(
        permission.id,
        PermissionUpdateSchemaMB(
            is_active=False,
        ),
    )

    role_service.assign_role_to_userMB(
        UserRoleAssignmentCreateSchemaMB(
            user_id=permission_test_user.id,
            role_id=role.id,
            scope_type="system",
        )
    )

    effective_permissions = (
        permission_service.get_user_effective_permissionsMB(
            user_id=permission_test_user.id,
            scope_type="system",
        )
    )

    assert all(
        item.code != "system.inactive_test"
        for item in effective_permissions
    )