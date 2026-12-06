
import pytest

from app_resource.core.exceptions import (
    InactiveUserErrorMB,
    PermissionDeniedErrorMB,
    ResourceAccessDeniedErrorMB,
    UserAlreadyExistsErrorMB,
)
from app_resource.models.course import CourseModelMB
from app_resource.models.role import RoleModelMB
from app_resource.models.user import UserModelMB
from app_resource.repositories.role_repository import RoleRepositoryMB
from app_resource.schemas.enrollment import (
    EnrollmentStatusUpdateSchemaMB,
)
from app_resource.services.authorization_service import (
    AuthorizationServiceMB,
)
from app_resource.services.enrollment_service import (
    EnrollmentServiceMB,
)


@pytest.fixture
def enrollment_studentMB(db_session):

    student = UserModelMB(
        username="enrollmentstudent",
        email="enrollmentstudent@example.com",
        hashed_password=None,
        first_name="Enrollment",
        last_name="Student",
        is_active=True,
        is_verified=True,
    )

    db_session.add(student)
    db_session.flush()

    return student


@pytest.fixture
def another_enrollment_studentMB(db_session):

    student = UserModelMB(
        username="anotherenrollmentstudent",
        email="anotherenrollmentstudent@example.com",
        hashed_password=None,
        first_name="Another",
        last_name="Student",
        is_active=True,
        is_verified=True,
    )

    db_session.add(student)
    db_session.flush()

    return student


@pytest.fixture
def enrollment_courseMB(
    db_session,
    enrollment_studentMB,
):

    course = CourseModelMB(
        title="Enrollment Test Course",
        slug="enrollment-test-course",
        description="Course used for enrollment service tests.",
        level="beginner",
        language="en",
        price=0,
        is_free=True,
        status="published",
        visibility="public",
        created_by=enrollment_studentMB.id,
    )

    db_session.add(course)
    db_session.flush()

    return course


@pytest.fixture
def enrollment_student_roleMB(db_session):

    role = RoleModelMB(
        name="Student",
        code="student",
        description="Course student role",
        scope_type="course",
        is_system=True,
        is_active=True,
    )

    db_session.add(role)
    db_session.flush()

    return role


@pytest.fixture
def allow_enrollment_managementMB(monkeypatch):

    monkeypatch.setattr(
        AuthorizationServiceMB,
        "check_user_permissionMB",
        lambda self, user_id, permission_code, scope_type="system", scope_id=None: True,
    )


def test_successful_free_course_enrollmentMB(
    db_session,
    enrollment_studentMB,
    enrollment_courseMB,
    enrollment_student_roleMB,
):

    service = EnrollmentServiceMB(db_session)

    enrollment = service.enroll_student_in_courseMB(
        course_id=enrollment_courseMB.id,
        student_id=enrollment_studentMB.id,
    )

    assert enrollment.id is not None
    assert enrollment.status == "active"
    assert enrollment.student_id == enrollment_studentMB.id
    assert enrollment.course_id == enrollment_courseMB.id
    assert enrollment.activated_at is not None

    assignment = (
        RoleRepositoryMB(db_session).get_user_role_assignmentMB(
            user_id=enrollment_studentMB.id,
            role_id=enrollment_student_roleMB.id,
            scope_key=f"course:{enrollment_courseMB.id}",
        )
    )

    assert assignment is not None
    assert assignment.is_active is True
    assert assignment.scope_type == "course"
    assert assignment.scope_id == enrollment_courseMB.id


def test_duplicate_enrollment_is_rejectedMB(
    db_session,
    enrollment_studentMB,
    enrollment_courseMB,
    enrollment_student_roleMB,
):

    service = EnrollmentServiceMB(db_session)

    service.enroll_student_in_courseMB(
        enrollment_courseMB.id,
        enrollment_studentMB.id,
    )

    with pytest.raises(UserAlreadyExistsErrorMB):

        service.enroll_student_in_courseMB(
            enrollment_courseMB.id,
            enrollment_studentMB.id,
        )


def test_enrollment_in_unpublished_course_is_rejectedMB(
    db_session,
    enrollment_studentMB,
    enrollment_courseMB,
    enrollment_student_roleMB,
):

    enrollment_courseMB.status = "draft"

    service = EnrollmentServiceMB(db_session)

    with pytest.raises(ValueError):

        service.enroll_student_in_courseMB(
            enrollment_courseMB.id,
            enrollment_studentMB.id,
        )


def test_private_course_enrollment_is_rejectedMB(
    db_session,
    enrollment_studentMB,
    enrollment_courseMB,
    enrollment_student_roleMB,
):

    enrollment_courseMB.visibility = "private"

    service = EnrollmentServiceMB(db_session)

    with pytest.raises(PermissionDeniedErrorMB):

        service.enroll_student_in_courseMB(
            enrollment_courseMB.id,
            enrollment_studentMB.id,
        )


def test_inactive_user_cannot_enrollMB(
    db_session,
    enrollment_studentMB,
    enrollment_courseMB,
    enrollment_student_roleMB,
):

    enrollment_studentMB.is_active = False

    service = EnrollmentServiceMB(db_session)

    with pytest.raises(InactiveUserErrorMB):

        service.enroll_student_in_courseMB(
            enrollment_courseMB.id,
            enrollment_studentMB.id,
        )


def test_paid_course_creates_pending_enrollmentMB(
    db_session,
    enrollment_studentMB,
    enrollment_courseMB,
    enrollment_student_roleMB,
):

    enrollment_courseMB.is_free = False
    enrollment_courseMB.price = 50

    service = EnrollmentServiceMB(db_session)

    enrollment = service.enroll_student_in_courseMB(
        enrollment_courseMB.id,
        enrollment_studentMB.id,
    )

    assert enrollment.status == "pending"
    assert enrollment.activated_at is None

    assignment = (
        RoleRepositoryMB(db_session).get_user_role_assignmentMB(
            user_id=enrollment_studentMB.id,
            role_id=enrollment_student_roleMB.id,
            scope_key=f"course:{enrollment_courseMB.id}",
        )
    )

    assert assignment is None


def test_cancel_enrollment_revokes_student_roleMB(
    db_session,
    enrollment_studentMB,
    enrollment_courseMB,
    enrollment_student_roleMB,
):

    service = EnrollmentServiceMB(db_session)

    enrollment = service.enroll_student_in_courseMB(
        enrollment_courseMB.id,
        enrollment_studentMB.id,
    )

    cancelled_enrollment = service.cancel_student_enrollmentMB(
        enrollment.id,
        enrollment_studentMB.id,
    )

    assignment = (
        RoleRepositoryMB(db_session).get_user_role_assignmentMB(
            user_id=enrollment_studentMB.id,
            role_id=enrollment_student_roleMB.id,
            scope_key=f"course:{enrollment_courseMB.id}",
        )
    )

    assert cancelled_enrollment.status == "cancelled"
    assert cancelled_enrollment.cancelled_at is not None
    assert assignment.is_active is False


def test_cancelled_enrollment_can_be_reactivatedMB(
    db_session,
    enrollment_studentMB,
    enrollment_courseMB,
    enrollment_student_roleMB,
):

    service = EnrollmentServiceMB(db_session)

    enrollment = service.enroll_student_in_courseMB(
        enrollment_courseMB.id,
        enrollment_studentMB.id,
    )

    service.cancel_student_enrollmentMB(
        enrollment.id,
        enrollment_studentMB.id,
    )

    reactivated_enrollment = service.enroll_student_in_courseMB(
        enrollment_courseMB.id,
        enrollment_studentMB.id,
    )

    assignment = (
        RoleRepositoryMB(db_session).get_user_role_assignmentMB(
            user_id=enrollment_studentMB.id,
            role_id=enrollment_student_roleMB.id,
            scope_key=f"course:{enrollment_courseMB.id}",
        )
    )

    assert reactivated_enrollment.id == enrollment.id
    assert reactivated_enrollment.status == "active"
    assert reactivated_enrollment.cancelled_at is None
    assert assignment.is_active is True


def test_student_cannot_access_another_students_enrollmentMB(
    db_session,
    enrollment_studentMB,
    another_enrollment_studentMB,
    enrollment_courseMB,
    enrollment_student_roleMB,
):

    service = EnrollmentServiceMB(db_session)

    service.enroll_student_in_courseMB(
        enrollment_courseMB.id,
        enrollment_studentMB.id,
    )

    with pytest.raises(ResourceAccessDeniedErrorMB):

        service.get_student_enrollmentMB(
            student_id=enrollment_studentMB.id,
            course_id=enrollment_courseMB.id,
            requesting_user_id=another_enrollment_studentMB.id,
        )


def test_student_can_get_own_enrollmentMB(
    db_session,
    enrollment_studentMB,
    enrollment_courseMB,
    enrollment_student_roleMB,
):

    service = EnrollmentServiceMB(db_session)

    created_enrollment = service.enroll_student_in_courseMB(
        enrollment_courseMB.id,
        enrollment_studentMB.id,
    )

    enrollment = service.get_student_enrollmentMB(
        student_id=enrollment_studentMB.id,
        course_id=enrollment_courseMB.id,
        requesting_user_id=enrollment_studentMB.id,
    )

    assert enrollment.id == created_enrollment.id


def test_instructor_can_view_course_studentsMB(
    db_session,
    enrollment_studentMB,
    enrollment_courseMB,
    enrollment_student_roleMB,
    allow_enrollment_managementMB,
):

    service = EnrollmentServiceMB(db_session)

    service.enroll_student_in_courseMB(
        enrollment_courseMB.id,
        enrollment_studentMB.id,
    )

    result = service.get_course_studentsMB(
        course_id=enrollment_courseMB.id,
        requesting_user_id=enrollment_studentMB.id,
    )

    assert result["total"] == 1
    assert result["items"][0]["student_id"] == enrollment_studentMB.id


def test_paid_course_cannot_be_activated_without_paymentMB(
    db_session,
    enrollment_studentMB,
    enrollment_courseMB,
    enrollment_student_roleMB,
    allow_enrollment_managementMB,
):

    enrollment_courseMB.is_free = False
    enrollment_courseMB.price = 100

    service = EnrollmentServiceMB(db_session)

    enrollment = service.enroll_student_in_courseMB(
        enrollment_courseMB
    )