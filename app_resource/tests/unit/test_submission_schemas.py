
import pytest
from pydantic import ValidationError

from app_resource.schemas.submission import (
    SubmissionCreateSchemaMB,
    SubmissionUpdateSchemaMB,
)


def test_submission_accepts_text_answerMB():

    submission = SubmissionCreateSchemaMB(
        text_answer="My assignment answer",
    )

    assert submission.text_answer == "My assignment answer"
    assert submission.file_ids == []


def test_submission_accepts_file_attachmentsMB():

    submission = SubmissionCreateSchemaMB(
        file_ids=[10, 11],
    )

    assert submission.file_ids == [10, 11]
    assert submission.text_answer is None


def test_submission_rejects_empty_contentMB():

    with pytest.raises(ValidationError):

        SubmissionCreateSchemaMB()


def test_submission_rejects_duplicate_file_idsMB():

    with pytest.raises(ValidationError):

        SubmissionCreateSchemaMB(
            file_ids=[10, 10],
        )


def test_submission_rejects_non_positive_file_idsMB():

    with pytest.raises(ValidationError):

        SubmissionCreateSchemaMB(
            file_ids=[0],
        )


def test_submission_update_requires_at_least_one_fieldMB():

    with pytest.raises(ValidationError):
        SubmissionUpdateSchemaMB()


def test_submission_update_accepts_textMB():

    update_data = SubmissionUpdateSchemaMB(
        text_answer="Updated answer",
    )

    assert update_data.model_dump(
        exclude_unset=True
    ) == {
        "text_answer": "Updated answer",
    }


def test_submission_update_can_replace_filesMB():

    update_data = SubmissionUpdateSchemaMB(
        file_ids=[20, 21],
    )

    assert update_data.model_dump(
        exclude_unset=True
    ) == {
        "file_ids": [20, 21],
    }


def test_submission_update_can_clear_text_answerMB():

    update_data = SubmissionUpdateSchemaMB(
        text_answer=None,
    )

    assert "text_answer" in update_data.model_fields_set
    assert update_data.text_answer is None
