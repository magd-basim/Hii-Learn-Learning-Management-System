from app_resource.api.dependencies import (
    get_current_authenticated_userMB,
)
from app_resource.models.user import UserModelMB
from app_resource.schemas.permission import PermissionCreateSchemaMB
from app_resource.schemas.role import (
    RoleCreateSchemaMB,
    UserRoleAssignmentCreateSchemaMB,
)

from app_resource.services.permission_denial_service import (
    PermissionDenialServiceMB,
)
from app_resource.services.permission_service import PermissionServiceMB
from app_resource.services.role_service import RoleServiceMB


def create_api_authorization_userMB(
    db_session,
    username: str,
    email: str,
):

    user = UserModelMB(
        username=username,
        email=email,
        hashed_password="test-password-hash",
        first_name="API",
        last_name="Authorization",
        is_active=True,
        is_verified=True,
    )

    db_session.add(user)
    db_session.flush()
    db_session.refresh(user)

    return user


def request_as_userMB(
    client,
    current_user,
    request_method,
    request_url,
):

    previous_override = client.app.dependency_overrides.get(
        get_current_authenticated_userMB
    )

    client.app.dependency_overrides[
        get_current_authenticated_userMB
    ] = lambda: current_user

    try:

        return request_method(request_url)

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


def test_user_read_endpoint_rejects_user_without_permissionMB(
    client,
    db_session,
):

    requester = create_api_authorization_userMB(
        db_session,
        "api_denied_requester",
        "api_denied_requester@example.com",
    )

    target = create_api_authorization_userMB(
        db_session,
        "api_denied_target",
        "api_denied_target@example.com",
    )

    response = request_as_userMB(
        client,
        requester,
        client.get,
        f"/api/v1/users/{target.id}",
    )

    assert response.status_code == 403


def test_user_read_endpoint_allows_user_with_permissionMB(
    client,
    db_session,
):

    requester = create_api_authorization_userMB(
        db_session,
        "api_allowed_requester",
        "api_allowed_requester@example.com",
    )

    target = create_api_authorization_userMB(
        db_session,
        "api_allowed_target",
        "api_allowed_target@example.com",
    )

    role_service = RoleServiceMB(db_session)
    permission_service = PermissionServiceMB(db_session)

    role = role_service.create_roleMB(
        RoleCreateSchemaMB(
            name="API User Reader",
            code="api_user_reader_test",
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
            user_id=requester.id,
            role_id=role.id,
            scope_type="system",
        )
    )

    response = request_as_userMB(
        client,
        requester,
        client.get,
        f"/api/v1/users/{target.id}",
    )

    assert response.status_code == 200
    assert response.json()["id"] == target.id


def test_user_can_read_own_profile_without_user_read_permissionMB(
    client,
    db_session,
):

    requester = create_api_authorization_userMB(
        db_session,
        "api_own_profile_user",
        "api_own_profile_user@example.com",
    )

    response = request_as_userMB(
        client,
        requester,
        client.get,
        f"/api/v1/users/{requester.id}",
    )

    assert response.status_code == 200
    assert response.json()["id"] == requester.id


def test_explicit_denial_overrides_owner_and_permissionMB(
    client,
    db_session,
):

    requester = create_api_authorization_userMB(
        db_session,
        "api_explicit_denial_requester",
        "api_explicit_denial_requester@example.com",
    )

    target = create_api_authorization_userMB(
        db_session,
        "api_explicit_denial_target",
        "api_explicit_denial_target@example.com",
    )

    role_service = RoleServiceMB(db_session)
    permission_service = PermissionServiceMB(db_session)

    role = role_service.create_roleMB(
        RoleCreateSchemaMB(
            name="Explicit Denial Reader",
            code="api_explicit_denial_reader_test",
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
            user_id=requester.id,
            role_id=role.id,
            scope_type="system",
        )
    )

    PermissionDenialServiceMB(db_session).create_permission_denialMB(
        user_id=requester.id,
        permission_id=permission.id,
        scope_type="system",
        reason="Explicit security denial test",
    )

    response = request_as_userMB(
        client,
        requester,
        client.get,
        f"/api/v1/users/{target.id}",
    )

    assert response.status_code == 403
