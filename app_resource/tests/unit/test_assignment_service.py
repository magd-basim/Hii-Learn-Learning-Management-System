
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from app_resource.core.exceptions import (
    AssignmentNotAvailableErrorMB,
    LessonNotFoundErrorMB,
    ResourceAccessDeniedErrorMB,
)
from app_resource.models.assignment import AssignmentModelMB
from app_resource.services.assignment_service import (
    AssignmentServiceMB,
)


@pytest.fixture
def assignment_serviceMB():

    service = AssignmentServiceMB.__new__(
        AssignmentServiceMB
    )

    service.db = MagicMock()
    service.assignment_repository = MagicMock()
    service.enrollment_repository = MagicMock()
    service.authorization_service = MagicMock()

    return service


@pytest.fixture
def published_courseMB():

    return SimpleNamespace(
        id=10,
        status="published",
    )


@pytest.fixture
def published_assignmentMB():

    return SimpleNamespace(
        id=100,
        course_id=10,
        lesson_id=None,
        title="Python Assignment",
        instructions="Complete the exercises.",
        max_score=Decimal("100.00"),
        max_attempts=2,
        status="published",
    )


def test_student_cannot_access_draft_assignmentMB(
    assignment_serviceMB,
    published_courseMB,
):

    assignment = SimpleNamespace(
        id=100,
        course_id=10,
        status="draft",
    )

    assignment_serviceMB.get_assignmentMB = MagicMock(
        return_value=assignment
    )

    assignment_serviceMB.get_courseMB = MagicMock(
        return_value=published_courseMB
    )

    assignment_serviceMB.authorization_service.check_user_roleMB.return_value = (
        False
    )

    assignment_serviceMB.authorization_service.check_user_permissionMB.return_value = (
        False
    )

    assignment_serviceMB.enrollment_repository.get_active_enrollmentMB.return_value = (
        SimpleNamespace(id=1)
    )

    with pytest.raises(AssignmentNotAvailableErrorMB):

        assignment_serviceMB.get_assignment_detailsMB(
            assignment_id=100,
            requesting_user_id=50,
        )


def test_student_without_active_enrollment_is_deniedMB(
    assignment_serviceMB,
    published_courseMB,
    published_assignmentMB,
):

    assignment_serviceMB.get_assignmentMB = MagicMock(
        return_value=published_assignmentMB
    )

    assignment_serviceMB.get_courseMB = MagicMock(
        return_value=published_courseMB
    )

    assignment_serviceMB.authorization_service.check_user_roleMB.return_value = (
        False
    )

    assignment_serviceMB.authorization_service.check_user_permissionMB.return_value = (
        False
    )

    assignment_serviceMB.enrollment_repository.get_active_enrollmentMB.return_value = (
        None
    )

    with pytest.raises(ResourceAccessDeniedErrorMB):

        assignment_serviceMB.get_assignment_detailsMB(
            assignment_id=100,
            requesting_user_id=50,
        )


def test_instructor_can_view_draft_assignmentMB(
    assignment_serviceMB,
):

    assignment = SimpleNamespace(
        id=100,
        course_id=10,
        status="draft",
    )

    assignment_serviceMB.get_assignmentMB = MagicMock(
        return_value=assignment
    )

    assignment_serviceMB.authorization_service.check_user_roleMB.side_effect = [
        True,
    ]

    result = assignment_serviceMB.get_assignment_detailsMB(
        assignment_id=100,
        requesting_user_id=20,
    )

    assert result is assignment


def test_course_assignment_list_filters_student_resultsMB(
    assignment_serviceMB,
    published_courseMB,
):

    assignment_serviceMB.get_courseMB = MagicMock(
        return_value=published_courseMB
    )

    assignment_serviceMB.is_course_staffMB = MagicMock(
        return_value=False
    )

    assignment_serviceMB.enrollment_repository.get_active_enrollmentMB.return_value = (
        SimpleNamespace(id=1)
    )

    assignment_serviceMB.assignment_repository.get_assignments_by_courseMB.return_value = (
        [],
        0,
    )

    result = assignment_serviceMB.get_course_assignmentsMB(
        course_id=10,
        requesting_user_id=50,
        page=1,
        page_size=20,
    )

    assert result["total"] == 0

    assignment_serviceMB.assignment_repository.get_assignments_by_courseMB.assert_called_once_with(
        course_id=10,
        page=1,
        page_size=20,
        published_only=True,
    )


def test_assignment_cannot_be_updated_after_submissionsMB(
    assignment_serviceMB,
):

    assignment = SimpleNamespace(
        id=100,
        course_id=10,
        status="published",
    )

    assignment_serviceMB.get_assignmentMB = MagicMock(
        return_value=assignment
    )

    assignment_serviceMB.require_course_permissionMB = MagicMock()

    assignment_serviceMB.assignment_repository.has_submissionsMB.return_value = (
        True
    )

    update_data = SimpleNamespace(
        model_dump=MagicMock(
            return_value={
                "title": "Updated title",
            }
        )
    )

    with pytest.raises(AssignmentNotAvailableErrorMB):

        assignment_serviceMB.update_assignmentMB(
            assignment_id=100,
            update_data=update_data,
            requesting_user_id=20,
        )


def test_assignment_cannot_be_deleted_after_submissionsMB(
    assignment_serviceMB,
):

    assignment = SimpleNamespace(
        id=100,
        course_id=10,
    )

    assignment_serviceMB.get_assignmentMB = MagicMock(
        return_value=assignment
    )

    assignment_serviceMB.require_course_permissionMB = MagicMock()

    assignment_serviceMB.assignment_repository.has_submissionsMB.return_value = (
        True
    )

    with pytest.raises(AssignmentNotAvailableErrorMB):

        assignment_serviceMB.delete_assignmentMB(
            assignment_id=100,
            requesting_user_id=20,
        )

    assignment_serviceMB.assignment_repository.delete_assignmentMB.assert_not_called()


def test_assignment_rejects_lesson_from_another_courseMB(
    assignment_serviceMB,
):

    assignment_serviceMB.assignment_repository.lesson_belongs_to_courseMB.return_value = (
        False
    )

    with pytest.raises(LessonNotFoundErrorMB):

        assignment_serviceMB.require_lesson_course_relationshipMB(
            lesson_id=500,
            course_id=10,
        )
