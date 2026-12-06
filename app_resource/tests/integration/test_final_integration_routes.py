from app_resource.main import app


def test_authentication_and_security_routes_registeredMB():

    paths = app.openapi()["paths"]

    expected_routes = [
        "/api/v1/auth/register",
        "/api/v1/auth/login",
        "/api/v1/auth/login/verify-two-factor",
        "/api/v1/auth/refresh",
        "/api/v1/auth/logout",
        "/api/v1/auth/logout-all",
        "/api/v1/auth/email-verification/send",
        "/api/v1/auth/email-verification/confirm",
        "/api/v1/auth/email-verification/resend",
        "/api/v1/auth/password/forgot",
        "/api/v1/auth/password/reset",
        "/api/v1/auth/password/change",
        "/api/v1/auth/sessions",
        "/api/v1/auth/sessions/{session_key}",
        "/api/v1/auth/sessions/revoke-others",
        "/api/v1/two-factor/status",
        "/api/v1/two-factor/setup/totp",
        "/api/v1/two-factor/setup/email",
        "/api/v1/two-factor/enable",
        "/api/v1/two-factor/disable",
        "/api/v1/admin/audit-logs",
    ]

    for route in expected_routes:
        assert route in paths, f"Missing API route: {route}"


def test_session_routes_have_expected_methodsMB():

    paths = app.openapi()["paths"]

    assert "get" in paths["/api/v1/auth/sessions"]

    assert "delete" in paths[
        "/api/v1/auth/sessions/{session_key}"
    ]

    assert "post" in paths[
        "/api/v1/auth/sessions/revoke-others"
    ]