
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from app_resource.core.exceptions import (
    InvalidGradeScoreErrorMB,
    PermissionDeniedErrorMB,
)
from app_resource.services.grading_service import (
    GradingServiceMB,
)


@pytest.fixture
def grading_serviceMB():

    service = GradingServiceMB.__new__(
        GradingServiceMB
    )

    service.db = MagicMock()
    service.grade_repository = MagicMock()
    service.submission_repository = MagicMock()
    service.assignment_repository = MagicMock()
    service.authorization_service = MagicMock()
    service.enrollment_service = MagicMock()

    return service


def test_grade_score_accepts_valid_valueMB(
    grading_serviceMB,
):

    result = grading_serviceMB.validate_grade_scoreMB(
        score=Decimal("85.50"),
        max_score=Decimal("100.00"),
    )

    assert result == Decimal("85.50")


def test_grade_score_rejects_negative_valueMB(
    grading_serviceMB,
):

    with pytest.raises(InvalidGradeScoreErrorMB):

        grading_serviceMB.validate_grade_scoreMB(
            score=Decimal("-1.00"),
            max_score=Decimal("100.00"),
        )


def test_grade_score_rejects_value_above_maximumMB(
    grading_serviceMB,
):

    with pytest.raises(InvalidGradeScoreErrorMB):

        grading_serviceMB.validate_grade_scoreMB(
            score=Decimal("101.00"),
            max_score=Decimal("100.00"),
        )


def test_grader_permission_is_requiredMB(
    grading_serviceMB,
):

    grading_serviceMB.authorization_service.check_user_permissionMB.return_value = (
        False
    )

    with pytest.raises(PermissionDeniedErrorMB):

        grading_serviceMB.validate_grader_accessMB(
            grader_id=50,
            course_id=10,
        )


def test_grader_system_permission_is_acceptedMB(
    grading_serviceMB,
):

    grading_serviceMB.authorization_service.check_user_permissionMB.side_effect = [
        False,
        True,
    ]

    assert grading_serviceMB.validate_grader_accessMB(
        grader_id=50,
        course_id=10,
    ) is True


def test_grading_updates_submission_statusMB(
    grading_serviceMB,
):

    submission = SimpleNamespace(
        id=100,
        assignment_id=10,
        status="submitted",
    )

    assignment = SimpleNamespace(
        id=10,
        course_id=5,
        max_score=Decimal("100.00"),
    )

    grade = SimpleNamespace(
        id=200,
        submission_id=100,
        score=Decimal("90.00"),
    )

    grading_serviceMB.get_submissionMB = MagicMock(
        return_value=submission
    )

    grading_serviceMB.get_assignmentMB = MagicMock(
        return_value=assignment
    )

    grading_serviceMB.validate_grader_accessMB = MagicMock()

    grading_serviceMB.grade_repository.get_grade_by_submissionMB.return_value = (
        None
    )

    grading_serviceMB.grade_repository.create_gradeMB.return_value = (
        grade
    )

    grade_data = SimpleNamespace(
        score=Decimal("90.00"),
        feedback="Excellent work",
    )

    result = grading_serviceMB.grade_submissionMB(
        submission_id=100,
        grade_data=grade_data,
        graded_by=50,
    )

    assert result is grade

    grading_serviceMB.submission_repository.update_submission_statusMB.assert_called_once_with(
        submission=submission,
        new_status="graded",
    )

    grading_serviceMB.db.commit.assert_called_once()


def test_grading_updates_existing_gradeMB(
    grading_serviceMB,
):

    submission = SimpleNamespace(
        id=100,
        assignment_id=10,
        status="graded",
    )

    assignment = SimpleNamespace(
        id=10,
        course_id=5,
        max_score=Decimal("100.00"),
    )

    existing_grade = SimpleNamespace(
        id=200,
        submission_id=100,
    )

    grading_serviceMB.get_submissionMB = MagicMock(
        return_value=submission
    )

    grading_serviceMB.get_assignmentMB = MagicMock(
        return_value=assignment
    )

    grading_serviceMB.validate_grader_accessMB = MagicMock()

    grading_serviceMB.grade_repository.get_grade_by_submissionMB.return_value = (
        existing_grade
    )

    grading_serviceMB.grade_repository.update_gradeMB.return_value = (
        existing_grade
    )

    grade_data = SimpleNamespace(
        score=Decimal("95.00"),
        feedback="Updated feedback",
    )

    result = grading_serviceMB.grade_submissionMB(
        submission_id=100,
        grade_data=grade_data,
        graded_by=50,
    )

    assert result is existing_grade

    grading_serviceMB.grade_repository.update_gradeMB.assert_called_once()
    grading_serviceMB.grade_repository.create_gradeMB.assert_not_called()


def test_grade_update_rolls_back_on_failureMB(
    grading_serviceMB,
):

    grading_serviceMB.get_gradeMB = MagicMock(
        side_effect=RuntimeError("Database failure")
    )

    update_data = SimpleNamespace(
        model_dump=MagicMock(
            return_value={
                "feedback": "Updated feedback",
            }
        )
    )

    with pytest.raises(RuntimeError):

        grading_serviceMB.update_submission_gradeMB(
            grade_id=200,
            update_data=update_data,
            requesting_user_id=50,
        )

    grading_serviceMB.db.rollback.assert_called_once()
