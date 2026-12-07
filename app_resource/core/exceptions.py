
class BusinessErrorMB(Exception):
    pass


# User and Authentication Exceptions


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


# External Authentication Exceptions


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


# Two-Factor Authentication Exceptions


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


# Authorization Exceptions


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


# Course Exceptions


class CourseNotFoundErrorMB(UserNotFoundErrorMB):
    pass


class CourseAlreadyExistsErrorMB(UserAlreadyExistsErrorMB):
    pass


class InvalidCourseStatusErrorMB(BusinessErrorMB):
    pass


class CourseNotPublishedErrorMB(BusinessErrorMB):
    pass


class CourseNotAvailableErrorMB(UserNotFoundErrorMB):
    pass


class CourseHasExistingRecordsErrorMB(UserAlreadyExistsErrorMB):
    pass


# Course Content Exceptions


class SectionNotFoundErrorMB(UserNotFoundErrorMB):
    pass


class LessonNotFoundErrorMB(UserNotFoundErrorMB):
    pass


class InvalidCourseContentErrorMB(BusinessErrorMB):
    pass


class UnpublishedContentErrorMB(BusinessErrorMB):
    pass


class InvalidContentOrderErrorMB(BusinessErrorMB):
    pass


# Enrollment Exceptions


class EnrollmentNotFoundErrorMB(UserNotFoundErrorMB):
    pass


class AlreadyEnrolledErrorMB(UserAlreadyExistsErrorMB):
    pass


class EnrollmentNotAllowedErrorMB(PermissionDeniedErrorMB):
    pass


class InactiveEnrollmentErrorMB(PermissionDeniedErrorMB):
    pass


class CourseEnrollmentClosedErrorMB(BusinessErrorMB):
    pass


# Assignment and Submission Exceptions


class AssignmentNotFoundErrorMB(UserNotFoundErrorMB):
    pass


class AssignmentNotAvailableErrorMB(BusinessErrorMB):
    pass


class AssignmentClosedErrorMB(BusinessErrorMB):
    pass


class SubmissionNotFoundErrorMB(UserNotFoundErrorMB):
    pass


class SubmissionLimitExceededErrorMB(BusinessErrorMB):
    pass


class LateSubmissionNotAllowedErrorMB(BusinessErrorMB):
    pass


class InvalidSubmissionErrorMB(BusinessErrorMB):
    pass


# Grading Exceptions


class GradeNotFoundErrorMB(UserNotFoundErrorMB):
    pass


class InvalidGradeScoreErrorMB(BusinessErrorMB):
    pass


class SubmissionAlreadyGradedErrorMB(UserAlreadyExistsErrorMB):
    pass


# Progress and Certificate Exceptions


class ProgressRecordNotFoundErrorMB(UserNotFoundErrorMB):
    pass


class CourseCompletionNotAllowedErrorMB(BusinessErrorMB):
    pass


class CertificateNotFoundErrorMB(UserNotFoundErrorMB):
    pass


class CertificateAlreadyIssuedErrorMB(UserAlreadyExistsErrorMB):
    pass


class InvalidCertificateErrorMB(BusinessErrorMB):
    pass


# File Exceptions


class FileNotFoundErrorMB(UserNotFoundErrorMB):
    pass


class InvalidFileTypeErrorMB(BusinessErrorMB):
    pass


class FileSizeLimitExceededErrorMB(BusinessErrorMB):
    pass


class FileAccessDeniedErrorMB(ResourceAccessDeniedErrorMB):
    pass


# Course Communication Exceptions


class AnnouncementNotFoundErrorMB(UserNotFoundErrorMB):
    pass


class DiscussionNotFoundErrorMB(UserNotFoundErrorMB):
    pass


class DiscussionClosedErrorMB(BusinessErrorMB):
    pass


class ReplyNotFoundErrorMB(UserNotFoundErrorMB):
    pass


# Notification Exceptions


class NotificationNotFoundErrorMB(UserNotFoundErrorMB):
    pass
