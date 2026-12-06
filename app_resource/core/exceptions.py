class BusinessErrorMB(Exception):
    pass


class UserAlreadyExistsErrorMB(BusinessErrorMB):
    pass


class UserNotFoundErrorMB(BusinessErrorMB):
    pass


class InactiveUserErrorMB(BusinessErrorMB):
    pass


class InvalidCredentialsErrorMB(BusinessErrorMB):
    pass


class LockedUserAccountErrorMB(BusinessErrorMB):
    pass


class InvalidTokenErrorMB(BusinessErrorMB):
    pass


class ExpiredTokenErrorMB(BusinessErrorMB):
    pass


class RevokedTokenErrorMB(BusinessErrorMB):
    pass


class EmailAlreadyVerifiedErrorMB(BusinessErrorMB):
    pass


class EmailVerificationTokenInvalidErrorMB(BusinessErrorMB):
    pass


class EmailVerificationTokenExpiredErrorMB(BusinessErrorMB):
    pass


class EmailVerificationTokenUsedErrorMB(BusinessErrorMB):
    pass


class PasswordResetTokenInvalidErrorMB(BusinessErrorMB):
    pass


class PasswordResetTokenExpiredErrorMB(BusinessErrorMB):
    pass


class PasswordResetTokenUsedErrorMB(BusinessErrorMB):
    pass


class InvalidCurrentPasswordErrorMB(BusinessErrorMB):
    pass


class EmailSendingErrorMB(BusinessErrorMB):
    pass


class PasswordPolicyErrorMB(BusinessErrorMB):
    pass


class ExternalAuthConfigurationErrorMB(BusinessErrorMB):
    pass


class ExternalAuthStateErrorMB(BusinessErrorMB):
    pass


class ExternalAuthTokenErrorMB(BusinessErrorMB):
    pass


class ExternalAccountLinkRequiredErrorMB(BusinessErrorMB):
    pass


class ExternalAccountNotFoundErrorMB(BusinessErrorMB):
    pass


class ExternalAccountUnlinkErrorMB(BusinessErrorMB):
    pass


class TwoFactorAlreadyEnabledErrorMB(BusinessErrorMB):
    pass


class TwoFactorNotEnabledErrorMB(BusinessErrorMB):
    pass


class TwoFactorMethodErrorMB(BusinessErrorMB):
    pass


class OTPInvalidErrorMB(BusinessErrorMB):
    pass


class OTPExpiredErrorMB(BusinessErrorMB):
    pass


class OTPAttemptsExceededErrorMB(BusinessErrorMB):
    pass


class OTPResendWaitErrorMB(BusinessErrorMB):
    pass


class EmailVerificationResendWaitErrorMB(OTPResendWaitErrorMB):
    pass


class TwoFactorConfigurationErrorMB(BusinessErrorMB):
    pass


class RecoveryCodeInvalidErrorMB(BusinessErrorMB):
    pass


class LoginChallengeInvalidErrorMB(BusinessErrorMB):
    pass


class PermissionDeniedErrorMB(BusinessErrorMB):
    pass


class RoleNotFoundErrorMB(BusinessErrorMB):
    pass


class PermissionNotFoundErrorMB(BusinessErrorMB):
    pass


class InvalidRoleAssignmentErrorMB(BusinessErrorMB):
    pass


class ExpiredRoleAssignmentErrorMB(BusinessErrorMB):
    pass


class InactiveRoleErrorMB(BusinessErrorMB):
    pass


class InvalidScopeErrorMB(BusinessErrorMB):
    pass


class ResourceOwnershipErrorMB(BusinessErrorMB):
    pass


class ResourceAccessDeniedErrorMB(BusinessErrorMB):
    pass


class RoleHierarchyErrorMB(BusinessErrorMB):
    pass


class PermissionDenialErrorMB(BusinessErrorMB):
    pass