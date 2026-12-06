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


def create_responseMB(status_code: int):

    return SimpleNamespace(
        status_code=status_code,
    )


def test_login_credentials_are_logged_as_acceptedMB():

    middleware = create_audit_middlewareMB()

    request = create_requestMB(
        "POST",
        "/api/v1/auth/login",
    )

    action = middleware.get_audit_actionMB(
        request,
        create_responseMB(200),
    )

    assert action == "LOGIN_CREDENTIALS_ACCEPTED"


def test_failed_login_is_logged_as_failureMB():

    middleware = create_audit_middlewareMB()

    request = create_requestMB(
        "POST",
        "/api/v1/auth/login",
    )

    action = middleware.get_audit_actionMB(
        request,
        create_responseMB(401),
    )

    assert action == "LOGIN_FAILURE"


def test_successful_two_factor_login_is_not_logged_twiceMB():

    middleware = create_audit_middlewareMB()

    request = create_requestMB(
        "POST",
        "/api/v1/auth/login/verify-two-factor",
    )

    action = middleware.get_audit_actionMB(
        request,
        create_responseMB(200),
    )

    assert action is None


def test_failed_two_factor_verification_is_loggedMB():

    middleware = create_audit_middlewareMB()

    request = create_requestMB(
        "POST",
        "/api/v1/auth/login/verify-two-factor",
    )

    action = middleware.get_audit_actionMB(
        request,
        create_responseMB(401),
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
        create_responseMB(403),
    )

    assert action == "PERMISSION_DENIAL"


def test_audit_log_read_is_not_logged_as_permission_denialMB():

    middleware = create_audit_middlewareMB()

    request = create_requestMB(
        "GET",
        "/api/v1/admin/audit-logs",
    )

    action = middleware.get_audit_actionMB(
        request,
        create_responseMB(403),
    )

    assert action is None


def test_role_assignment_is_loggedMB():

    middleware = create_audit_middlewareMB()

    request = create_requestMB(
        "POST",
        "/api/v1/roles/assign",
    )

    action = middleware.get_audit_actionMB(
        request,
        create_responseMB(201),
    )

    assert action == "ROLE_ASSIGNED"


def test_role_permission_assignment_is_not_logged_as_role_creationMB():

    middleware = create_audit_middlewareMB()

    request = create_requestMB(
        "POST",
        "/api/v1/roles/10/permissions",
    )

    action = middleware.get_audit_actionMB(
        request,
        create_responseMB(201),
    )

    assert action == "PERMISSION_ASSIGNED_TO_ROLE"


def test_role_permission_removal_is_loggedMB():

    middleware = create_audit_middlewareMB()

    request = create_requestMB(
        "DELETE",
        "/api/v1/roles/10/permissions/20",
    )

    action = middleware.get_audit_actionMB(
        request,
        create_responseMB(200),
    )

    assert action == "PERMISSION_REMOVED_FROM_ROLE"