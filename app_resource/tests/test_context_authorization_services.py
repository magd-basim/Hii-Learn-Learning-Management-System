
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

from app_resource.services.attribute_access_service import (
    AttributeAccessServiceMB,
)


def create_resourceMB(
    status="published",
    is_active=True,
):
    return SimpleNamespace(
        status=status,
        is_active=is_active,
    )


def create_courseMB(status="published"):
    return SimpleNamespace(
        status=status,
    )


def create_enrollmentMB(
    status="active",
    is_active=True,
):
    return SimpleNamespace(
        status=status,
        is_active=is_active,
    )


def create_assignmentMB(
    status="open",
    deadline=None,
    extension_deadline=None,
):
    return SimpleNamespace(
        status=status,
        deadline=deadline,
        extension_deadline=extension_deadline,
    )


def test_student_can_access_published_course():
    service = AttributeAccessServiceMB()

    assert service.check_course_status_accessMB(
        create_courseMB("published"),
        "student",
    ) is True


def test_student_cannot_access_unpublished_course():
    service = AttributeAccessServiceMB()

    assert service.check_course_status_accessMB(
        create_courseMB("draft"),
        "student",
    ) is False


def test_instructor_can_access_unpublished_course():
    service = AttributeAccessServiceMB()

    assert service.check_course_status_accessMB(
        create_courseMB("draft"),
        "instructor",
    ) is True


def test_unknown_role_cannot_access_course():
    service = AttributeAccessServiceMB()

    assert service.check_course_status_accessMB(
        create_courseMB(),
        "unknown",
    ) is False


def test_active_enrollment_is_allowed():
    service = AttributeAccessServiceMB()

    assert service.check_enrollment_status_accessMB(
        create_enrollmentMB()
    ) is True


def test_cancelled_enrollment_is_rejected():
    service = AttributeAccessServiceMB()

    assert service.check_enrollment_status_accessMB(
        create_enrollmentMB("cancelled", False)
    ) is False


def test_missing_enrollment_is_rejected():
    service = AttributeAccessServiceMB()

    assert service.check_enrollment_status_accessMB(
        None
    ) is False


def test_inactive_enrollment_is_rejected():
    service = AttributeAccessServiceMB()

    assert service.check_enrollment_status_accessMB(
        create_enrollmentMB("active", False)
    ) is False


def test_assignment_before_deadline_is_allowed():
    service = AttributeAccessServiceMB()

    assignment = create_assignmentMB(
        deadline=datetime.now(timezone.utc)
        + timedelta(hours=2),
    )

    assert service.check_assignment_deadline_accessMB(
        assignment
    ) is True


def test_assignment_after_deadline_is_rejected():
    service = AttributeAccessServiceMB()

    assignment = create_assignmentMB(
        deadline=datetime.now(timezone.utc)
        - timedelta(hours=2),
    )

    assert service.check_assignment_deadline_accessMB(
        assignment
    ) is False


def test_assignment_extension_allows_late_submission():
    service = AttributeAccessServiceMB()

    assignment = create_assignmentMB(
        deadline=datetime.now(timezone.utc)
        - timedelta(hours=2),
        extension_deadline=datetime.now(timezone.utc)
        + timedelta(hours=2),
    )

    assert service.check_assignment_deadline_accessMB(
        assignment
    ) is True


def test_closed_assignment_rejects_submission():
    service = AttributeAccessServiceMB()

    assignment = create_assignmentMB(
        status="closed",
        deadline=datetime.now(timezone.utc)
        + timedelta(hours=2),
    )

    assert service.check_assignment_deadline_accessMB(
        assignment
    ) is False


def test_graded_assignment_rejects_submission():
    service = AttributeAccessServiceMB()

    assignment = create_assignmentMB(
        status="graded",
        deadline=datetime.now(timezone.utc)
        + timedelta(hours=2),
    )

    assert service.check_assignment_deadline_accessMB(
        assignment
    ) is False


def test_inactive_resource_is_rejected():
    service = AttributeAccessServiceMB()

    assert service.check_resource_state_accessMB(
        create_resourceMB(is_active=False)
    ) is False


def test_archived_resource_is_rejected():
    service = AttributeAccessServiceMB()

    assert service.check_resource_state_accessMB(
        create_resourceMB(status="archived")
    ) is False


def test_published_resource_is_allowed():
    service = AttributeAccessServiceMB()

    assert service.check_resource_state_accessMB(
        create_resourceMB()
    ) is True


def test_student_requires_active_enrollment_for_course():
    service = AttributeAccessServiceMB()

    result = service.evaluate_resource_access_conditionsMB(
        resource=create_resourceMB(),
        course=create_courseMB("published"),
        enrollment=None,
        user_role="student",
    )

    assert result is False


def test_student_with_active_enrollment_can_access_course():
    service = AttributeAccessServiceMB()

    result = service.evaluate_resource_access_conditionsMB(
        resource=create_resourceMB(),
        course=create_courseMB("published"),
        enrollment=create_enrollmentMB(),
        user_role="student",
    )

    assert result is True


def test_student_cannot_access_unpublished_course_even_if_enrolled():
    service = AttributeAccessServiceMB()

    result = service.evaluate_resource_access_conditionsMB(
        resource=create_resourceMB(),
        course=create_courseMB("draft"),
        enrollment=create_enrollmentMB(),
        user_role="student",
    )

    assert result is False


def test_instructor_cannot_grade_outside_managed_course():
    service = AttributeAccessServiceMB()

    result = service.evaluate_resource_access_conditionsMB(
        resource=create_resourceMB(),
        assignment=create_assignmentMB(),
        user_role="instructor",
        user_is_course_instructor=False,
    )

    assert result is False


def test_instructor_can_grade_managed_course():
    service = AttributeAccessServiceMB()

    result = service.evaluate_resource_access_conditionsMB(
        resource=create_resourceMB(),
        assignment=create_assignmentMB(),
        user_role="instructor",
        user_is_course_instructor=True,
    )

    assert result is True


def test_student_cannot_modify_graded_submission():
    service = AttributeAccessServiceMB()

    submission = SimpleNamespace(
        status="graded",
        is_active=True,
    )

    result = service.evaluate_resource_access_conditionsMB(
        resource=create_resourceMB(),
        submission=submission,
        user_role="student",
    )

    assert result is False


def test_student_can_access_open_submission():
    service = AttributeAccessServiceMB()

    submission = SimpleNamespace(
        status="submitted",
        is_active=True,
    )

    result = service.evaluate_resource_access_conditionsMB(
        resource=create_resourceMB(),
        submission=submission,
        user_role="student",
    )

    assert result is True
