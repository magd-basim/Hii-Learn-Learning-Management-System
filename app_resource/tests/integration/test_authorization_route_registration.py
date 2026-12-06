
from app_resource.main import app


def test_role_management_routes_are_registeredMB():

    paths = app.openapi()["paths"]

    assert "/api/v1/roles" in paths
    assert "/api/v1/roles/{role_id}" in paths
    assert "/api/v1/roles/assign" in paths
    assert "/api/v1/roles/assignments/{assignment_id}" in paths


def test_permission_management_routes_are_registeredMB():

    paths = app.openapi()["paths"]

    assert "/api/v1/permissions" in paths
    assert "/api/v1/permissions/{permission_id}" in paths


def test_role_permission_assignment_routes_are_registeredMB():

    paths = app.openapi()["paths"]

    assert "/api/v1/roles/{role_id}/permissions" in paths

    assert (
        "/api/v1/roles/{role_id}/permissions/{permission_id}"
        in paths
    )


def test_current_user_permissions_route_is_registeredMB():

    paths = app.openapi()["paths"]

    assert "/api/v1/users/me/permissions" in paths


def test_direct_permission_routes_are_registeredMB():

    paths = app.openapi()["paths"]

    assert "/api/v1/permissions/direct" in paths

    assert (
        "/api/v1/permissions/users/{user_id}/direct"
        in paths
    )

    assert (
        "/api/v1/permissions/users/{user_id}/direct/{permission_id}"
        in paths
    )


def test_permission_denial_routes_are_registeredMB():

    paths = app.openapi()["paths"]

    assert "/api/v1/permissions/denials" in paths

    assert (
        "/api/v1/permissions/denials/{user_id}/{permission_id}"
        in paths
    )


def test_audit_log_routes_are_registeredMB():

    paths = app.openapi()["paths"]

    assert "/api/v1/admin/audit-logs" in paths

    assert (
        "/api/v1/admin/audit-logs/users/{user_id}"
        in paths
    )


def test_role_assignment_route_supports_postMB():

    paths = app.openapi()["paths"]

    assert "post" in paths[
        "/api/v1/roles/assign"
    ]


def test_role_assignment_removal_route_supports_deleteMB():

    paths = app.openapi()["paths"]

    assert "delete" in paths[
        "/api/v1/roles/assignments/{assignment_id}"
    ]


def test_direct_permission_grant_route_supports_postMB():

    paths = app.openapi()["paths"]

    assert "post" in paths[
        "/api/v1/permissions/direct"
    ]


def test_permission_denial_route_supports_postMB():

    paths = app.openapi()["paths"]

    assert "post" in paths[
        "/api/v1/permissions/denials"
    ]
