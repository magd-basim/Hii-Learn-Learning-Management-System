
from app_resource.main import app


def test_role_management_routes_are_registered():
    paths = app.openapi()["paths"]

    assert "/api/v1/roles" in paths
    assert "/api/v1/roles/{role_id}" in paths
    assert "/api/v1/roles/assign" in paths
    assert "/api/v1/roles/assignments/{assignment_id}" in paths


def test_permission_management_routes_are_registered():
    paths = app.openapi()["paths"]

    assert "/api/v1/permissions" in paths
    assert "/api/v1/permissions/{permission_id}" in paths


def test_role_permission_assignment_routes_are_registered():
    paths = app.openapi()["paths"]

    assert "/api/v1/roles/{role_id}/permissions" in paths

    assert (
        "/api/v1/roles/{role_id}/permissions/{permission_id}"
        in paths
    )


def test_current_user_permissions_route_is_registered():
    paths = app.openapi()["paths"]

    assert "/api/v1/users/me/permissions" in paths
