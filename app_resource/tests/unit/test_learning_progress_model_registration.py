
import app_resource.models

from app_resource.database.base import Base


def test_lesson_progress_table_is_registeredMB():

    assert "lesson_progress" in Base.metadata.tables


def test_lesson_progress_columns_are_registeredMB():

    progress_table = Base.metadata.tables["lesson_progress"]

    required_columns = {
        "id",
        "student_id",
        "lesson_id",
        "course_id",
        "is_completed",
        "completed_at",
        "last_accessed_at",
        "created_at",
        "updated_at",
    }

    assert required_columns.issubset(
        set(progress_table.columns.keys())
    )


def test_lesson_progress_foreign_keys_are_registeredMB():

    progress_table = Base.metadata.tables["lesson_progress"]

    foreign_key_targets = {
        foreign_key.target_fullname
        for column in progress_table.columns
        for foreign_key in column.foreign_keys
    }

    assert "users.id" in foreign_key_targets
    assert "lessons.id" in foreign_key_targets
    assert "courses.id" in foreign_key_targets


def test_lesson_progress_unique_constraint_is_registeredMB():

    progress_table = Base.metadata.tables["lesson_progress"]

    unique_constraints = {
        tuple(constraint.columns.keys())
        for constraint in progress_table.constraints
        if constraint.__class__.__name__ == "UniqueConstraint"
    }

    assert (
        "student_id",
        "lesson_id",
    ) in unique_constraints
