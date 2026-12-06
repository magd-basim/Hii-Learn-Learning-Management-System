import logging

from fastapi import Request
from fastapi.responses import JSONResponse

from app_resource.core.exceptions import (
    BusinessErrorMB,
    UserAlreadyExistsErrorMB,
    UserNotFoundErrorMB,
    InvalidCredentialsErrorMB,
    InactiveUserErrorMB,
    LockedUserAccountErrorMB,
    InvalidTokenErrorMB,
    ExpiredTokenErrorMB,
    RevokedTokenErrorMB,
    ExternalAuthConfigurationErrorMB,
    ExternalAuthStateErrorMB,
    ExternalAuthTokenErrorMB,
    ExternalAccountLinkRequiredErrorMB,
    ExternalAccountNotFoundErrorMB,
    ExternalAccountUnlinkErrorMB,
    TwoFactorAlreadyEnabledErrorMB,
    TwoFactorNotEnabledErrorMB,
    TwoFactorMethodErrorMB,
    TwoFactorConfigurationErrorMB,
    OTPInvalidErrorMB,
    OTPExpiredErrorMB,
    OTPAttemptsExceededErrorMB,
    OTPResendWaitErrorMB,
    RecoveryCodeInvalidErrorMB,
    LoginChallengeInvalidErrorMB,
    EmailAlreadyVerifiedErrorMB,
    EmailVerificationTokenInvalidErrorMB,
    EmailVerificationTokenExpiredErrorMB,
    EmailVerificationTokenUsedErrorMB,
    PasswordResetTokenInvalidErrorMB,
    PasswordResetTokenExpiredErrorMB,
    PasswordResetTokenUsedErrorMB,
    InvalidCurrentPasswordErrorMB,
    EmailSendingErrorMB,
    PasswordPolicyErrorMB,
    PermissionDeniedErrorMB,
    RoleNotFoundErrorMB,
    PermissionNotFoundErrorMB,
    InvalidRoleAssignmentErrorMB,
    ExpiredRoleAssignmentErrorMB,
    InactiveRoleErrorMB,
    InvalidScopeErrorMB,
    ResourceOwnershipErrorMB,
    ResourceAccessDeniedErrorMB,
    RoleHierarchyErrorMB,
    PermissionDenialErrorMB,
)


logger = logging.getLogger(__name__)


async def value_error_handlerMB(
    request: Request,
    exc: ValueError,
):

    logger.warning(
        "Validation or business rule error: %s",
        str(exc),
    )

    return JSONResponse(
        status_code=422,
        content={
            "error": "ValidationError",
            "message": str(exc),
        },
    )


async def business_error_handlerMB(
    request: Request,
    exc: BusinessErrorMB,
):

    if isinstance(
        exc,
        (
            LoginChallengeInvalidErrorMB,
            OTPInvalidErrorMB,
            OTPExpiredErrorMB,
            RecoveryCodeInvalidErrorMB,
        ),
    ):

        logger.warning(
            "Two-factor authentication failure: %s",
            type(exc).__name__,
        )

        return JSONResponse(
            status_code=401,
            content={
                "error": "TwoFactorAuthenticationError",
                "message": (
                    "The verification information is invalid or expired"
                ),
            },
        )

    if isinstance(
        exc,
        (
            InvalidCredentialsErrorMB,
            InactiveUserErrorMB,
            LockedUserAccountErrorMB,
            EmailVerificationTokenInvalidErrorMB,
            EmailVerificationTokenExpiredErrorMB,
            EmailVerificationTokenUsedErrorMB,
            PasswordResetTokenInvalidErrorMB,
            PasswordResetTokenExpiredErrorMB,
            PasswordResetTokenUsedErrorMB,
            InvalidCurrentPasswordErrorMB,
            ExternalAuthStateErrorMB,
            ExternalAuthTokenErrorMB,
        ),
    ):

        logger.warning(
            "Authentication business error: %s",
            type(exc).__name__,
        )

        return JSONResponse(
            status_code=401,
            content={
                "error": "AuthenticationError",
                "message": "Invalid authentication information",
            },
        )

    if isinstance(
        exc,
        (
            ExternalAuthConfigurationErrorMB,
            TwoFactorConfigurationErrorMB,
        ),
    ):

        return JSONResponse(
            status_code=503,
            content={
                "error": type(exc).__name__,
                "message": "The requested security service is unavailable",
            },
        )

    if isinstance(exc, ExternalAccountLinkRequiredErrorMB):

        return JSONResponse(
            status_code=409,
            content={
                "error": type(exc).__name__,
                "message": str(exc),
            },
        )

    if isinstance(
        exc,
        (
            ExternalAccountNotFoundErrorMB,
            RoleNotFoundErrorMB,
            PermissionNotFoundErrorMB,
            UserNotFoundErrorMB,
        ),
    ):

        return JSONResponse(
            status_code=404,
            content={
                "error": type(exc).__name__,
                "message": str(exc),
            },
        )

    if isinstance(
        exc,
        (
            ExternalAccountUnlinkErrorMB,
            RoleHierarchyErrorMB,
            PermissionDenialErrorMB,
            UserAlreadyExistsErrorMB,
            EmailAlreadyVerifiedErrorMB,
        ),
    ):

        return JSONResponse(
            status_code=409,
            content={
                "error": type(exc).__name__,
                "message": str(exc),
            },
        )

    if isinstance(
        exc,
        (
            PermissionDeniedErrorMB,
            ExpiredRoleAssignmentErrorMB,
            InactiveRoleErrorMB,
            ResourceOwnershipErrorMB,
            ResourceAccessDeniedErrorMB,
        ),
    ):

        return JSONResponse(
            status_code=403,
            content={
                "error": type(exc).__name__,
                "message": str(exc),
            },
        )

    if isinstance(
        exc,
        (
            InvalidRoleAssignmentErrorMB,
            InvalidScopeErrorMB,
            TwoFactorMethodErrorMB,
        ),
    ):

        return JSONResponse(
            status_code=422,
            content={
                "error": type(exc).__name__,
                "message": str(exc),
            },
        )

    if isinstance(
        exc,
        (
            OTPAttemptsExceededErrorMB,
            OTPResendWaitErrorMB,
        ),
    ):

        return JSONResponse(
            status_code=429,
            content={
                "error": type(exc).__name__,
                "message": str(exc),
            },
        )

    if isinstance(
        exc,
        (
            InvalidTokenErrorMB,
            ExpiredTokenErrorMB,
            RevokedTokenErrorMB,
        ),
    ):

        return JSONResponse(
            status_code=401,
            content={
                "error": type(exc).__name__,
                "message": str(exc),
            },
        )

    if isinstance(exc, PasswordPolicyErrorMB):
        status_code = 422

    elif isinstance(exc, EmailSendingErrorMB):
        status_code = 503

    elif isinstance(
        exc,
        (
            TwoFactorAlreadyEnabledErrorMB,
            TwoFactorNotEnabledErrorMB,
        ),
    ):
        status_code = 409

    else:
        status_code = 400

    if status_code >= 500:
        logger.error(
            "Business error: %s",
            type(exc).__name__,
            exc_info=True,
        )
    else:
        logger.warning(
            "Business error: %s",
            type(exc).__name__,
        )

    return JSONResponse(
        status_code=status_code,
        content={
            "error": type(exc).__name__,
            "message": str(exc),
        },
    )