from app_resource.models.user import UserModelMB
from app_resource.schemas.permission import (
    PermissionCreateSchemaMB,
    PermissionUpdateSchemaMB,
)
from app_resource.schemas.role import (
    RoleCreateSchemaMB,
    RoleUpdateSchemaMB,
    UserRoleAssignmentCreateSchemaMB,
)
from app_resource.services.permission_service import PermissionServiceMB
from app_resource.services.role_service import RoleServiceMB


def create_permission_management_userMB(db_session):

    user = UserModelMB(
        username="permission_management_user",
        email="permission_management_user@example.com",
        hashed_password="test-password-hash",
        first_name="Permission",
        last_name="Management",
        is_active=True,
        is_verified=True,
    )

    db_session.add(user)
    db_session.flush()
    db_session.refresh(user)

    return user


def test_role_permissions_are_returnedMB(db_session):

    role_service = RoleServiceMB(db_session)
    permission_service = PermissionServiceMB(db_session)

    role = role_service.create_roleMB(
        RoleCreateSchemaMB(
            name="Course Content Manager",
            code="course_content_manager_integration",
            scope_type="course",
        )
    )

    first_permission = permission_service.create_permissionMB(
        PermissionCreateSchemaMB(
            code="course.read_integration",
            resource="course",
            action="read",
        )
    )

    second_permission = permission_service.create_permissionMB(
        PermissionCreateSchemaMB(
            code="course.update_integration",
            resource="course",
            action="update",
        )
    )

    permission_service.assign_permission_to_roleMB(
        role.id,
        first_permission.id,
    )

    permission_service.assign_permission_to_roleMB(
        role.id,
        second_permission.id,
    )

    permissions = permission_service.get_role_permissionsMB(
        role_id=role.id,
        active_only=True,
    )

    permission_codes = {
        permission.code for permission in permissions
    }

    assert permission_codes == {
        "course.read_integration",
        "course.update_integration",
    }


def test_system_permissions_are_included_in_course_scopeMB(
    db_session,
):

    user = create_permission_management_userMB(db_session)

    role_service = RoleServiceMB(db_session)
    permission_service = PermissionServiceMB(db_session)

    system_role = role_service.create_roleMB(
        RoleCreateSchemaMB(
            name="System Support",
            code="system_support_integration",
            scope_type="system",
        )
    )

    course_role = role_service.create_roleMB(
        RoleCreateSchemaMB(
            name="Course Instructor",
            code="course_instructor_integration",
            scope_type="course",
        )
    )

    system_permission = permission_service.create_permissionMB(
        PermissionCreateSchemaMB(
            code="system.support_integration",
            resource="system",
            action="support",
        )
    )

    course_permission = permission_service.create_permissionMB(
        PermissionCreateSchemaMB(
            code="course.manage_integration",
            resource="course",
            action="manage",
        )
    )

    permission_service.assign_permission_to_roleMB(
        system_role.id,
        system_permission.id,
    )

    permission_service.assign_permission_to_roleMB(
        course_role.id,
        course_permission.id,
    )

    role_service.assign_role_to_userMB(
        UserRoleAssignmentCreateSchemaMB(
            user_id=user.id,
            role_id=system_role.id,
            scope_type="system",
        )
    )

    role_service.assign_role_to_userMB(
        UserRoleAssignmentCreateSchemaMB(
            user_id=user.id,
            role_id=course_role.id,
            scope_type="course",
            scope_id=15,
        )
    )

    effective_permissions = (
        permission_service.get_user_effective_permissionsMB(
            user_id=user.id,
            scope_type="course",
            scope_id=15,
        )
    )

    permission_codes = {
        permission.code
        for permission in effective_permissions
    }

    assert permission_codes == {
        "system.support_integration",
        "course.manage_integration",
    }


def test_permissions_from_another_course_are_not_includedMB(
    db_session,
):

    user = create_permission_management_userMB(db_session)

    role_service = RoleServiceMB(db_session)
    permission_service = PermissionServiceMB(db_session)

    first_course_role = role_service.create_roleMB(
        RoleCreateSchemaMB(
            name="First Course Instructor",
            code="first_course_instructor_integration",
            scope_type="course",
        )
    )

    second_course_role = role_service.create_roleMB(
        RoleCreateSchemaMB(
            name="Second Course Instructor",
            code="second_course_instructor_integration",
            scope_type="course",
        )
    )

    first_permission = permission_service.create_permissionMB(
        PermissionCreateSchemaMB(
            code="course.first_manage_integration",
            resource="course",
            action="manage_first",
        )
    )

    second_permission = permission_service.create_permissionMB(
        PermissionCreateSchemaMB(
            code="course.second_manage_integration",
            resource="course",
            action="manage_second",
        )
    )

    permission_service.assign_permission_to_roleMB(
        first_course_role.id,
        first_permission.id,
    )

    permission_service.assign_permission_to_roleMB(
        second_course_role.id,
        second_permission.id,
    )

    role_service.assign_role_to_userMB(
        UserRoleAssignmentCreateSchemaMB(
            user_id=user.id,
            role_id=first_course_role.id,
            scope_type="course",
            scope_id=10,
        )
    )

    role_service.assign_role_to_userMB(
        UserRoleAssignmentCreateSchemaMB(
            user_id=user.id,
            role_id=second_course_role.id,
            scope_type="course",
            scope_id=20,
        )
    )

    effective_permissions = (
        permission_service.get_user_effective_permissionsMB(
            user_id=user.id,
            scope_type="course",
            scope_id=10,
        )
    )

    permission_codes = {
        permission.code
        for permission in effective_permissions
    }

    assert permission_codes == {
        "course.first_manage_integration",
    }


def test_inactive_role_does_not_contribute_permissionsMB(
    db_session,
):

    user = create_permission_management_userMB(db_session)

    role_service = RoleServiceMB(db_session)
    permission_service = PermissionServiceMB(db_session)

    role = role_service.create_roleMB(
        RoleCreateSchemaMB(
            name="Inactive Permission Role",
            code="inactive_permission_role_integration",
            scope_type="system",
        )
    )

    permission = permission_service.create_permissionMB(
        PermissionCreateSchemaMB(
            code="system.inactive_role_permission",
            resource="system",
            action="inactive_role",
        )
    )

    permission_service.assign_permission_to_roleMB(
        role.id,
        permission.id,
    )

    role_service.assign_role_to_userMB(
        UserRoleAssignmentCreateSchemaMB(
            user_id=user.id,
            role_id=role.id,
            scope_type="system",
        )
    )

    role_service.update_roleMB(
        role.id,
        RoleUpdateSchemaMB(
            is_active=False,
        ),
    )

    effective_permissions = (
        permission_service.get_user_effective_permissionsMB(
            user_id=user.id,
            scope_type="system",
        )
    )

    assert all(
        item.code != "system.inactive_role_permission"
        for item in effective_permissions
    )


def test_inactive_permission_is_excluded_from_role_permissionsMB(
    db_session,
):

    role_service = RoleServiceMB(db_session)
    permission_service = PermissionServiceMB(db_session)

    role = role_service.create_roleMB(
        RoleCreateSchemaMB(
            name="Permission Status Role",
            code="permission_status_role_integration",
            scope_type="system",
        )
    )

    permission = permission_service.create_permissionMB(
        PermissionCreateSchemaMB(
            code="system.disabled_permission",
            resource="system",
            action="disabled",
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

    active_permissions = permission_service.get_role_permissionsMB(
        role_id=role.id,
        active_only=True,
    )

    assert all(
        item.code != "system.disabled_permission"
        for item in active_permissions
    )