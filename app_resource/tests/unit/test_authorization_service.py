from app_resource.models.user import UserModelMB
from app_resource.repositories.role_repository import RoleRepositoryMB
from app_resource.schemas.permission import PermissionCreateSchemaMB
from app_resource.schemas.role import (
    RoleCreateSchemaMB,
    UserRoleAssignmentCreateSchemaMB,
)
from app_resource.services.authorization_service import (
    AuthorizationServiceMB,
)
from app_resource.services.permission_service import PermissionServiceMB
from app_resource.services.role_hierarchy_service import (
    RoleHierarchyServiceMB,
)
from app_resource.services.role_service import RoleServiceMB
from app_resource.services.user_permission_service import (
    UserPermissionServiceMB,
)
from app_resource.services.permission_denial_service import (
    PermissionDenialServiceMB,
)
from app_resource.utils.authorization_seed import (
    seed_authorization_dataMB,
)


def create_authorization_test_userMB(
    db_session,
    username: str,
    email: str,
):

    user = UserModelMB(
        username=username,
        email=email,
        hashed_password="test-password-hash",
        first_name="Authorization",
        last_name="Tester",
        is_active=True,
        is_verified=True,
    )

    db_session.add(user)
    db_session.flush()
    db_session.refresh(user)

    return user


def test_user_with_permission_is_authorizedMB(db_session):

    user = create_authorization_test_userMB(
        db_session,
        "authorization_allowed_user",
        "authorization_allowed@example.com",
    )

    role_service = RoleServiceMB(db_session)
    permission_service = PermissionServiceMB(db_session)

    role = role_service.create_roleMB(
        RoleCreateSchemaMB(
            name="User Reader",
            code="authorization_user_reader_test",
            scope_type="system",
        )
    )

    permission = permission_service.create_permissionMB(
        PermissionCreateSchemaMB(
            code="user.read",
            resource="user",
            action="read",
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

    authorization_service = AuthorizationServiceMB(db_session)

    assert authorization_service.has_permissionMB(
        user_id=user.id,
        permission_code="user.read",
    ) is True


def test_user_without_permission_is_deniedMB(db_session):

    user = create_authorization_test_userMB(
        db_session,
        "authorization_denied_user",
        "authorization_denied@example.com",
    )

    authorization_service = AuthorizationServiceMB(db_session)

    assert authorization_service.has_permissionMB(
        user_id=user.id,
        permission_code="user.read",
    ) is False


def test_super_admin_can_access_existing_permissionMB(db_session):

    user = create_authorization_test_userMB(
        db_session,
        "authorization_super_admin",
        "authorization_super_admin@example.com",
    )

    seed_authorization_dataMB(db_session)

    role_repository = RoleRepositoryMB(db_session)

    super_admin_role = role_repository.get_role_by_codeMB(
        "super_admin"
    )

    assert super_admin_role is not None
    assert super_admin_role.is_system is True

    permission_service = PermissionServiceMB(db_session)

    permission = permission_service.create_permissionMB(
        PermissionCreateSchemaMB(
            code="test.super_admin_access",
            resource="test",
            action="access",
        )
    )

    role_service = RoleServiceMB(db_session)

    role_service.assign_role_to_userMB(
        UserRoleAssignmentCreateSchemaMB(
            user_id=user.id,
            role_id=super_admin_role.id,
            scope_type="system",
        )
    )

    authorization_service = AuthorizationServiceMB(db_session)

    assert authorization_service.has_permissionMB(
        user_id=user.id,
        permission_code=permission.code,
    ) is True


def test_course_permission_does_not_apply_to_another_courseMB(
    db_session,
):

    user = create_authorization_test_userMB(
        db_session,
        "authorization_course_user",
        "authorization_course_user@example.com",
    )

    role_service = RoleServiceMB(db_session)
    permission_service = PermissionServiceMB(db_session)

    role = role_service.create_roleMB(
        RoleCreateSchemaMB(
            name="Course Reader Authorization Test",
            code="authorization_course_reader_test",
            scope_type="course",
        )
    )

    permission = permission_service.create_permissionMB(
        PermissionCreateSchemaMB(
            code="course.read",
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
            user_id=user.id,
            role_id=role.id,
            scope_type="course",
            scope_id=10,
        )
    )

    authorization_service = AuthorizationServiceMB(db_session)

    assert authorization_service.has_permissionMB(
        user_id=user.id,
        permission_code="course.read",
        scope_type="course",
        scope_id=10,
    ) is True

    assert authorization_service.has_permissionMB(
        user_id=user.id,
        permission_code="course.read",
        scope_type="course",
        scope_id=20,
    ) is False


def test_direct_user_permission_grants_accessMB(db_session):

    user = create_authorization_test_userMB(
        db_session,
        "authorization_direct_user",
        "authorization_direct_user@example.com",
    )

    permission_service = PermissionServiceMB(db_session)

    permission = permission_service.create_permissionMB(
        PermissionCreateSchemaMB(
            code="assignment.direct_read",
            resource="assignment",
            action="read",
        )
    )

    UserPermissionServiceMB(db_session).grant_permission_to_userMB(
        user_id=user.id,
        permission_id=permission.id,
        scope_type="course",
        scope_id=30,
        grant_reason="Unit test",
    )

    authorization_service = AuthorizationServiceMB(db_session)

    assert authorization_service.check_user_permissionMB(
        user_id=user.id,
        permission_code="assignment.direct_read",
        scope_type="course",
        scope_id=30,
    ) is True


def test_explicit_denial_overrides_super_adminMB(db_session):

    user = create_authorization_test_userMB(
        db_session,
        "authorization_denied_super_admin",
        "authorization_denied_super_admin@example.com",
    )

    seed_authorization_dataMB(db_session)

    role_repository = RoleRepositoryMB(db_session)

    super_admin_role = role_repository.get_role_by_codeMB(
        "super_admin"
    )

    role_service = RoleServiceMB(db_session)

    role_service.assign_role_to_userMB(
        UserRoleAssignmentCreateSchemaMB(
            user_id=user.id,
            role_id=super_admin_role.id,
            scope_type="system",
        )
    )

    permission = PermissionServiceMB(db_session).create_permissionMB(
        PermissionCreateSchemaMB(
            code="test.denied_permission",
            resource="test",
            action="denied",
        )
    )

    PermissionDenialServiceMB(db_session).create_permission_denialMB(
        user_id=user.id,
        permission_id=permission.id,
        scope_type="system",
        reason="Explicit denial test",
    )

    authorization_service = AuthorizationServiceMB(db_session)

    assert authorization_service.check_user_permissionMB(
        user_id=user.id,
        permission_code=permission.code,
        scope_type="system",
    ) is False


def test_parent_role_inherits_child_role_permissionsMB(db_session):

    user = create_authorization_test_userMB(
        db_session,
        "authorization_hierarchy_user",
        "authorization_hierarchy_user@example.com",
    )

    role_service = RoleServiceMB(db_session)
    permission_service = PermissionServiceMB(db_session)

    parent_role = role_service.create_roleMB(
        RoleCreateSchemaMB(
            name="Parent Authorization Role",
            code="authorization_parent_role_test",
            scope_type="system",
        )
    )

    child_role = role_service.create_roleMB(
        RoleCreateSchemaMB(
            name="Child Authorization Role",
            code="authorization_child_role_test",
            scope_type="system",
        )
    )

    permission = permission_service.create_permissionMB(
        PermissionCreateSchemaMB(
            code="test.inherited_read",
            resource="test",
            action="read",
        )
    )

    permission_service.assign_permission_to_roleMB(
        child_role.id,
        permission.id,
    )

    RoleHierarchyServiceMB(db_session).create_role_hierarchyMB(
        parent_role_id=parent_role.id,
        child_role_id=child_role.id,
    )

    role_service.assign_role_to_userMB(
        UserRoleAssignmentCreateSchemaMB(
            user_id=user.id,
            role_id=parent_role.id,
            scope_type="system",
        )
    )

    authorization_service = AuthorizationServiceMB(db_session)

    assert authorization_service.check_user_permissionMB(
        user_id=user.id,
        permission_code="test.inherited_read",
    ) is True


def test_denied_permission_is_not_in_effective_permission_listMB(
    db_session,
):

    user = create_authorization_test_userMB(
        db_session,
        "authorization_effective_denial_user",
        "authorization_effective_denial_user@example.com",
    )

    permission_service = PermissionServiceMB(db_session)

    permission = permission_service.create_permissionMB(
        PermissionCreateSchemaMB(
            code="test.effective_denial",
            resource="test",
            action="read",
        )
    )

    UserPermissionServiceMB(db_session).grant_permission_to_userMB(
        user_id=user.id,
        permission_id=permission.id,
        scope_type="system",
    )

    PermissionDenialServiceMB(db_session).create_permission_denialMB(
        user_id=user.id,
        permission_id=permission.id,
        scope_type="system",
        reason="Remove from effective permission list",
    )

    effective_permissions = (
        AuthorizationServiceMB(db_session).get_user_effective_permissionsMB(
            user_id=user.id,
            scope_type="system",
        )
    )

    assert all(
        item.code != permission.code
        for item in effective_permissions
    )