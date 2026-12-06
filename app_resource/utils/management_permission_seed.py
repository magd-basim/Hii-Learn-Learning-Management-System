from app_resource.main import app


def get_registered_routesMB():

    registered_routes = {}

    for route in app.routes:

        path = getattr(route, "path", None)
        methods = getattr(route, "methods", None)

        if not path or not methods:
            continue

        registered_routes[path] = methods

    return registered_routes


def test_role_management_routes_are_registeredMB():

    routes = get_registered_routesMB()

    expected_routes = {
        "/api/v1/roles": {"GET", "POST"},
        "/api/v1/roles/{role_id}": {"GET", "PUT", "DELETE"},
        "/api/v1/roles/assign": {"POST"},
        "/api/v1/roles/assignments/{assignment_id}": {"DELETE"},
    }

    for path, expected_methods in expected_routes.items():

        assert path in routes

        assert expected_methods.issubset(
            routes[path]
        )


def test_permission_management_routes_are_registeredMB():

    routes = get_registered_routesMB()

    expected_routes = {
        "/api/v1/permissions": {"GET"},
        "/api/v1/permissions/{permission_id}": {"GET"},
        "/api/v1/roles/{role_id}/permissions": {"POST"},
        "/api/v1/roles/{role_id}/permissions/{permission_id}": {
            "DELETE"
        },
        "/api/v1/users/me/permissions": {"GET"},
    }

    for path, expected_methods in expected_routes.items():

        assert path in routes

        assert expected_methods.issubset(
            routes[path]
        )


def test_audit_log_routes_are_registeredMB():

    routes = get_registered_routesMB()

    expected_routes = {
        "/api/v1/admin/audit-logs": {"GET"},
        "/api/v1/admin/audit-logs/users/{user_id}": {"GET"},
    }

    for path, expected_methods in expected_routes.items():

        assert path in routes

        assert expected_methods.issubset(
            routes[path]
        )