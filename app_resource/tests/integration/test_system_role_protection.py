from app_resource.api.dependencies import (
    get_current_authenticated_userMB,
)
from app_resource.models.role import RoleModelMB
from app_resource.models.user import UserModelMB
from app_resource.repositories.role_repository import RoleRepositoryMB
from app_resource.schemas.permission import PermissionCreateSchemaMB
from app_resource.schemas.role import (
    UserRoleAssignmentCreateSchemaMB,
)
from app_resource.services.permission_service import PermissionServiceMB
from app_resource.services.role_service import RoleServiceMB
from app_resource.utils.authorization_seed import (
    seed_authorization_dataMB,
)
from app_resource.utils.management_permission_seed import (
    initialize_management_permissionsMB,
)


def create_security_test_userMB(
    db_session,
    username: str,
):

    user = UserModelMB(
        username=username,
        email=f"{username}@example.com",
        hashed_password="test-password-hash",
        first_name="Security",
        last_name="Tester",
        is_active=True,
        is_verified=True,
    )

    db_session.add(user)
    db_session.flush()

    return user


def create_custom_system_roleMB(
    db_session,
    code: str,
):

    role = RoleModelMB(
        name=code.replace("_", " ").title(),
        code=code,
        description="Custom system role for security tests",
        scope_type="system",
        is_system=False,
        is_active=True,
    )

    db_session.add(role)
    db_session.flush()

    return role


def prepare_admin_contextMB(
    client,
    db_session,
    username: str,
):

    seed_authorization_dataMB(db_session)
    initialize_management_permissionsMB(db_session)

    admin_user = create_security_test_userMB(
        db_session,
        username,
    )

    role_repository = RoleRepositoryMB(db_session)

    admin_role = role_repository.get_role_by_codeMB(
        "admin"
    )

    RoleServiceMB(db_session).assign_role_to_userMB(
        UserRoleAssignmentCreateSchemaMB(
            user_id=admin_user.id,
            role_id=admin_role.id,
            scope_type="system",
        )
    )

    client.app.dependency_overrides[
        get_current_authenticated_userMB
    ] = lambda: admin_user

    return admin_user


def test_admin_cannot_assign_super_admin_roleMB(
    client,
    db_session,
):

    prepare_admin_contextMB(
        client,
        db_session,
        "security_admin_assign_test",
    )

    target_user = create_security_test_userMB(
        db_session,
        "security_target_assign_test",
    )

    role_repository = RoleRepositoryMB(db_session)

    super_admin_role = role_repository.get_role_by_codeMB(
        "super_admin"
    )

    response = client.post(
        "/api/v1/roles/assign",
        json={
            "user_id": target_user.id,
            "role_id": super_admin_role.id,
            "scope_type": "system",
            "scope_id": None,
        },
    )

    assert response.status_code == 403


def test_admin_cannot_assign_custom_system_roleMB(
    client,
    db_session,
):

    prepare_admin_contextMB(
        client,
        db_session,
        "security_admin_custom_assign_test",
    )

    target_user = create_security_test_userMB(
        db_session,
        "security_target_custom_assign_test",
    )

    custom_role = create_custom_system_roleMB(
        db_session,
        "custom_system_role_assign_test",
    )

    response = client.post(
        "/api/v1/roles/assign",
        json={
            "user_id": target_user.id,
            "role_id": custom_role.id,
            "scope_type": "system",
            "scope_id": None,
        },
    )

    assert response.status_code == 403


def test_admin_cannot_update_system_roleMB(
    client,
    db_session,
):

    prepare_admin_contextMB(
        client,
        db_session,
        "security_admin_update_test",
    )

    role_repository = RoleRepositoryMB(db_session)

    admin_role = role_repository.get_role_by_codeMB(
        "admin"
    )

    response = client.put(
        f"/api/v1/roles/{admin_role.id}",
        json={
            "description": "Modified by regular admin",
        },
    )

    assert response.status_code == 403


def test_admin_cannot_update_custom_system_roleMB(
    client,
    db_session,
):

    prepare_admin_contextMB(
        client,
        db_session,
        "security_admin_custom_update_test",
    )

    custom_role = create_custom_system_roleMB(
        db_session,
        "custom_system_role_update_test",
    )

    response = client.put(
        f"/api/v1/roles/{custom_role.id}",
        json={
            "description": "Modified by regular admin",
        },
    )

    assert response.status_code == 403


def test_admin_cannot_assign_permission_to_system_roleMB(
    client,
    db_session,
):

    prepare_admin_contextMB(
        client,
        db_session,
        "security_admin_permission_test",
    )

    role_repository = RoleRepositoryMB(db_session)

    admin_role = role_repository.get_role_by_codeMB(
        "admin"
    )

    permission = PermissionServiceMB(db_session).create_permissionMB(
        PermissionCreateSchemaMB(
            code="security.system_role_test",
            resource="security",
            action="test",
        )
    )

    response = client.post(
        (
            f"/api/v1/roles/{admin_role.id}/permissions"
            f"?permission_id={permission.id}"
        ),
    )

    assert response.status_code == 403


def test_admin_cannot_assign_permission_to_custom_system_roleMB(
    client,
    db_session,
):

    prepare_admin_contextMB(
        client,
        db_session,
        "security_admin_custom_permission_test",
    )

    custom_role = create_custom_system_roleMB(
        db_session,
        "custom_system_role_permission_test",
    )

    permission = PermissionServiceMB(db_session).create_permissionMB(
        PermissionCreateSchemaMB(
            code="security.custom_system_permission_test",
            resource="security",
            action="test",
        )
    )

    response = client.post(
        (
            f"/api/v1/roles/{custom_role.id}/permissions"
            f"?permission_id={permission.id}"
        ),
    )

    assert response.status_code == 403


def test_admin_can_assign_default_course_roleMB(
    client,
    db_session,
):

    prepare_admin_contextMB(
        client,
        db_session,
        "security_admin_course_role_test",
    )

    target_user = create_security_test_userMB(
        db_session,
        "security_target_course_role_test",
    )

    role_repository = RoleRepositoryMB(db_session)

    instructor_role = role_repository.get_role_by_codeMB(
        "instructor"
    )

    assert instructor_role.is_system is True
    assert instructor_role.scope_type == "course"

    response = client.post(
        "/api/v1/roles/assign",
        json={
            "user_id": target_user.id,
            "role_id": instructor_role.id,
            "scope_type": "course",
            "scope_id": 100,
        },
    )

    assert response.status_code == 201
    assert response.json()["role_id"] == instructor_role.id
    assert response.json()["scope_id"] == 100