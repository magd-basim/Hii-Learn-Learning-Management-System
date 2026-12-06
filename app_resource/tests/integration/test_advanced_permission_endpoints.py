
from app_resource.api.dependencies import (
    get_current_authenticated_userMB,
)

from app_resource.main import app

from app_resource.models.user import UserModelMB

from app_resource.schemas.role import (
    UserRoleAssignmentCreateSchemaMB,
)

from app_resource.repositories.role_repository import (
    RoleRepositoryMB,
)

from app_resource.repositories.permission_repository import (
    PermissionRepositoryMB,
)

from app_resource.services.role_service import RoleServiceMB

from app_resource.services.authorization_service import (
    AuthorizationServiceMB,
)

from app_resource.utils.authorization_seed import (
    initialize_authorization_dataMB,
)


def create_permission_test_userMB(
    db_session,
    username,
    email,
):

    user = UserModelMB(
        username=username,
        email=email,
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


def request_as_permission_userMB(
    client,
    current_user,
    request_method,
    request_url,
    **kwargs,
):

    previous_override = client.app.dependency_overrides.get(
        get_current_authenticated_userMB
    )

    client.app.dependency_overrides[
        get_current_authenticated_userMB
    ] = lambda: current_user

    try:

        return request_method(
            request_url,
            **kwargs,
        )

    finally:

        if previous_override is None:

            client.app.dependency_overrides.pop(
                get_current_authenticated_userMB,
                None,
            )

        else:

            client.app.dependency_overrides[
                get_current_authenticated_userMB
            ] = previous_override


def prepare_permission_test_dataMB(db_session):

    initialize_authorization_dataMB(db_session)

    admin_user = create_permission_test_userMB(
        db_session,
        "direct_permission_admin",
        "direct_permission_admin@example.com",
    )

    target_user = create_permission_test_userMB(
        db_session,
        "direct_permission_target",
        "direct_permission_target@example.com",
    )

    role_repository = RoleRepositoryMB(db_session)

    admin_role = role_repository.get_role_by_codeMB(
        "admin"
    )

    role_service = RoleServiceMB(db_session)

    role_service.assign_role_to_userMB(
        assignment_data=UserRoleAssignmentCreateSchemaMB(
            user_id=admin_user.id,
            role_id=admin_role.id,
            scope_type="system",
        )
    )

    permission_repository = PermissionRepositoryMB(
        db_session
    )

    test_permission = (
        permission_repository.get_permission_by_codeMB(
            "assignment.read"
        )
    )

    assert test_permission is not None

    return admin_user, target_user, test_permission


def test_admin_can_grant_direct_course_permissionMB(
    client,
    db_session,
):

    admin_user, target_user, permission = (
        prepare_permission_test_dataMB(db_session)
    )

    response = request_as_permission_userMB(
        client,
        admin_user,
        client.post,
        "/api/v1/permissions/direct",
        json={
            "user_id": target_user.id,
            "permission_id": permission.id,
            "scope_type": "course",
            "scope_id": 100,
            "grant_reason": "Temporary assignment access",
        },
    )

    assert response.status_code == 201

    assert response.json()["user_id"] == target_user.id
    assert response.json()["permission_id"] == permission.id
    assert response.json()["scope_id"] == 100

    authorization_service = AuthorizationServiceMB(
        db_session
    )

    assert authorization_service.check_user_permissionMB(
        user_id=target_user.id,
        permission_code="assignment.read",
        scope_type="course",
        scope_id=100,
    ) is True


def test_admin_can_create_permission_denialMB(
    client,
    db_session,
):

    admin_user, target_user, permission = (
        prepare_permission_test_dataMB(db_session)
    )

    response = request_as_permission_userMB(
        client,
        admin_user,
        client.post,
        "/api/v1/permissions/denials",
        json={
            "user_id": target_user.id,
            "permission_id": permission.id,
            "scope_type": "course",
            "scope_id": 100,
            "reason": "Security policy restriction",
        },
    )

    assert response.status_code == 201

    assert response.json()["user_id"] == target_user.id

    assert response.json()["reason"] == (
        "Security policy restriction"
    )


def test_deny_rule_overrides_direct_permissionMB(
    client,
    db_session,
):

    admin_user, target_user, permission = (
        prepare_permission_test_dataMB(db_session)
    )

    grant_response = request_as_permission_userMB(
        client,
        admin_user,
        client.post,
        "/api/v1/permissions/direct",
        json={
            "user_id": target_user.id,
            "permission_id": permission.id,
            "scope_type": "course",
            "scope_id": 100,
        },
    )

    assert grant_response.status_code == 201

    denial_response = request_as_permission_userMB(
        client,
        admin_user,
        client.post,
        "/api/v1/permissions/denials",
        json={
            "user_id": target_user.id,
            "permission_id": permission.id,
            "scope_type": "course",
            "scope_id": 100,
            "reason": "Explicit security denial",
        },
    )

    assert denial_response.status_code == 201

    authorization_service = AuthorizationServiceMB(
        db_session
    )

    assert authorization_service.check_user_permissionMB(
        user_id=target_user.id,
        permission_code="assignment.read",
        scope_type="course",
        scope_id=100,
    ) is False


def test_admin_cannot_grant_system_scoped_permissionMB(
    client,
    db_session,
):

    admin_user, target_user, permission = (
        prepare_permission_test_dataMB(db_session)
    )

    response = request_as_permission_userMB(
        client,
        admin_user,
        client.post,
        "/api/v1/permissions/direct",
        json={
            "user_id": target_user.id,
            "permission_id": permission.id,
            "scope_type": "system",
            "scope_id": None,
        },
    )

    assert response.status_code == 403


def test_admin_can_revoke_direct_course_permissionMB(
    client,
    db_session,
):

    admin_user, target_user, permission = (
        prepare_permission_test_dataMB(db_session)
    )

    grant_response = request_as_permission_userMB(
        client,
        admin_user,
        client.post,
        "/api/v1/permissions/direct",
        json={
            "user_id": target_user.id,
            "permission_id": permission.id,
            "scope_type": "course",
            "scope_id": 100,
        },
    )

    assert grant_response.status_code == 201

    revoke_response = request_as_permission_userMB(
        client,
        admin_user,
        client.delete,
        (
            f"/api/v1/permissions/users/{target_user.id}"
            f"/direct/{permission.id}"
        ),
        params={
            "scope_type": "course",
            "scope_id": 100,
        },
    )

    assert revoke_response.status_code == 200

    authorization_service = AuthorizationServiceMB(
        db_session
    )

    assert authorization_service.check_user_permissionMB(
        user_id=target_user.id,
        permission_code="assignment.read",
        scope_type="course",
        scope_id=100,
    ) is False


def test_advanced_permission_routes_are_registeredMB():

    paths = app.openapi()["paths"]

    expected_routes = [
        "/api/v1/permissions/direct",
        "/api/v1/permissions/users/{user_id}/direct",
        "/api/v1/permissions/users/{user_id}/direct/{permission_id}",
        "/api/v1/permissions/denials",
        "/api/v1/permissions/denials/{user_id}/{permission_id}",
    ]

    for route in expected_routes:

        assert route in paths, (
            f"Missing advanced authorization route: {route}"
        )
