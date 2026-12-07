
from datetime import datetime, timezone
from decimal import Decimal

import pytest
from pydantic import ValidationError

from app_resource.schemas.assignment import (
    AssignmentCreateSchemaMB,
    AssignmentUpdateSchemaMB,
)


def test_assignment_create_valid_dataMB():

    assignment = AssignmentCreateSchemaMB(
        title="Python Functions",
        description="Practice Python functions",
        instructions="Complete all required exercises.",
        max_score=Decimal("100.00"),
        max_attempts=2,
    )

    assert assignment.title == "Python Functions"
    assert assignment.max_score == Decimal("100.00")
    assert assignment.max_attempts == 2
    assert assignment.allow_late_submission is False
    assert assignment.allow_resubmission is False


def test_assignment_rejects_empty_titleMB():

    with pytest.raises(ValidationError):

        AssignmentCreateSchemaMB(
            title="   ",
            instructions="Complete the exercises.",
            max_score=Decimal("100.00"),
        )


def test_assignment_rejects_empty_instructionsMB():

    with pytest.raises(ValidationError):

        AssignmentCreateSchemaMB(
            title="Python Assignment",
            instructions="   ",
            max_score=Decimal("100.00"),
        )


def test_assignment_rejects_non_positive_max_scoreMB():

    with pytest.raises(ValidationError):

        AssignmentCreateSchemaMB(
            title="Python Assignment",
            instructions="Complete the exercises.",
            max_score=Decimal("0"),
        )


def test_assignment_rejects_non_positive_attemptsMB():

    with pytest.raises(ValidationError):

        AssignmentCreateSchemaMB(
            title="Python Assignment",
            instructions="Complete the exercises.",
            max_score=Decimal("100.00"),
            max_attempts=0,
        )


def test_assignment_rejects_timezone_naive_due_dateMB():

    with pytest.raises(ValidationError):

        AssignmentCreateSchemaMB(
            title="Python Assignment",
            instructions="Complete the exercises.",
            max_score=Decimal("100.00"),
            due_date=datetime(2026, 12, 20, 12, 0),
        )


def test_assignment_accepts_timezone_aware_due_dateMB():

    assignment = AssignmentCreateSchemaMB(
        title="Python Assignment",
        instructions="Complete the exercises.",
        max_score=Decimal("100.00"),
        due_date=datetime(
            2026,
            12,
            20,
            12,
            0,
            tzinfo=timezone.utc,
        ),
    )

    assert assignment.due_date is not None
    assert assignment.due_date.tzinfo is not None


def test_assignment_update_requires_at_least_one_fieldMB():

    with pytest.raises(ValidationError):
        AssignmentUpdateSchemaMB()


def test_assignment_update_accepts_partial_dataMB():

    update_data = AssignmentUpdateSchemaMB(
        title="Updated Assignment",
    )

    assert update_data.model_dump(
        exclude_unset=True
    ) == {
        "title": "Updated Assignment",
    }
