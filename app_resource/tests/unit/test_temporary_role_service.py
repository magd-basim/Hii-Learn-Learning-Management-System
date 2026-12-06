from types import SimpleNamespace
from unittest.mock import MagicMock

from app_resource.core.audit_middleware import AuditMiddlewareMB


def create_audit_middlewareMB():

    return AuditMiddlewareMB(
        app=MagicMock(),
    )


def create_requestMB(
    method: str,
    path: str,
):

    return SimpleNamespace(
        method=method,
        url=SimpleNamespace(path=path),
    )


def test_login_credentials_are_not_logged_as_completed_loginMB():

    middleware = create_audit_middlewareMB()

    request = create_requestMB(
        "POST",
        "/api/v1/auth/login",
    )

    action = middleware.get_audit_actionMB(
        request,
        200,
    )

    assert action == "LOGIN_CREDENTIALS_ACCEPTED"


def test_two_factor_verification_logs_completed_loginMB():

    middleware = create_audit_middlewareMB()

    request = create_requestMB(
        "POST",
        "/api/v1/auth/login/verify-two-factor",
    )

    action = middleware.get_audit_actionMB(
        request,
        200,
    )

    assert action == "LOGIN_SUCCESS"


def test_failed_two_factor_verification_logs_login_failureMB():

    middleware = create_audit_middlewareMB()

    request = create_requestMB(
        "POST",
        "/api/v1/auth/login/verify-two-factor",
    )

    action = middleware.get_audit_actionMB(
        request,
        401,
    )

    assert action == "LOGIN_FAILURE"


def test_forbidden_request_logs_permission_denialMB():

    middleware = create_audit_middlewareMB()

    request = create_requestMB(
        "POST",
        "/api/v1/roles/assign",
    )

    action = middleware.get_audit_actionMB(
        request,
        403,
    )

    assert action == "PERMISSION_DENIAL"