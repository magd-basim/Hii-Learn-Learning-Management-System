
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from app_resource.core.exceptions import (
    InvalidSubmissionErrorMB,
    LateSubmissionNotAllowedErrorMB,
    ResourceAccessDeniedErrorMB,
    SubmissionLimitExceededErrorMB,
)
from app_resource.services.submission_service import (
    SubmissionServiceMB,
)


@pytest.fixture
def submission_serviceMB():

    service = SubmissionServiceMB.__new__(
        SubmissionServiceMB
    )

    service.db = MagicMock()
    service.assignment_repository = MagicMock()
    service.submission_repository = MagicMock()
    service.submission_file_repository = MagicMock()
    service.assignment_service = MagicMock()
    service.authorization_service = MagicMock()
    service.file_service = MagicMock()

    return service


@pytest.fixture
def published_assignmentMB():

    return SimpleNamespace(
        id=100,
        course_id=10,
        status="published",
        due_date=None,
        allow_late_submission=False,
        allow_resubmission=False,
        max_attempts=1,
    )


def test_submission_deadline_rejects_late_submissionMB(
    submission_serviceMB,
):

    assignment = SimpleNamespace(
        due_date=datetime.now(timezone.utc) - timedelta(minutes=5),
        allow_late_submission=False,
    )

    with pytest.raises(LateSubmissionNotAllowedErrorMB):

        submission_serviceMB.validate_submission_deadlineMB(
            assignment=assignment,
            submitted_at=datetime.now(timezone.utc),
        )


def test_submission_deadline_accepts_allowed_late_submissionMB(
    submission_serviceMB,
):

    assignment = SimpleNamespace(
        due_date=datetime.now(timezone.utc) - timedelta(minutes=5),
        allow_late_submission=True,
    )

    result = submission_serviceMB.validate_submission_deadlineMB(
        assignment=assignment,
        submitted_at=datetime.now(timezone.utc),
    )

    assert result is True


def test_submission_deadline_accepts_on_time_submissionMB(
    submission_serviceMB,
):

    assignment = SimpleNamespace(
        due_date=datetime.now(timezone.utc) + timedelta(days=1),
        allow_late_submission=False,
    )

    result = submission_serviceMB.validate_submission_deadlineMB(
        assignment=assignment,
        submitted_at=datetime.now(timezone.utc),
    )

    assert result is False


def test_submission_ownership_rejects_another_studentMB(
    submission_serviceMB,
):

    submission = SimpleNamespace(
        student_id=20,
    )

    with pytest.raises(ResourceAccessDeniedErrorMB):

        submission_serviceMB.validate_submission_ownershipMB(
            submission=submission,
            student_id=30,
        )


def test_submission_ownership_accepts_ownerMB(
    submission_serviceMB,
):

    submission = SimpleNamespace(
        student_id=20,
    )

    assert submission_serviceMB.validate_submission_ownershipMB(
        submission=submission,
        student_id=20,
    ) is True


def test_submission_rejects_when_resubmission_is_disabledMB(
    submission_serviceMB,
    published_assignmentMB,
):

    submission_serviceMB.get_assignment_for_submissionMB = MagicMock(
        return_value=published_assignmentMB
    )

    submission_serviceMB.assignment_service.validate_assignment_accessMB = (
        MagicMock()
    )

    submission_serviceMB.submission_repository.get_submission_attempt_countMB.return_value = (
        1
    )

    submission_data = SimpleNamespace(
        text_answer="My answer",
        file_ids=[],
    )

    with pytest.raises(InvalidSubmissionErrorMB):

        submission_serviceMB.submit_assignmentMB(
            assignment_id=100,
            submission_data=submission_data,
            student_id=50,
        )

    submission_serviceMB.submission_repository.create_submissionMB.assert_not_called()
    submission_serviceMB.db.rollback.assert_called_once()


def test_submission_rejects_when_attempt_limit_is_reachedMB(
    submission_serviceMB,
    published_assignmentMB,
):

    published_assignmentMB.allow_resubmission = True
    published_assignmentMB.max_attempts = 2

    submission_serviceMB.get_assignment_for_submissionMB = MagicMock(
        return_value=published_assignmentMB
    )

    submission_serviceMB.assignment_service.validate_assignment_accessMB = (
        MagicMock()
    )

    submission_serviceMB.submission_repository.get_submission_attempt_countMB.return_value = (
        2
    )

    submission_data = SimpleNamespace(
        text_answer="My answer",
        file_ids=[],
    )

    with pytest.raises(SubmissionLimitExceededErrorMB):

        submission_serviceMB.submit_assignmentMB(
            assignment_id=100,
            submission_data=submission_data,
            student_id=50,
        )

    submission_serviceMB.submission_repository.create_submissionMB.assert_not_called()


def test_submission_creates_backend_controlled_attemptMB(
    submission_serviceMB,
    published_assignmentMB,
):

    submission_serviceMB.get_assignment_for_submissionMB = MagicMock(
        return_value=published_assignmentMB
    )

    submission_serviceMB.assignment_service.validate_assignment_accessMB = (
        MagicMock()
    )

    submission_serviceMB.submission_repository.get_submission_attempt_countMB.return_value = (
        0
    )

    created_submission = SimpleNamespace(
        id=500,
    )

    submission_serviceMB.submission_repository.create_submissionMB.return_value = (
        created_submission
    )

    submission_serviceMB.validate_file_ownershipMB = MagicMock()

    submission_serviceMB.create_submission_file_recordsMB = MagicMock()

    final_submission = SimpleNamespace(
        id=500,
        attempt_number=1,
        student_id=50,
    )

    submission_serviceMB.get_submissionMB = MagicMock(
        return_value=final_submission
    )

    submission_data = SimpleNamespace(
        text_answer="My answer",
        file_ids=[],
    )

    result = submission_serviceMB.submit_assignmentMB(
        assignment_id=100,
        submission_data=submission_data,
        student_id=50,
    )

    assert result is final_submission

    created_values = (
        submission_serviceMB.submission_repository.create_submissionMB.call_args.args[0]
    )

    assert created_values["student_id"] == 50
    assert created_values["attempt_number"] == 1
    assert created_values["status"] == "submitted"
    assert created_values["is_late"] is False

    submission_serviceMB.db.commit.assert_called_once()
