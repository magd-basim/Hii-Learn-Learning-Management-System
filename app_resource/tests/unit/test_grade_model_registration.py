
import app_resource.models

from app_resource.database.base import Base


def test_grade_table_is_registeredMB():

    assert "grades" in Base.metadata.tables


def test_grade_required_columns_are_registeredMB():

    grade_table = Base.metadata.tables["grades"]

    required_columns = {
        "id",
        "submission_id",
        "graded_by",
        "score",
        "feedback",
        "graded_at",
        "created_at",
        "updated_at",
    }

    assert required_columns.issubset(
        set(grade_table.columns.keys())
    )


def test_grade_foreign_keys_are_registeredMB():

    grade_table = Base.metadata.tables["grades"]

    foreign_key_targets = {
        foreign_key.target_fullname
        for column in grade_table.columns
        for foreign_key in column.foreign_keys
    }

    assert "submissions.id" in foreign_key_targets
    assert "users.id" in foreign_key_targets


def test_grade_submission_unique_constraint_is_registeredMB():

    grade_table = Base.metadata.tables["grades"]

    unique_constraints = {
        tuple(constraint.columns.keys())
        for constraint in grade_table.constraints
        if constraint.__class__.__name__ == "UniqueConstraint"
    }

    assert ("submission_id",) in unique_constraints
