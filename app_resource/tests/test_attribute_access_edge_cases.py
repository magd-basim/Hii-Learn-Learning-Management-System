
from types import SimpleNamespace

from app_resource.services.attribute_access_service import (
    AttributeAccessServiceMB,
)


def test_graded_submission_is_rejected():
    service = AttributeAccessServiceMB()

    submission = SimpleNamespace(
        status="graded",
        is_active=True,
    )

    assert service.check_resource_state_accessMB(
        submission
    ) is False


def test_closed_submission_is_rejected():
    service = AttributeAccessServiceMB()

    submission = SimpleNamespace(
        status="closed",
        is_active=True,
    )

    assert service.check_resource_state_accessMB(
        submission
    ) is False


def test_missing_resource_is_rejected():
    service = AttributeAccessServiceMB()

    assert service.check_resource_state_accessMB(
        None
    ) is False


def test_missing_assignment_is_rejected():
    service = AttributeAccessServiceMB()

    assert service.check_assignment_deadline_accessMB(
        None
    ) is False


def test_missing_course_is_rejected():
    service = AttributeAccessServiceMB()

    assert service.check_course_status_accessMB(
        None,
        "student",
    ) is False


def test_graded_submission_fails_full_access_evaluation():
    service = AttributeAccessServiceMB()

    resource = SimpleNamespace(
        status="published",
        is_active=True,
    )

    submission = SimpleNamespace(
        status="graded",
        is_active=True,
    )

    assert service.evaluate_resource_access_conditionsMB(
        resource=resource,
        submission=submission,
        user_role="student",
    ) is False
