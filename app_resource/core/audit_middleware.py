
import logging

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from app_resource.database.database import SessionLocal
from app_resource.services.audit_service import AuditServiceMB


logger = logging.getLogger(__name__)


class AuditMiddlewareMB(BaseHTTPMiddleware):

    AUTH_AUDIT_ACTIONS = {
        ("POST", "/api/v1/auth/login"): "LOGIN_CREDENTIALS_ACCEPTED",
        ("POST", "/api/v1/auth/logout"): "LOGOUT",
        ("POST", "/api/v1/auth/logout-all"): "LOGOUT_ALL_SESSIONS",
        ("POST", "/api/v1/auth/refresh"): "TOKEN_REFRESH",
    }

    def get_audit_actionMB(
        self,
        request: Request,
        response: Response,
    ) -> str | None:

        method = request.method.upper()
        path = request.url.path
        status_code = response.status_code

        if (
            status_code == 403
            and not path.startswith("/api/v1/admin/audit-logs")
        ):
            return "PERMISSION_DENIAL"

        # Failed operations must never be logged as completed.
        if status_code >= 400:

            if path in (
                "/api/v1/auth/login",
                "/api/v1/auth/login/verify-two-factor",
            ):
                return "LOGIN_FAILURE"

            if path == "/api/v1/auth/google/callback":
                return "GOOGLE_LOGIN_FAILED"

            if path.startswith("/api/v1/auth/password/"):

                if path.endswith("/reset"):
                    return "PASSWORD_RESET_FAILED"

                if path.endswith("/change"):
                    return "PASSWORD_CHANGE_FAILED"

                if path.endswith("/forgot"):
                    return "PASSWORD_RESET_REQUEST_FAILED"

            if path.startswith("/api/v1/auth/email-verification/"):

                return "EMAIL_VERIFICATION_OPERATION_FAILED"

            if path.startswith("/api/v1/two-factor/"):
                return "TWO_FACTOR_OPERATION_FAILED"

            if path.startswith("/api/v1/auth/sessions"):

                if (
                    method == "DELETE"
                    or path.endswith("/revoke-others")
                ):
                    return "SESSION_MANAGEMENT_FAILED"

            if (
                path.startswith("/api/v1/auth/external-accounts/")
                and method == "DELETE"
            ):
                return "EXTERNAL_ACCOUNT_UNLINK_FAILED"

            if path == "/api/v1/permissions/direct":
                return "DIRECT_PERMISSION_OPERATION_FAILED"

            if path.startswith("/api/v1/permissions/users/"):

                if "/direct/" in path:
                    return "DIRECT_PERMISSION_OPERATION_FAILED"

            if path.startswith("/api/v1/permissions/denials/"):

                return "PERMISSION_DENIAL_OPERATION_FAILED"

            if path == "/api/v1/permissions/denials":
                return "PERMISSION_DENIAL_OPERATION_FAILED"

            if (
                path.startswith("/api/v1/roles/")
                and "/permissions" in path
            ):
                return "ROLE_PERMISSION_OPERATION_FAILED"

            if path.startswith("/api/v1/roles"):
                return "ROLE_MANAGEMENT_FAILED"

            if path.startswith("/api/v1/permissions"):
                return "PERMISSION_MANAGEMENT_FAILED"

            return None

        # Authentication events.
        if (method, path) in self.AUTH_AUDIT_ACTIONS:
            return self.AUTH_AUDIT_ACTIONS[(method, path)]

        if (
            method == "POST"
            and path == "/api/v1/auth/login/verify-two-factor"
        ):
            return None

        # Session management.
        if path.startswith("/api/v1/auth/sessions"):

            if method == "DELETE":
                return "SESSION_REVOKED"

            if (
                method == "POST"
                and path.endswith("/revoke-others")
            ):
                return "OTHER_SESSIONS_REVOKED"

        # Password security.
        if path.startswith("/api/v1/auth/password/"):

            if method == "POST":

                if path.endswith("/forgot"):
                    return "PASSWORD_RESET_REQUESTED"

                if path.endswith("/reset"):
                    return "PASSWORD_RESET_COMPLETED"

                if path.endswith("/change"):
                    return "PASSWORD_CHANGED"

        # Email verification.
        if path.startswith("/api/v1/auth/email-verification/"):

            if method == "POST":

                if path.endswith("/send"):
                    return "EMAIL_VERIFICATION_SENT"

                if path.endswith("/resend"):
                    return "EMAIL_VERIFICATION_RESENT"

                if path.endswith("/confirm"):
                    return "EMAIL_VERIFICATION_COMPLETED"

        # Two-factor authentication.
        if path.startswith("/api/v1/two-factor/"):

            if method == "POST":

                if path.endswith("/setup/totp"):
                    return "TWO_FACTOR_TOTP_SETUP_STARTED"

                if path.endswith("/setup/email"):
                    return "TWO_FACTOR_EMAIL_SETUP_STARTED"

                if path.endswith("/enable"):
                    return "TWO_FACTOR_ENABLED"

                if path.endswith("/disable/request-code"):
                    return "TWO_FACTOR_DISABLE_REQUESTED"

                if path.endswith("/disable"):
                    return "TWO_FACTOR_DISABLED"

                if path.endswith("/recovery-codes/regenerate"):
                    return "RECOVERY_CODES_REGENERATED"

        # Google authentication.
        if path.startswith("/api/v1/auth/google/"):

            if path.endswith("/callback") and method == "GET":
                return "GOOGLE_LOGIN_COMPLETED"

            if path.endswith("/link") and method == "GET":
                return "GOOGLE_ACCOUNT_LINK_STARTED"

        # External account management.
        if (
            path.startswith("/api/v1/auth/external-accounts/")
            and method == "DELETE"
        ):
            return "EXTERNAL_ACCOUNT_UNLINKED"

        # Direct permission management.
        if (
            path == "/api/v1/permissions/direct"
            and method == "POST"
        ):
            return "DIRECT_PERMISSION_GRANTED"

        if (
            path.startswith("/api/v1/permissions/users/")
            and "/direct/" in path
            and method == "DELETE"
        ):
            return "DIRECT_PERMISSION_REVOKED"

        # Explicit permission denial.
        if (
            path == "/api/v1/permissions/denials"
            and method == "POST"
        ):
            return "PERMISSION_DENIAL_CREATED"

        if (
            path.startswith("/api/v1/permissions/denials/")
            and method == "DELETE"
        ):
            return "PERMISSION_DENIAL_REMOVED"

        # Role-permission assignments.
        if (
            path.startswith("/api/v1/roles/")
            and "/permissions" in path
        ):

            if method == "POST":
                return "PERMISSION_ASSIGNED_TO_ROLE"

            if method == "DELETE":
                return "PERMISSION_REMOVED_FROM_ROLE"

        # Role management.
        if path.startswith("/api/v1/roles"):

            if method == "POST" and path.endswith("/assign"):
                return "ROLE_ASSIGNED"

            if method == "DELETE" and "/assignments/" in path:
                return "ROLE_REVOKED"

            if method == "POST":
                return "ROLE_CREATED"

            if method in ("PUT", "PATCH"):
                return "ROLE_UPDATED"

            if method == "DELETE":
                return "ROLE_DELETED"

        # Permission management.
        if path.startswith("/api/v1/permissions"):

            if method == "POST":
                return "PERMISSION_CREATED"

            if method in ("PUT", "PATCH"):
                return "PERMISSION_UPDATED"

            if method == "DELETE":
                return "PERMISSION_DELETED"

        return None

    def get_audit_session_factoryMB(
        self,
        request: Request,
    ):

        return getattr(
            request.app.state,
            "audit_session_factory",
            SessionLocal,
        )

    async def dispatch(
        self,
        request: Request,
        call_next,
    ) -> Response:

        try:

            response = await call_next(request)

        except Exception:

            logger.exception(
                "Unhandled request exception in audit middleware"
            )

            raise

        action = self.get_audit_actionMB(
            request=request,
            response=response,
        )

        if action is None:
            return response

        user_id = getattr(
            request.state,
            "audit_user_id",
            None,
        )

        ip_address = (
            request.client.host
            if request.client
            else None
        )

        session_factory = self.get_audit_session_factoryMB(
            request
        )

        db = session_factory()

        try:

            AuditServiceMB(db).record_user_actionMB(
                user_id=user_id,
                action=action,
                resource_type="http_request",
                resource_id=request.url.path,
                description=(
                    f"Method: {request.method}; "
                    f"Path: {request.url.path}; "
                    f"Status: {response.status_code}"
                ),
                ip_address=ip_address,
            )

        except Exception:

            db.rollback()

            logger.exception(
                "Failed to record audit event"
            )

        finally:

            db.close()

        return response
