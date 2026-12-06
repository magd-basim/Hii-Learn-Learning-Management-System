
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
from app_resource.services.role_service import RoleServiceMB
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

    result = authorization_service.has_permissionMB(
        user_id=user.id,
        permission_code="user.read",
    )

    assert result is True


def test_user_without_permission_is_deniedMB(db_session):

    user = create_authorization_test_userMB(
        db_session,
        "authorization_denied_user",
        "authorization_denied@example.com",
    )

    authorization_service = AuthorizationServiceMB(db_session)

    result = authorization_service.has_permissionMB(
        user_id=user.id,
        permission_code="user.read",
    )

    assert result is False


def test_super_admin_has_all_permissionsMB(db_session):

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

    role_service = RoleServiceMB(db_session)

    role_service.assign_role_to_userMB(
        UserRoleAssignmentCreateSchemaMB(
            user_id=user.id,
            role_id=super_admin_role.id,
            scope_type="system",
        )
    )

    authorization_service = AuthorizationServiceMB(db_session)

    result = authorization_service.has_permissionMB(
        user_id=user.id,
        permission_code="any.permission",
    )

    assert result is True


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

    first_course_result = authorization_service.has_permissionMB(
        user_id=user.id,
        permission_code="course.read",
        scope_type="course",
        scope_id=10,
    )

    second_course_result = authorization_service.has_permissionMB(
        user_id=user.id,
        permission_code="course.read",
        scope_type="course",
        scope_id=20,
    )

    assert first_course_result is True
    assert second_course_result is False
