import logging

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

from app_resource.database.database import SessionLocal
from app_resource.core.security import decode_access_tokenMB
from app_resource.services.audit_service import AuditServiceMB


logger = logging.getLogger(__name__)


class AuditMiddlewareMB(BaseHTTPMiddleware):

    def get_audit_actionMB(
        self,
        request: Request,
        status_code: int,
    ):

        method = request.method.upper()
        path = request.url.path

        if status_code == 403 and "/admin/audit-logs" not in path:
            return "PERMISSION_DENIAL"

        if path.endswith("/auth/login") and method == "POST":
            return (
                "LOGIN_CREDENTIALS_ACCEPTED"
                if status_code < 400
                else "LOGIN_FAILURE"
            )

        if (
            path.endswith("/auth/login/verify-two-factor")
            and method == "POST"
        ):
            return (
                "LOGIN_SUCCESS"
                if status_code < 400
                else "LOGIN_FAILURE"
            )

        if path.endswith("/auth/logout") and method == "POST":
            return "LOGOUT"

        if path.endswith("/auth/logout-all") and method == "POST":
            return "LOGOUT_ALL"

        if path.endswith("/auth/password/change") and method == "POST":
            return "PASSWORD_CHANGE"

        if path.endswith("/auth/password/reset") and method == "POST":
            return "PASSWORD_RESET"

        if (
            path.endswith("/auth/email-verification/confirm")
            and method == "POST"
        ):
            return "EMAIL_VERIFICATION"

        if path.endswith("/auth/2fa/enable") and method == "POST":
            return "TWO_FACTOR_ENABLE"

        if path.endswith("/auth/2fa/disable") and method == "POST":
            return "TWO_FACTOR_DISABLE"

        if path.endswith("/roles/assign") and method == "POST":
            return "ROLE_ASSIGNMENT"

        if (
            "/roles/assignments/" in path
            and method == "DELETE"
        ):
            return "ROLE_REMOVAL"

        if (
            "/roles/" in path
            and "/permissions" in path
            and method == "POST"
        ):
            return "PERMISSION_ASSIGNMENT"

        if (
            "/roles/" in path
            and "/permissions/" in path
            and method == "DELETE"
        ):
            return "PERMISSION_REMOVAL"

        return None

    def get_user_idMB(self, request: Request):

        user_id = getattr(
            request.state,
            "audit_user_id",
            None,
        )

        if user_id is not None:
            return user_id

        authorization_header = request.headers.get(
            "authorization",
            "",
        )

        if not authorization_header.startswith("Bearer "):
            return None

        access_token = authorization_header[7:]

        try:
            payload = decode_access_tokenMB(access_token)

            if payload.get("type") != "access":
                return None

            return int(payload.get("sub"))

        except Exception:
            return None

    def get_resource_informationMB(
        self,
        request: Request,
    ):

        path = request.url.path
        segments = path.strip("/").split("/")

        if "roles" in segments:
            return "role", None

        if "permissions" in segments:
            return "permission", None

        if "sessions" in segments:
            return "session", None

        if "users" in segments:
            return "user", None

        if "audit-logs" in segments:
            return "audit_log", None

        return None, None

    async def dispatch(
        self,
        request: Request,
        call_next,
    ):

        response = await call_next(request)

        action = self.get_audit_actionMB(
            request,
            response.status_code,
        )

        if action is None:
            return response

        db = SessionLocal()

        try:
            user_id = self.get_user_idMB(request)

            resource_type, resource_id = (
                self.get_resource_informationMB(request)
            )

            client_ip = (
                request.client.host
                if request.client
                else None
            )

            audit_service = AuditServiceMB(db)

            audit_service.record_user_actionMB(
                user_id=user_id,
                action=action,
                resource_type=resource_type,
                resource_id=resource_id,
                description=(
                    f"{request.method} {request.url.path} "
                    f"returned HTTP {response.status_code}"
                ),
                ip_address=client_ip,
            )

        except Exception:
            logger.exception("Failed to record API audit event")

        finally:
            db.close()

        return response