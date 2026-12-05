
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
)

logger = logging.getLogger(__name__)


async def business_error_handler(
    request: Request,
    exc: BusinessErrorMB
):

    if isinstance(
        exc,
        (
            LoginChallengeInvalidErrorMB,
            OTPInvalidErrorMB,
            OTPExpiredErrorMB,
            RecoveryCodeInvalidErrorMB,
        )
    ):

        logger.warning(
            "Two-factor authentication failure: %s",
            type(exc).__name__,
        )

        return JSONResponse(
            status_code=401,
            content={
                "error": "TwoFactorAuthenticationError",
                "message": "The verification information is invalid or expired",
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
        )
    ):

        logger.warning(
            "Authentication business error: %s",
            type(exc).__name__,
        )

        return JSONResponse(
            status_code=401,
            content={
                "error": "AuthenticationError",
                "message": "Invalid email or password",
            }
        )

    if isinstance(exc, ExternalAuthConfigurationErrorMB):

        return JSONResponse(
            status_code=503,
            content={
                "error": type(exc).__name__,
                "message": "External authentication is unavailable",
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

    if isinstance(exc, ExternalAccountNotFoundErrorMB):

        return JSONResponse(
            status_code=404,
            content={
                "error": type(exc).__name__,
                "message": str(exc),
            },
        )

    if isinstance(exc, ExternalAccountUnlinkErrorMB):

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
            OTPAttemptsExceededErrorMB,
            OTPResendWaitErrorMB,
        )
    ):

        return JSONResponse(
            status_code=429,
            content={
                "error": type(exc).__name__,
                "message": str(exc),
            },
        )

    if isinstance(exc, TwoFactorConfigurationErrorMB):

        return JSONResponse(
            status_code=503,
            content={
                "error": type(exc).__name__,
                "message": "Two-factor authentication is unavailable",
            },
        )

    status_code = 400

    if isinstance(exc, UserAlreadyExistsErrorMB):
        status_code = 409

    elif isinstance(exc, UserNotFoundErrorMB):
        status_code = 404

    elif isinstance(
        exc,
        (
            InvalidTokenErrorMB,
            ExpiredTokenErrorMB,
            RevokedTokenErrorMB,
        )
    ):
        status_code = 401

    elif isinstance(exc, EmailAlreadyVerifiedErrorMB):
        status_code = 409

    elif isinstance(exc, PasswordPolicyErrorMB):
        status_code = 422

    elif isinstance(exc, EmailSendingErrorMB):
        status_code = 503

    if status_code >= 500:
        logger.error(
            "Business error: %s",
            str(exc),
            exc_info=True,
        )
    else:
        logger.warning(
            "Business error: %s",
            str(exc),
        )

    return JSONResponse(
        status_code=status_code,
        content={
            "error": type(exc).__name__,
            "message": str(exc),
        },
    )
