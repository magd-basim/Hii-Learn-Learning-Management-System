
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from app_resource.core.exceptions import (
    PermissionDeniedErrorMB,
    ResourceAccessDeniedErrorMB,
)
from app_resource.services.learning_progress_service import (
    LearningProgressServiceMB,
)


@pytest.fixture
def learning_progress_serviceMB():

    service = LearningProgressServiceMB.__new__(
        LearningProgressServiceMB
    )

    service.db = MagicMock()
    service.progress_repository = MagicMock()
    service.enrollment_repository = MagicMock()
    service.authorization_service = MagicMock()
    service.lesson_service = MagicMock()

    return service


def test_progress_percentage_calculationMB(
    learning_progress_serviceMB,
):

    result = (
        learning_progress_serviceMB.calculate_course_progress_percentageMB(
            completed_lessons=2,
            total_lessons=4,
        )
    )

    assert result == Decimal("50.00")


def test_progress_percentage_returns_zero_without_lessonsMB(
    learning_progress_serviceMB,
):

    result = (
        learning_progress_serviceMB.calculate_course_progress_percentageMB(
            completed_lessons=0,
            total_lessons=0,
        )
    )

    assert result == Decimal("0.00")


def test_progress_percentage_returns_full_completionMB(
    learning_progress_serviceMB,
):

    result = (
        learning_progress_serviceMB.calculate_course_progress_percentageMB(
            completed_lessons=5,
            total_lessons=5,
        )
    )

    assert result == Decimal("100.00")


def test_student_without_enrollment_cannot_update_progressMB(
    learning_progress_serviceMB,
):

    learning_progress_serviceMB.lesson_service.get_lessonMB.return_value = (
        SimpleNamespace(
            id=100,
            section_id=20,
        )
    )

    learning_progress_serviceMB.lesson_service.get_course_for_lessonMB.return_value = (
        SimpleNamespace(
            id=10,
        )
    )

    learning_progress_serviceMB.enrollment_repository.get_active_enrollmentMB.return_value = (
        None
    )

    with pytest.raises(ResourceAccessDeniedErrorMB):

        learning_progress_serviceMB.get_enrolled_lesson_contextMB(
            lesson_id=100,
            student_id=50,
        )

    learning_progress_serviceMB.lesson_service.validate_lesson_accessMB.assert_not_called()


def test_student_with_enrollment_can_validate_lesson_accessMB(
    learning_progress_serviceMB,
):

    lesson = SimpleNamespace(
        id=100,
        section_id=20,
    )

    course = SimpleNamespace(
        id=10,
    )

    learning_progress_serviceMB.lesson_service.get_lessonMB.return_value = (
        lesson
    )

    learning_progress_serviceMB.lesson_service.get_course_for_lessonMB.return_value = (
        course
    )

    learning_progress_serviceMB.enrollment_repository.get_active_enrollmentMB.return_value = (
        SimpleNamespace(id=1)
    )

    learning_progress_serviceMB.lesson_service.validate_lesson_accessMB.return_value = (
        True
    )

    result = learning_progress_serviceMB.get_enrolled_lesson_contextMB(
        lesson_id=100,
        student_id=50,
    )

    assert result == (lesson, course)

    learning_progress_serviceMB.lesson_service.validate_lesson_accessMB.assert_called_once_with(
        lesson=lesson,
        user_id=50,
    )


def test_instructor_progress_permission_is_requiredMB(
    learning_progress_serviceMB,
):

    learning_progress_serviceMB.authorization_service.check_user_roleMB.return_value = (
        False
    )

    learning_progress_serviceMB.authorization_service.check_user_permissionMB.return_value = (
        False
    )

    with pytest.raises(PermissionDeniedErrorMB):

        learning_progress_serviceMB.validate_course_progress_view_permissionMB(
            requesting_user_id=50,
            course_id=10,
        )


def test_assistant_instructor_can_view_course_progressMB(
    learning_progress_serviceMB,
):

    learning_progress_serviceMB.authorization_service.check_user_roleMB.side_effect = [
        False,
        True,
    ]

    result = (
        learning_progress_serviceMB.validate_course_progress_view_permissionMB(
            requesting_user_id=50,
            course_id=10,
        )
    )

    assert result is True


def test_system_admin_can_view_course_progressMB(
    learning_progress_serviceMB,
):

    learning_progress_serviceMB.authorization_service.check_user_roleMB.return_value = (
        False
    )

    learning_progress_serviceMB.authorization_service.check_user_permissionMB.return_value = (
        True
    )

    result = (
        learning_progress_serviceMB.validate_course_progress_view_permissionMB(
            requesting_user_id=1,
            course_id=10,
        )
    )

    assert result is True
