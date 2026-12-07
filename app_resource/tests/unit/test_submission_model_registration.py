
import app_resource.models

from app_resource.database.base import Base


def test_submission_tables_are_registeredMB():

    assert "submissions" in Base.metadata.tables
    assert "submission_files" in Base.metadata.tables


def test_submission_required_columns_are_registeredMB():

    submission_table = Base.metadata.tables["submissions"]

    required_columns = {
        "id",
        "assignment_id",
        "student_id",
        "attempt_number",
        "text_answer",
        "submitted_at",
        "is_late",
        "status",
        "created_at",
        "updated_at",
    }

    assert required_columns.issubset(
        set(submission_table.columns.keys())
    )


def test_submission_file_required_columns_are_registeredMB():

    submission_file_table = Base.metadata.tables["submission_files"]

    required_columns = {
        "id",
        "submission_id",
        "file_id",
        "created_at",
    }

    assert required_columns.issubset(
        set(submission_file_table.columns.keys())
    )


def test_submission_foreign_keys_are_registeredMB():

    submission_table = Base.metadata.tables["submissions"]

    foreign_key_targets = {
        foreign_key.target_fullname
        for column in submission_table.columns
        for foreign_key in column.foreign_keys
    }

    assert "assignments.id" in foreign_key_targets
    assert "users.id" in foreign_key_targets


def test_submission_file_foreign_keys_are_registeredMB():

    submission_file_table = Base.metadata.tables["submission_files"]

    foreign_key_targets = {
        foreign_key.target_fullname
        for column in submission_file_table.columns
        for foreign_key in column.foreign_keys
    }

    assert "submissions.id" in foreign_key_targets
    assert "stored_files.id" in foreign_key_targets


def test_submission_attempt_unique_constraint_is_registeredMB():

    submission_table = Base.metadata.tables["submissions"]

    unique_constraints = {
        tuple(constraint.columns.keys())
        for constraint in submission_table.constraints
        if constraint.__class__.__name__ == "UniqueConstraint"
    }

    assert (
        "assignment_id",
        "student_id",
        "attempt_number",
    ) in unique_constraints
